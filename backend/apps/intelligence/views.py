import random
import re
from uuid import UUID

from django.db import transaction
from django.db.models import Avg, Count, Min
from rest_framework import permissions, status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.content.models import (
    ContentPackChoices,
    ContentReview,
    LifecycleState,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.quotas import EXPANSION_5K_QUOTAS, QUOTA_MATRIX, total_quota_summary
from apps.content.retrieval import (
    OPTIONAL_CONTACT_NOTICE,
    QuestionRetrievalEngine,
    _render_with_vars,
    get_retrieval_metrics,
    parse_couple_vs_couple_meta,
)
from apps.content.selector import (
    _build_relationship_map,
    allowed_maturity_buckets,
    compute_max_allowed_maturity,
)
from apps.content.validators import compute_canonical_hash, screen_template_content
from apps.game_sessions.models import GameSession
from apps.groups.models import SavedGroup
from apps.intelligence.estimator import estimate_library_generation_cost
from apps.intelligence.models import (
    AIUsageLog,
    ContentQualityEvaluation,
    GenerationJob,
    PlaytestFeedback,
)
from apps.intelligence.pipeline import run_generation_batch
from apps.moderation.models import ContentReport, ReportStatus
from apps.relationships.services import extract_confirmed_couples


class IsReviewerOrStaff(permissions.BasePermission):
    message = "Reviewer or staff authorization required."

    def has_permission(self, request, view):
        return bool(
            request.user
            and request.user.is_authenticated
            and (request.user.is_reviewer or request.user.is_staff)
        )


class CoverageMatrixView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def get(self, request):
        counts = (
            QuestionTemplate.objects.filter(is_synthetic=False)
            .values("game_id", "prompt_kind", "maturity_bucket", "review_status")
            .annotate(total=Count("id"))
        )
        by_cell: dict[tuple[str, str], dict] = {}
        for (game_id, prompt_kind), targets in QUOTA_MATRIX.items():
            by_cell[(game_id, prompt_kind)] = {
                "game_id": game_id,
                "prompt_kind": prompt_kind,
                "targets": targets,
                "approved": {"normal": 0, "teen": 0, "adult": 0},
                "draft": {"normal": 0, "teen": 0, "adult": 0},
            }

        approved_totals = {"normal": 0, "teen": 0, "adult": 0}
        for row in counts:
            key = (row["game_id"], row["prompt_kind"])
            if key not in by_cell:
                continue
            bucket = row["maturity_bucket"]
            if row["review_status"] == ReviewStatus.APPROVED:
                by_cell[key]["approved"][bucket] += row["total"]
                approved_totals[bucket] += row["total"]
            elif row["review_status"] in {ReviewStatus.DRAFT, ReviewStatus.IN_REVIEW}:
                by_cell[key]["draft"][bucket] += row["total"]

        expansion_counts = (
            QuestionTemplate.objects.filter(
                content_pack=ContentPackChoices.ADULT_RELATIONSHIP_5K,
                review_status=ReviewStatus.APPROVED,
                is_synthetic=False,
            )
            .values("adult_category")
            .annotate(total=Count("id"))
        )
        expansion_map = {cat: 0 for cat in EXPANSION_5K_QUOTAS}
        for row in expansion_counts:
            cat = row["adult_category"]
            if cat in expansion_map:
                expansion_map[cat] = row["total"]

        approved_localizations = QuestionLocalization.objects.filter(
            review_status=ReviewStatus.APPROVED,
            is_archived=False,
            locale="en",
            template__is_synthetic=False,
        ).count()

        return Response(
            {
                "targets": total_quota_summary(),
                "approved_totals": {
                    **approved_totals,
                    "total": sum(approved_totals.values()),
                    "localized_total": approved_localizations,
                },
                "expansion_5k": {
                    "targets": EXPANSION_5K_QUOTAS,
                    "approved": expansion_map,
                    "approved_total": sum(expansion_map.values()),
                },
                "cells": list(by_cell.values()),
            }
        )


class GenerationJobListCreateView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def get(self, request):
        jobs = GenerationJob.objects.all()[:30]
        usage = AIUsageLog.objects.all()[:20]
        return Response(
            {
                "jobs": [
                    {
                        "id": str(j.id),
                        "game_id": j.game_id,
                        "prompt_kind": j.prompt_kind,
                        "maturity_bucket": j.maturity_bucket,
                        "target_count": j.target_count,
                        "status": j.status,
                        "created_drafts_count": j.created_drafts_count,
                        "duplicate_count": j.duplicate_count,
                        "rejected_count": j.rejected_count,
                        "last_error": j.last_error,
                        "created_at": j.created_at.isoformat(),
                    }
                    for j in jobs
                ],
                "recent_usage": [
                    {
                        "model_name": u.model_name,
                        "total_tokens": u.total_tokens,
                        "latency_ms": u.latency_ms,
                        "success": u.success,
                        "error_message": u.error_message,
                        "created_at": u.created_at.isoformat(),
                    }
                    for u in usage
                ],
            }
        )

    def post(self, request):
        from django.conf import settings

        if not getattr(settings, "GEMINI_STATIC_GENERATION_ENABLED", False):
            return Response(
                {
                    "error": "gemini_static_generation_disabled",
                    "detail": (
                        "External Gemini calls are disabled for static content generation "
                        "(direct agent-based authoring is active). "
                        "Use the English draft import workflow."
                    ),
                },
                status=status.HTTP_409_CONFLICT,
            )
        job = GenerationJob.objects.create(
            created_by=request.user,
            game_id=request.data.get("game_id", "truth_or_dare"),
            prompt_kind=request.data.get("prompt_kind", "truth"),
            maturity_bucket=request.data.get("maturity_bucket", "normal"),
            content_pack=request.data.get("content_pack", ContentPackChoices.CORE_20K),
            adult_category=request.data.get("adult_category", ""),
            target_count=min(100, int(request.data.get("target_count", 25))),
            batch_size=min(50, int(request.data.get("batch_size", 25))),
        )
        updated = run_generation_batch(job)
        return Response(
            {
                "id": str(updated.id),
                "status": updated.status,
                "created_drafts_count": updated.created_drafts_count,
                "last_error": updated.last_error,
            },
            status=status.HTTP_201_CREATED,
        )


def _serialize_admin_template(t: QuestionTemplate, *, include_playtest_meta: bool = False) -> dict:
    locs: dict[str, str] = {}
    opts_map: dict[str, list] = {}
    for loc_item in t.localizations.all():
        if not loc_item.is_archived and loc_item.locale == "en":
            locs[loc_item.locale] = loc_item.prompt_text
            if loc_item.options_localized:
                opts_map[loc_item.locale] = list(loc_item.options_localized)
    opt_schema = t.option_schema if isinstance(t.option_schema, dict) else {}
    cvc_meta = parse_couple_vs_couple_meta(
        locs.get("en", ""),
        targeting_type=t.targeting_type,
        stored_meta=opt_schema.get("cvc_meta"),
    )
    data = {
        "id": str(t.id),
        "canonical_key": t.canonical_key,
        "game_id": t.game_id,
        "prompt_kind": t.prompt_kind,
        "maturity_bucket": t.maturity_bucket,
        "content_pack": t.content_pack,
        "intensity": t.intensity,
        "targeting_type": t.targeting_type,
        "physical_contact_type": t.physical_contact_type,
        "coordination_mode": str(opt_schema.get("coordination_mode") or "engine_tracked"),
        "timer_hint_seconds": t.timer_hint_seconds,
        "cvc_meta": cvc_meta,
        "provenance": t.provenance,
        "review_status": t.review_status,
        "lifecycle_state": t.lifecycle_state,
        "quality_score": t.quality_score,
        "concept_family": t.concept_family,
        "primary_mood": t.primary_mood,
        "localizations": locs,
        "options": opts_map,
    }
    if include_playtest_meta:
        data["is_draft_playtest"] = t.review_status in {ReviewStatus.DRAFT, ReviewStatus.IN_REVIEW}
    return data


def _apply_template_filters(qs, params):
    review_status = params.get("status", ReviewStatus.DRAFT)
    if review_status and review_status != "all":
        qs = qs.filter(review_status=review_status)
    for field in ("game_id", "primary_mood", "maturity_bucket", "targeting_type", "provenance", "content_pack"):
        val = params.get(field)
        if val:
            qs = qs.filter(**{field: val})
    intensity = params.get("intensity")
    if intensity and str(intensity).isdigit():
        qs = qs.filter(intensity=int(intensity))
    search_q = (params.get("q") or "").strip()
    if search_q:
        from django.db.models import Q

        qs = qs.filter(
            Q(canonical_key__icontains=search_q)
            | Q(concept_family__icontains=search_q)
            | Q(localizations__prompt_text__icontains=search_q, localizations__is_archived=False, localizations__locale="en")
        ).distinct()
    return qs


class AdminTemplateListView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def get(self, request):
        qs = _apply_template_filters(
            QuestionTemplate.objects.filter(
                localizations__locale="en", localizations__is_archived=False,
            ).distinct().prefetch_related("localizations"),
            request.query_params,
        )
        try:
            limit = max(1, min(200, int(request.query_params.get("limit", 50))))
        except ValueError:
            limit = 50
        try:
            offset = max(0, int(request.query_params.get("offset", 0)))
        except ValueError:
            offset = 0
        items = [_serialize_admin_template(t) for t in qs.order_by("-updated_at", "-created_at")[offset : offset + limit]]
        return Response(items)


class AdminDraftPlaytestPoolView(APIView):
    """Restricted staff/reviewer-only playtest deck for draft/in-review content (never exposed to ordinary users)."""

    permission_classes = [IsReviewerOrStaff]

    def get(self, request):
        qs = QuestionTemplate.objects.filter(
            review_status__in=[ReviewStatus.DRAFT, ReviewStatus.IN_REVIEW],
            is_synthetic=False,
            localizations__locale="en",
            localizations__is_archived=False,
        ).distinct().prefetch_related("localizations")
        for field in ("game_id", "primary_mood", "maturity_bucket", "targeting_type", "content_pack"):
            val = request.query_params.get(field)
            if val:
                qs = qs.filter(**{field: val})
        intensity = request.query_params.get("intensity")
        if intensity and str(intensity).isdigit():
            qs = qs.filter(intensity=int(intensity))
        try:
            limit = max(1, min(100, int(request.query_params.get("limit", 30))))
        except ValueError:
            limit = 30
        group_id = request.query_params.get("group_id")
        if group_id:
            try:
                group_id = UUID(group_id)
            except ValueError:
                return Response({"detail": "Invalid saved group."}, status=status.HTTP_400_BAD_REQUEST)
            group = SavedGroup.objects.filter(id=group_id, owner=request.user, is_archived=False).first()
            if group is None:
                return Response({"detail": "Saved group not found."}, status=status.HTTP_404_NOT_FOUND)
            profiles = [
                membership.player for membership in group.memberships.select_related("player")
                if not membership.player.is_archived
            ]
            if len(profiles) < 2:
                return Response({"detail": "Add at least two active players to the saved group."}, status=status.HTTP_400_BAD_REQUEST)
            cap = compute_max_allowed_maturity(profiles)
            maturity_modes = ("normal", "teen", "adult")
            requested = group.default_config.get("maturity_mode", "normal")
            if requested not in maturity_modes:
                requested = "normal"
            mode = maturity_modes[min(maturity_modes.index(requested), maturity_modes.index(cap))]
            session = GameSession(owner=request.user, configuration=group.default_config)
            retrieval = QuestionRetrievalEngine(session)
            excluded_topics, intensity_cap, allow_contact = retrieval._compute_boundary_profile(profiles)
            ages = [profile.age for profile in profiles if profile.age is not None]
            relations = _build_relationship_map(request.user, [str(profile.id) for profile in profiles])
            couples = extract_confirmed_couples(relations, profiles)
            qs = qs.filter(
                maturity_bucket__in=allowed_maturity_buckets(mode),
                minimum_age__lte=min(ages) if ages else 0,
                intensity__lte=intensity_cap,
                group_size_min__lte=len(profiles),
                group_size_max__gte=len(profiles),
                privacy_level="public",
            )
            items = []
            rng = random.Random()
            for template in qs.order_by("?").iterator(chunk_size=100):
                if template.maximum_age_if_applicable is not None and ages and max(ages) > template.maximum_age_if_applicable:
                    continue
                if mode != "adult" and "spicy" in [template.primary_mood, *(template.mood_tags or [])]:
                    continue
                if excluded_topics & {str(topic).lower() for topic in (template.topic_tags or [])}:
                    continue
                if template.physical_contact_type != "none" and not allow_contact:
                    continue
                ok, names, _, _, _ = retrieval._resolve_targeting_and_vars(
                    template, profiles=profiles, active_player=rng.choice(profiles),
                    rel_map=relations, couples=couples, rng=rng,
                )
                if not ok:
                    continue
                card = _serialize_admin_template(template, include_playtest_meta=True)
                prompt = _render_with_vars(card["localizations"]["en"], names)
                options = [_render_with_vars(option, names) for option in card["options"].get("en", [])]
                meta = parse_couple_vs_couple_meta(
                    prompt, targeting_type=template.targeting_type,
                    stored_meta=(template.option_schema or {}).get("cvc_meta"), vars_map=names,
                )
                if meta:
                    meta = {key: _render_with_vars(text, names) for key, text in meta.items()}
                if any(re.search(r"\{[a-z0-9_]+\}", value) for value in [prompt, *options, *(meta or {}).values()]):
                    continue
                card["localizations"] = {"en": prompt}
                card["options"] = {"en": options}
                card["cvc_meta"] = meta
                if template.requires_mutual_willingness or template.physical_contact_type != "none":
                    card["consent_notice"] = OPTIONAL_CONTACT_NOTICE
                items.append(card)
                if len(items) >= limit:
                    break
            return Response({"mode": "facilitated_group", "items": items})

        total_matching = qs.count()
        items = [
            _serialize_admin_template(t, include_playtest_meta=True)
            for t in qs.order_by("?", "-created_at")[:limit]
        ]
        return Response({
            "mode": "restricted_draft_playtest", "total_matching": total_matching, "items": items,
        })


class AdminTemplateHistoryView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def get(self, request, template_id):
        tmpl = QuestionTemplate.objects.filter(id=template_id).first()
        if not tmpl:
            return Response({"detail": "Template not found."}, status=status.HTTP_404_NOT_FOUND)
        reviews = tmpl.reviews.select_related("reviewer").order_by("-created_at")[:50]
        return Response(
            {
                "id": str(tmpl.id),
                "canonical_key": tmpl.canonical_key,
                "review_status": tmpl.review_status,
                "lifecycle_state": tmpl.lifecycle_state,
                "reviews": [
                    {
                        "id": str(r.id),
                        "decision": r.decision,
                        "notes": r.notes,
                        "reviewer": r.reviewer.email if r.reviewer else "system",
                        "created_at": r.created_at.isoformat(),
                    }
                    for r in reviews
                ],
            }
        )


class AdminTemplateReviewView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def post(self, request, template_id):
        decision = request.data.get("decision")
        if decision not in {ReviewStatus.APPROVED, ReviewStatus.REJECTED, ReviewStatus.RETIRED, "rewrite"}:
            return Response({"detail": "Invalid decision."}, status=status.HTTP_400_BAD_REQUEST)
        tmpl = QuestionTemplate.objects.filter(id=template_id).first()
        if not tmpl:
            return Response({"detail": "Template not found."}, status=status.HTTP_404_NOT_FOUND)

        en_edit = request.data.get("en")
        if en_edit is not None:
            txt_clean = str(en_edit).strip()
            if any("\u0900" <= char <= "\u097f" for char in txt_clean):
                return Response({"detail": "Use English prompt text."}, status=status.HTTP_400_BAD_REQUEST)
            if len(txt_clean) < 5:
                return Response({"detail": "English text is too short."}, status=status.HTTP_400_BAD_REQUEST)
            screen = screen_template_content(
                txt_clean,
                maturity_bucket=tmpl.maturity_bucket,
                game_id=tmpl.game_id,
                prompt_kind=tmpl.prompt_kind,
                allowed_relationships=tmpl.allowed_relationships,
                physical_contact_type=tmpl.physical_contact_type,
                targeting_type=tmpl.targeting_type,
                check_game_format=False,
            )
            if not screen.passed:
                return Response({"detail": " ".join(screen.reasons)}, status=status.HTTP_400_BAD_REQUEST)

        target_status = ReviewStatus.IN_REVIEW if decision == "rewrite" else decision
        target_lifecycle = (
            LifecycleState.APPROVED
            if decision == ReviewStatus.APPROVED
            else LifecycleState.REVISION_REQUIRED
            if decision == "rewrite"
            else LifecycleState.REJECTED
            if decision == ReviewStatus.REJECTED
            else LifecycleState.RETIRED
        )

        with transaction.atomic():
            tmpl.review_status = target_status
            tmpl.lifecycle_state = target_lifecycle
            update_fields = ["review_status", "lifecycle_state", "updated_at"]
            if en_edit is not None:
                en_clean = str(en_edit).strip()
                tmpl.canonical_hash = compute_canonical_hash(tmpl.game_id, en_clean)
                update_fields.append("canonical_hash")
                QuestionLocalization.objects.filter(
                    template=tmpl, locale="en", is_archived=False
                ).update(prompt_text=en_clean, review_status=target_status)
            tmpl.save(update_fields=update_fields)
            tmpl.localizations.filter(locale="en", is_archived=False).update(review_status=target_status)
            ContentReview.objects.create(
                template=tmpl,
                reviewer=request.user,
                decision=target_status,
                notes=str(request.data.get("notes", ""))[:500],
            )
        return Response(
            {
                "id": str(tmpl.id),
                "review_status": tmpl.review_status,
                "lifecycle_state": tmpl.lifecycle_state,
            }
        )


class AdminTemplateBatchReviewView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def post(self, request):
        decision = request.data.get("decision")
        if decision not in {ReviewStatus.APPROVED, ReviewStatus.REJECTED, ReviewStatus.RETIRED, "rewrite"}:
            return Response({"detail": "Invalid decision."}, status=status.HTTP_400_BAD_REQUEST)
        template_ids = request.data.get("template_ids")
        if not isinstance(template_ids, list) or not template_ids or len(template_ids) > 100:
            return Response(
                {"detail": "Provide between 1 and 100 template_ids."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        target_status = ReviewStatus.IN_REVIEW if decision == "rewrite" else decision
        target_lifecycle = (
            LifecycleState.APPROVED
            if decision == ReviewStatus.APPROVED
            else LifecycleState.REVISION_REQUIRED
            if decision == "rewrite"
            else LifecycleState.REJECTED
            if decision == ReviewStatus.REJECTED
            else LifecycleState.RETIRED
        )
        notes = str(request.data.get("notes", ""))[:500]
        updated_count = 0
        with transaction.atomic():
            templates = list(QuestionTemplate.objects.filter(id__in=template_ids))
            for tmpl in templates:
                tmpl.review_status = target_status
                tmpl.lifecycle_state = target_lifecycle
                tmpl.save(update_fields=["review_status", "lifecycle_state", "updated_at"])
                tmpl.localizations.filter(locale="en", is_archived=False).update(review_status=target_status)
                ContentReview.objects.create(
                    template=tmpl,
                    reviewer=request.user,
                    decision=target_status,
                    notes=notes,
                )
                updated_count += 1
        return Response(
            {
                "updated_count": updated_count,
                "review_status": target_status,
                "lifecycle_state": target_lifecycle,
            }
        )


class AdminReportListResolveView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def get(self, request):
        reports = ContentReport.objects.all()[:50]
        return Response(
            [
                {
                    "id": str(r.id),
                    "reason": r.reason,
                    "details": r.details,
                    "status": r.status,
                    "template_id": str(r.template_id) if r.template_id else None,
                    "created_at": r.created_at.isoformat(),
                }
                for r in reports
            ]
        )

    def post(self, request, report_id):
        report = ContentReport.objects.filter(id=report_id).first()
        if not report:
            return Response({"detail": "Report not found."}, status=status.HTTP_404_NOT_FOUND)
        action = request.data.get("status", ReportStatus.DISMISSED)
        if action not in {ReportStatus.QUARANTINED, ReportStatus.DISMISSED, ReportStatus.RETIRED}:
            return Response({"detail": "Invalid status."}, status=status.HTTP_400_BAD_REQUEST)
        report.status = action
        report.resolved_by = request.user
        report.save(update_fields=["status", "resolved_by", "updated_at"])
        if action == ReportStatus.RETIRED and report.template:
            report.template.review_status = ReviewStatus.RETIRED
            report.template.save(update_fields=["review_status", "updated_at"])
        return Response({"id": str(report.id), "status": report.status})


class RetrievalIntelligenceView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def get(self, request):
        top_exposed = list(
            QuestionTemplate.objects.filter(review_status=ReviewStatus.APPROVED)
            .order_by("-exposure_count")
            .values("id", "canonical_key", "game_id", "exposure_count", "decline_count", "skip_count")[:10]
        )
        underutilized = list(
            QuestionTemplate.objects.filter(review_status=ReviewStatus.APPROVED, exposure_count=0)
            .values("id", "canonical_key", "game_id")[:10]
        )
        clusters = list(
            QuestionTemplate.objects.exclude(semantic_cluster_id="")
            .values("semantic_cluster_id")
            .annotate(cluster_size=Count("id"))
            .filter(cluster_size__gt=1)
            .order_by("-cluster_size")[:15]
        )
        return Response(
            {
                "retrieval_metrics": get_retrieval_metrics(),
                "top_exposed": top_exposed,
                "underutilized_count": QuestionTemplate.objects.filter(
                    review_status=ReviewStatus.APPROVED, is_synthetic=False, exposure_count=0
                ).count(),
                "underutilized_sample": underutilized,
                "duplicate_clusters": clusters,
            }
        )


class GenerationEstimateView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def get(self, request):
        model_name = request.query_params.get("model", "gemini-3.1-flash-lite")
        batch_size = max(5, min(50, int(request.query_params.get("batch_size", 25))))
        return Response(
            estimate_library_generation_cost(model_name=model_name, batch_size=batch_size)
        )


class ClusterResolveView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def post(self, request):
        cluster_id = str(request.data.get("cluster_id", "")).strip()
        keep_id = str(request.data.get("keep_template_id", "")).strip()
        if not cluster_id or not keep_id:
            return Response(
                {"detail": "cluster_id and keep_template_id are required."},
                status=status.HTTP_400_BAD_REQUEST,
            )
        retired_count = (
            QuestionTemplate.objects.filter(semantic_cluster_id=cluster_id)
            .exclude(id=keep_id)
            .update(review_status=ReviewStatus.RETIRED, lifecycle_state=LifecycleState.RETIRED)
        )
        return Response({"cluster_id": cluster_id, "retired_count": retired_count})


class PlaytestFeedbackView(APIView):
    """Collect anonymous entertainment & naturalness feedback without storing private answers."""

    def post(self, request):
        try:
            template_id = UUID(str(request.data.get("template_id")))
        except ValueError:
            return Response({"detail": "Invalid card ID."}, status=status.HTTP_400_BAD_REQUEST)
        templates = QuestionTemplate.objects.filter(localizations__locale="en", localizations__is_archived=False)
        if not IsReviewerOrStaff().has_permission(request, self):
            templates = templates.filter(review_status=ReviewStatus.APPROVED)
        tmpl = templates.filter(id=template_id).first()
        if not tmpl:
            return Response({"detail": "Template not found."}, status=status.HTTP_404_NOT_FOUND)

        questions = {"entertaining", "memorable_reaction", "interaction", "predictable", "confusing", "similar_again"}
        answers = request.data.get("entertainment_answers")
        if answers is not None and (
            not isinstance(answers, dict)
            or not answers
            or not answers.keys() <= questions
            or any(type(value) is not bool for value in answers.values())
        ):
            return Response({"detail": "Choose yes or no for each answer you share."}, status=status.HTTP_400_BAD_REQUEST)
        try:
            score = int(request.data.get("entertaining_score", 7))
        except (TypeError, ValueError):
            score = 7
        score = max(1, min(10, score))

        fb = PlaytestFeedback.objects.create(
            template=tmpl,
            locale="en",
            group_composition="mixed",
            entertainment_answers=answers or {},
            entertaining_score=score,
            created_reaction=bool(request.data.get("created_reaction", True)),
            matched_mood=bool(request.data.get("matched_mood", True)),
            felt_repetitive=bool(request.data.get("felt_repetitive", False)),
            natural_wording=bool(request.data.get("natural_wording", True)),
            relationship_comfortable=bool(request.data.get("relationship_comfortable", True)),
            want_another_round=bool(request.data.get("want_another_round", True)),
            would_recommend=bool(request.data.get("would_recommend", True)),
        )
        return Response(
            {"id": str(fb.id)},
            status=status.HTTP_201_CREATED,
        )


class QualityOverviewView(APIView):
    permission_classes = [IsReviewerOrStaff]

    def get(self, request):
        lifecycle_rows = (
            QuestionTemplate.objects.filter(is_synthetic=False)
            .values("lifecycle_state")
            .annotate(total=Count("id"))
        )
        lifecycle_counts = {r["lifecycle_state"]: r["total"] for r in lifecycle_rows}

        eval_qs = ContentQualityEvaluation.objects.all()
        eval_agg = eval_qs.aggregate(
            avg_overall=Avg("overall_score"),
            min_overall=Min("overall_score"),
            min_dimension=Min("min_dimension_score"),
        )
        passed_evals = eval_qs.filter(passed_all_gates=True).count()
        total_evals = eval_qs.count()

        feedback = PlaytestFeedback.objects.filter(locale="en")
        fb_qs = feedback.filter(entertainment_answers={})
        fb_agg = fb_qs.aggregate(avg_score=Avg("entertaining_score"))
        fb_total = fb_qs.count()
        entertainment_counts = {}
        for answers in feedback.exclude(entertainment_answers={}).values_list("entertainment_answers", flat=True):
            for question, answer in answers.items():
                counts = entertainment_counts.setdefault(question, {"yes": 0, "no": 0})
                counts["yes" if answer else "no"] += 1

        return Response(
            {
                "lifecycle_counts": lifecycle_counts,
                "evaluation_summary": {
                    "total_evaluated": total_evals,
                    "passed_all_gates": passed_evals,
                    "rejected_or_failed": max(0, total_evals - passed_evals),
                    "avg_overall_score": round(float(eval_agg["avg_overall"] or 0.0), 2),
                    "min_overall_score": round(float(eval_agg["min_overall"] or 0.0), 2),
                    "min_dimension_score": round(float(eval_agg["min_dimension"] or 0.0), 2),
                },
                "playtesting_summary": {
                    "total_feedback": feedback.count(),
                    "entertainment_answers": entertainment_counts,
                    "avg_entertaining_score": round(float(fb_agg["avg_score"] or 0.0), 2),
                    "want_another_round_pct": round(
                        (fb_qs.filter(want_another_round=True).count() / max(1, fb_total)) * 100,
                        1,
                    )
                    if fb_total
                    else 0.0,
                    "natural_wording_pct": round(
                        (fb_qs.filter(natural_wording=True).count() / max(1, fb_total)) * 100,
                        1,
                    )
                    if fb_total
                    else 0.0,
                },
            }
        )

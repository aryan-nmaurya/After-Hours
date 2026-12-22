from __future__ import annotations

import html
import random
import re
import time
from dataclasses import dataclass, field

from django.core.cache import cache
from django.db import IntegrityError, transaction
from django.db.models import F

from apps.content.eligibility import (
    blocked_in_family_setting,
    effective_prohibited_relationships,
    needs_confirmed_couple,
    room_has_family,
)
from apps.content.models import (
    MaturityBucket,
    QuestionLocalization,
    QuestionTemplate,
    ReviewStatus,
)
from apps.content.mood_engine import MoodOrchestrationEngine
from apps.content.quotas import LEGACY_MOOD_ALIASES
from apps.content.selector import (
    _build_relationship_map,
    allowed_maturity_buckets,
    compute_max_allowed_maturity,
)
from apps.history.models import QuestionExposure
from apps.players.models import PlayerProfile
from apps.relationships.services import (
    extract_confirmed_couples,
    extract_eligible_pairs_for_labels,
    resolve_pair_from_map,
)

OPTIONAL_CONTACT_NOTICE = (
    "Optional — participation is voluntary and all affected players must be willing. Decline anytime without penalty."
)

METRICS_CACHE_KEY = "ah:retrieval:metrics"


@dataclass
class RetrievedPrompt:
    template: QuestionTemplate
    localization: QuestionLocalization
    rendered_text: str
    secondary_text: str
    options: list[str]
    target_player: PlayerProfile | None
    targeted_couple_keys: list[str]
    relationship_badge: str | None
    optional_contact_notice: str | None
    targeting_type: str
    selected_mood: str = "funny"
    targeting_variables: dict[str, str] = field(default_factory=dict)
    target_intensity: int = 2
    is_surprise_round: bool = False
    surprise_event: str | None = None


def _record_retrieval_metric(latency_ms: float, cache_hit: bool, exhausted: bool = False) -> None:
    metrics = cache.get(METRICS_CACHE_KEY) or {
        "total_calls": 0,
        "cache_hits": 0,
        "exhaustions": 0,
        "latencies_ms": [],
    }
    metrics["total_calls"] = int(metrics.get("total_calls", 0)) + 1
    if cache_hit:
        metrics["cache_hits"] = int(metrics.get("cache_hits", 0)) + 1
    if exhausted:
        metrics["exhaustions"] = int(metrics.get("exhaustions", 0)) + 1
    lats = list(metrics.get("latencies_ms", []))[-199:]
    lats.append(round(latency_ms, 2))
    metrics["latencies_ms"] = lats
    cache.set(METRICS_CACHE_KEY, metrics, timeout=86400)


def get_retrieval_metrics() -> dict:
    metrics = cache.get(METRICS_CACHE_KEY) or {
        "total_calls": 0,
        "cache_hits": 0,
        "exhaustions": 0,
        "latencies_ms": [],
    }
    lats = sorted(metrics.get("latencies_ms", []))
    total = metrics.get("total_calls", 0)
    hits = metrics.get("cache_hits", 0)
    p95 = lats[int(len(lats) * 0.95)] if lats else 0.0
    return {
        "total_calls": total,
        "cache_hit_rate": round(hits / total, 4) if total else 0.0,
        "exhaustions": metrics.get("exhaustions", 0),
        "p95_latency_ms": p95,
    }


def invalidate_session_pools(session_id: str, game_slugs: list[str] | None = None) -> None:
    cache.delete(f"ah:buffer:{session_id}")
    for slug in game_slugs or [
        "truth_or_dare",
        "never_have_i_ever",
        "most_likely_to",
        "would_you_rather",
        "this_or_that",
        "rapid_fire",
        "five_second_rule",
        "hot_seat",
        "wrong_answers_only",
        "finish_the_sentence",
        "two_truths_and_a_lie",
        "friendship_test",
    ]:
        cache.delete(f"ah:pool:{session_id}:{slug}")


def _render_with_vars(text: str, vars_map: dict[str, str]) -> str:
    rendered = text
    for key, val in vars_map.items():
        rendered = rendered.replace(f"{{{key}}}", html.escape(val))
    return rendered


_CVC_PREFIX_RE = re.compile(
    r"^\s*(?P<a>[^:]+?\s*&\s*[^:]+?)\s+vs\.?\s+(?P<b>[^:]+?\s*&\s*[^:]+?)\s*:\s*(?P<body>.+)$",
    re.IGNORECASE | re.DOTALL,
)
_CVC_SCORING_RE = re.compile(
    r"\s*(?P<score>(?:match|trio|clean\s+win|cheer|zyada\s+taali|win|point|sync)[^.;!]*=\s*[^.;!]+)(?:[;,.]\s*(?:tie(?:\s+pe)?\s*:?\s*(?P<tie>[^!]+!?))?)?\s*$",
    re.IGNORECASE,
)


def parse_couple_vs_couple_meta(
    prompt_text: str,
    *,
    targeting_type: str,
    stored_meta: dict | None = None,
    vars_map: dict[str, str] | None = None,
) -> dict | None:
    """Extract clean structured matchup, instruction, scoring, and tie-breaker UI metadata for COUPLE_VS_COUPLE cards."""
    if targeting_type != "COUPLE_VS_COUPLE":
        return None

    couple_a_label = ""
    couple_b_label = ""
    if vars_map:
        c1a = vars_map.get("couple_1_player_1", "").strip()
        c1b = vars_map.get("couple_1_player_2", "").strip()
        c2a = vars_map.get("couple_2_player_1", "").strip()
        c2b = vars_map.get("couple_2_player_2", "").strip()
        if c1a and c1b:
            couple_a_label = f"{c1a} & {c1b}"
        if c2a and c2b:
            couple_b_label = f"{c2a} & {c2b}"

    body = prompt_text.strip()
    m = _CVC_PREFIX_RE.match(body)
    if m:
        if not couple_a_label:
            couple_a_label = m.group("a").strip()
        if not couple_b_label:
            couple_b_label = m.group("b").strip()
        body = m.group("body").strip()

    scoring_rule = str((stored_meta or {}).get("scoring_rule") or "").strip()
    tie_breaker = str((stored_meta or {}).get("tie_breaker") or "").strip()
    instructions = body
    sm = _CVC_SCORING_RE.search(body)
    if sm:
        if not scoring_rule:
            scoring_rule = sm.group("score").strip().replace("=", " = ")
        if not tie_breaker and sm.group("tie"):
            tie_breaker = sm.group("tie").strip()
        stripped = body[: sm.start()].strip()
        if stripped:
            instructions = stripped

    matchup_label = (
        f"{couple_a_label} vs {couple_b_label}"
        if couple_a_label and couple_b_label
        else ""
    )
    return {
        "couple_a_label": couple_a_label,
        "couple_b_label": couple_b_label,
        "matchup_label": matchup_label,
        "instructions": instructions,
        "scoring_rule": scoring_rule,
        "tie_breaker": tie_breaker,
    }


class QuestionRetrievalEngine:
    """Centralized, deterministic, cache-backed question retrieval and anti-repetition engine."""

    BUFFER_LOW_WATER = 5
    BUFFER_SIZE = 16

    def __init__(self, session):
        self.session = session

    def _active_profiles(self) -> list[PlayerProfile]:
        profiles: list[PlayerProfile] = []
        for sp in (
            self.session.players.filter(is_active=True)
            .select_related("source_profile")
            .order_by("seat_order")
        ):
            if sp.source_profile:
                profiles.append(sp.source_profile)
            else:
                profiles.append(
                    PlayerProfile(
                        id=sp.id,
                        owner=self.session.owner,
                        display_name=sp.display_name,
                        age=sp.age_snapshot,
                        age_band=sp.age_band_snapshot,
                        adult_verified=sp.adult_confirmed,
                        comfort_boundaries=sp.comfort_boundaries_snapshot or {},
                    )
                )
        return profiles

    def _get_exposure_sets(self) -> tuple[set[str], set[str]]:
        tpl_key = f"ah:exp_tpl:{self.session.id}"
        cls_key = f"ah:exp_cls:{self.session.id}"
        tpl_ids = cache.get(tpl_key)
        cls_ids = cache.get(cls_key)
        if tpl_ids is not None and cls_ids is not None:
            return set(tpl_ids), set(cls_ids)

        rows = QuestionExposure.objects.filter(session=self.session).values_list(
            "template_id", "cluster_id"
        )
        reconstructed_tpl = {str(tid) for tid, _ in rows if tid}
        reconstructed_cls = {cid for _, cid in rows if cid}
        cache.set(tpl_key, list(reconstructed_tpl), timeout=43200)
        cache.set(cls_key, list(reconstructed_cls), timeout=43200)
        return reconstructed_tpl, reconstructed_cls

    def _mark_exposed_in_cache(self, template_id: str, cluster_id: str) -> None:
        tpl_key = f"ah:exp_tpl:{self.session.id}"
        cls_key = f"ah:exp_cls:{self.session.id}"
        tpl_ids, cls_ids = self._get_exposure_sets()
        tpl_ids.add(str(template_id))
        if cluster_id:
            cls_ids.add(cluster_id)
        cache.set(tpl_key, list(tpl_ids), timeout=43200)
        cache.set(cls_key, list(cls_ids), timeout=43200)

    def _compute_boundary_profile(self, profiles: list[PlayerProfile]) -> tuple[set[str], int, bool]:
        excluded_topics: set[str] = set()
        try:
            max_int = max(1, min(5, int((self.session.configuration or {}).get("max_intensity", 5))))
        except (TypeError, ValueError):
            max_int = 5
        allow_contact = True
        for p in profiles:
            cb = p.comfort_boundaries or {}
            for t in cb.get("excluded_topics", []):
                excluded_topics.add(str(t).lower())
            p_max = cb.get("max_intensity", 5)
            try:
                max_int = min(max_int, int(p_max))
            except (TypeError, ValueError):
                pass
            if cb.get("allow_physical_contact") is False:
                allow_contact = False
        return excluded_topics, max_int, allow_contact

    def _load_or_build_pool(
        self,
        *,
        game_id: str,
        prompt_kind: str | None,
        effective_mode: str,
        min_group_age: int,
        group_size: int,
        max_intensity: int,
    ) -> tuple[list[str], bool]:
        pool_key = f"ah:pool:{self.session.id}:{game_id}"
        scope = ("en", prompt_kind, effective_mode, min_group_age, group_size, max_intensity)
        cached = cache.get(pool_key)
        if isinstance(cached, dict) and cached.get("scope") == scope:
            return list(cached["ids"]), True

        allowed_buckets = allowed_maturity_buckets(effective_mode)
        qs = QuestionTemplate.objects.filter(
            game_id=game_id,
            review_status=ReviewStatus.APPROVED,
            is_synthetic=False,
            localizations__locale="en",
            localizations__is_archived=False,
            localizations__review_status=ReviewStatus.APPROVED,
            maturity_bucket__in=allowed_buckets,
            minimum_age__lte=min_group_age,
            intensity__lte=max_intensity,
            group_size_min__lte=group_size,
            group_size_max__gte=group_size,
        )
        if prompt_kind:
            qs = qs.filter(prompt_kind=prompt_kind)

        # Bounded index-ordered fetch; never ORDER BY RANDOM()
        ids = [str(tid) for tid in qs.distinct().order_by("exposure_count", "id").values_list("id", flat=True)[:500]]
        cache.set(pool_key, {"scope": scope, "ids": ids}, timeout=1800)
        return ids, False

    def _resolve_targeting_and_vars(
        self,
        tmpl: QuestionTemplate,
        *,
        profiles: list[PlayerProfile],
        active_player: PlayerProfile | None,
        rel_map: dict,
        couples: list[tuple[PlayerProfile, PlayerProfile]],
        rng: random.Random,
    ) -> tuple[bool, dict[str, str], PlayerProfile | None, list[str], str | None]:
        allowed_rels = set(tmpl.allowed_relationships or ["any"])
        prohibited_rels = effective_prohibited_relationships(tmpl)
        couple_counts = dict(self.session.couple_exposure_counts or {})
        ttype = tmpl.targeting_type or "INDIVIDUAL"
        if room_has_family(rel_map, [str(p.id) for p in profiles]) and blocked_in_family_setting(tmpl):
            return False, {}, None, [], None
        romantic_labels = {"partners", "spouses"}

        # Legacy targeting_roles fallback
        if ttype == "INDIVIDUAL" and (
            tmpl.targeting_roles == "pair" or "{target_name}" in (tmpl.placeholders or [])
        ):
            ttype = "PAIR"

        if ttype in {"MULTI_PAIR", "COUPLE_VS_COUPLE"}:
            couples = [
                (a, b) for a, b in couples
                if (
                    (labels := resolve_pair_from_map(rel_map, str(a.id), str(b.id)).all_labels)
                    and not labels & prohibited_rels
                    and ("any" in allowed_rels or labels & allowed_rels)
                )
            ]
            min_pairs = max(2, int(tmpl.min_eligible_pairs or 2))
            if len(couples) < min_pairs:
                return False, {}, None, [], None
            # Couple fairness: sort couples by least exposed in session
            sorted_couples = sorted(
                couples,
                key=lambda c: (couple_counts.get(f"{c[0].id}:{c[1].id}", 0), rng.random()),
            )
            c1, c2 = sorted_couples[0], sorted_couples[1]
            c_keys = [f"{c1[0].id}:{c1[1].id}", f"{c2[0].id}:{c2[1].id}"]
            vars_map = {
                "couple_1_player_1": c1[0].display_name,
                "couple_1_player_2": c1[1].display_name,
                "couple_2_player_1": c2[0].display_name,
                "couple_2_player_2": c2[1].display_name,
                "player_name": c1[0].display_name,
                "partner_name": c1[1].display_name,
                "target_name": c1[1].display_name,
            }
            return True, vars_map, c1[1], c_keys, "partners"

        if ttype == "PAIR":
            if len(profiles) < 2:
                return False, {}, None, [], None
            is_romantic = needs_confirmed_couple(tmpl) or bool(allowed_rels <= romantic_labels)
            if is_romantic:
                couples = [
                    (a, b) for a, b in couples
                    if (
                        (labels := resolve_pair_from_map(rel_map, str(a.id), str(b.id)).all_labels)
                        and not labels & prohibited_rels
                        and ("any" in allowed_rels or labels & allowed_rels)
                    )
                ]
                if not couples:
                    return False, {}, None, [], None
                sorted_couples = sorted(
                    couples,
                    key=lambda c: (couple_counts.get(f"{c[0].id}:{c[1].id}", 0), rng.random()),
                )
                c1 = sorted_couples[0]
                p_main, p_part = (c1[0], c1[1]) if (not active_player or str(active_player.id) == str(c1[0].id)) else (c1[1], c1[0])
                c_key = f"{c1[0].id}:{c1[1].id}"
                return (
                    True,
                    {
                        "player_name": p_main.display_name,
                        "partner_name": p_part.display_name,
                        "target_name": p_part.display_name,
                        "couple_1_player_1": c1[0].display_name,
                        "couple_1_player_2": c1[1].display_name,
                    },
                    p_part,
                    [c_key],
                    "partners",
                )

            pairs = extract_eligible_pairs_for_labels(
                rel_map,
                profiles,
                allowed_rels,
                prohibited_rels,
                require_romantic=is_romantic and "any" not in allowed_rels,
            )
            if active_player:
                active_pairs = [
                    pr for pr in pairs if str(pr[0].id) == str(active_player.id) or str(pr[1].id) == str(active_player.id)
                ]
                if active_pairs or tmpl.game_id == "friendship_test":
                    pairs = active_pairs
            if not pairs:
                return False, {}, None, [], None
            target_counts = getattr(self, "target_counts", {})
            def target_count(pair):
                a, b, _ = pair
                target = a if active_player and b.id == active_player.id else b
                return target_counts.get(target.id, 0)

            min_targets = min(map(target_count, pairs))
            p1, p2, badge = rng.choice([pair for pair in pairs if target_count(pair) == min_targets])
            main_p, other_p = (p1, p2) if (not active_player or str(p1.id) == str(active_player.id)) else (p2, p1)
            return (
                True,
                {
                    "player_name": main_p.display_name,
                    "target_name": other_p.display_name,
                    "partner_name": other_p.display_name,
                    "friend_name": other_p.display_name,
                    "sibling_name": other_p.display_name,
                },
                other_p,
                [],
                badge,
            )

        # Non-pair cards can require an eligible relationship somewhere in the room.
        if "any" not in allowed_rels or prohibited_rels:
            if prohibited_rels and any(
                resolve_pair_from_map(rel_map, str(a.id), str(b.id)).all_labels & prohibited_rels
                for i, a in enumerate(profiles) for b in profiles[i + 1:]
            ):
                return False, {}, None, [], None
            if "any" not in allowed_rels and not extract_eligible_pairs_for_labels(
                rel_map, profiles, allowed_rels, prohibited_rels,
            ):
                return False, {}, None, [], None

        if ttype in {"SUBGROUP", "TEAM"}:
            if len(profiles) < 2:
                return False, {}, None, [], None
            subset = rng.sample(profiles, k=min(len(profiles), max(2, len(profiles) // 2)))
            names = ", ".join(p.display_name for p in subset)
            main_p = active_player or subset[0]
            return (
                True,
                {
                    "player_name": main_p.display_name,
                    "selected_subgroup": names,
                },
                None,
                [],
                None,
            )

        main_p = active_player or profiles[0]
        other_p = next((p for p in profiles if str(p.id) != str(main_p.id)), profiles[-1])
        return (
            True,
            {
                "player_name": main_p.display_name,
                "target_name": other_p.display_name,
                "friend_name": other_p.display_name,
            },
            None,
            [],
            None,
        )

    def select_next_prompt(
        self,
        *,
        game_id: str,
        prompt_kind: str | None = None,
        active_player: PlayerProfile | None = None,
        rng: random.Random | None = None,
    ) -> RetrievedPrompt | None:
        t_start = time.perf_counter()
        rng = rng or random.Random()
        profiles = self._active_profiles()
        self.target_counts = {
            profile_id or player_id: count for profile_id, player_id, count in
            self.session.players.filter(is_active=True).values_list("source_profile_id", "id", "targeted_count")
        }
        if not profiles:
            return None

        # Step 2-5: Age ceiling & safety profile
        capped_mode = compute_max_allowed_maturity(profiles)
        mode_order = [MaturityBucket.NORMAL, MaturityBucket.TEEN, MaturityBucket.ADULT]
        requested_mode = self.session.maturity_mode or MaturityBucket.NORMAL
        effective_mode = (
            requested_mode
            if mode_order.index(requested_mode) <= mode_order.index(capped_mode)
            else capped_mode
        )
        known_ages = [p.age for p in profiles if p.age is not None]
        min_group_age = (
            min(known_ages)
            if known_ages
            else (18 if effective_mode == "adult" else 13 if effective_mode == "teen" else 0)
        )
        max_group_age = max(known_ages) if known_ages else min_group_age

        excluded_topics, max_intensity, allow_physical_contact = self._compute_boundary_profile(profiles)
        declined_tpl_ids = {str(x) for x in (self.session.declined_template_ids or [])}
        declined_contacts = {str(x) for x in (self.session.declined_contact_types or [])}

        exposed_tpl_ids, exposed_clusters = self._get_exposure_sets()
        rel_map = _build_relationship_map(self.session.owner, [str(p.id) for p in profiles])
        couples = extract_confirmed_couples(rel_map, profiles, require_adult_verified=True)

        # Load cached candidate pool
        candidate_ids, cache_hit = self._load_or_build_pool(
            game_id=game_id,
            prompt_kind=prompt_kind,
            effective_mode=effective_mode,
            min_group_age=min_group_age,
            group_size=len(profiles),
            max_intensity=max_intensity,
        )

        # Subtract exposed and declined IDs before DB fetch
        remaining_ids = [
            cid for cid in candidate_ids if cid not in exposed_tpl_ids and cid not in declined_tpl_ids
        ]
        if not remaining_ids:
            # Exhaustion step: look outside initial cached slice (never relaxing age/relationship/consent or same-session exclusions)
            fallback_qs = QuestionTemplate.objects.filter(
                game_id=game_id,
                review_status=ReviewStatus.APPROVED,
                is_synthetic=False,
                localizations__locale="en",
                localizations__is_archived=False,
                localizations__review_status=ReviewStatus.APPROVED,
                maturity_bucket__in=allowed_maturity_buckets(effective_mode),
                minimum_age__lte=min_group_age,
                intensity__lte=max_intensity,
                group_size_min__lte=len(profiles),
                group_size_max__gte=len(profiles),
            ).exclude(id__in=(exposed_tpl_ids | declined_tpl_ids))
            if prompt_kind:
                fallback_qs = fallback_qs.filter(prompt_kind=prompt_kind)
            remaining_ids = [str(x) for x in fallback_qs.distinct().order_by("id").values_list("id", flat=True)[:250]]

        if not remaining_ids:
            _record_retrieval_metric((time.perf_counter() - t_start) * 1000.0, cache_hit, exhausted=True)
            return None

        templates = list(
            QuestionTemplate.objects.filter(
                id__in=remaining_ids[:200], review_status=ReviewStatus.APPROVED,
                localizations__locale="en", localizations__is_archived=False,
                localizations__review_status=ReviewStatus.APPROVED,
            ).distinct().order_by("id").prefetch_related(
                "localizations"
            )
        )

        # Historical exposure lookup across active participants for 4-tier novelty ranking
        profile_ids = [p.id for p in profiles if p.id]
        hist_rows = QuestionExposure.objects.filter(
            player_id__in=profile_ids,
            template_id__in=[t.id for t in templates],
        ).values_list("template_id", "player_id")
        seen_by_map: dict[str, set[str]] = {}
        for tid, pid in hist_rows:
            seen_by_map.setdefault(str(tid), set()).add(str(pid))

        preferred_moods = {
            MoodOrchestrationEngine.normalize_mood(m)
            for m in (
                self.session.selected_moods
                or (self.session.configuration or {}).get("moods")
                or []
            )
        }
        recent_topics = set(self.session.recent_topics or [])
        mood_engine = MoodOrchestrationEngine()
        recent_mechanics = list(
            self.session.rounds.filter(template_id__isnull=False)
            .order_by("-round_number")
            .values_list("template__targeting_type", "template__prompt_kind", "game_slug")[:1]
        )

        eligible = []
        eligible_mood_counts: dict[str, int] = {}

        scored: list[tuple[float, QuestionTemplate, QuestionLocalization, dict[str, str], PlayerProfile | None, list[str], str | None]] = []

        for tmpl in templates:
            if tmpl.semantic_cluster_id and tmpl.semantic_cluster_id in exposed_clusters:
                continue
            if tmpl.maximum_age_if_applicable is not None and max_group_age > tmpl.maximum_age_if_applicable:
                continue
            raw_moods = {
                LEGACY_MOOD_ALIASES.get(str(m).lower(), str(m).lower())
                for m in ([tmpl.primary_mood] + list(tmpl.mood_tags or []))
                if m
            }
            if effective_mode != MaturityBucket.ADULT and "spicy" in raw_moods:
                continue
            if tmpl.physical_contact_type != "none":
                if not allow_physical_contact or tmpl.physical_contact_type in declined_contacts:
                    continue
            topics = {str(t).lower() for t in (tmpl.topic_tags or [])}
            if topics & excluded_topics:
                continue

            loc = next(
                (
                    l_obj
                    for l_obj in tmpl.localizations.all()
                    if l_obj.locale == "en"
                    and not getattr(l_obj, "is_archived", False)
                    and l_obj.review_status == ReviewStatus.APPROVED
                ),
                None,
            )
            if not loc:
                continue

            ok, vars_map, target_p, couple_keys, badge = self._resolve_targeting_and_vars(
                tmpl,
                profiles=profiles,
                active_player=active_player,
                rel_map=rel_map,
                couples=couples,
                rng=rng,
            )
            if not ok:
                continue

            rendered_text = _render_with_vars(loc.prompt_text, vars_map)
            # Step 14: Validate no unresolved placeholder tokens remain
            if re.search(r"\{[a-z0-9_]+\}", rendered_text):
                continue

            for mood in raw_moods:
                eligible_mood_counts[mood] = eligible_mood_counts.get(mood, 0) + 1
            eligible.append((tmpl, loc, vars_map, target_p, couple_keys, badge, raw_moods, topics))

        round_num = int(self.session.current_round_number or 0) + 1
        mood_plan = mood_engine.plan_next_round(
            mood_mode=getattr(self.session, "mood_mode", "single") or "single",
            selected_moods=list(
                self.session.selected_moods
                or (self.session.configuration or {}).get("moods")
                or []
            ),
            maturity_mode=effective_mode,
            round_number=round_num,
            recent_moods=list(getattr(self.session, "recent_moods", []) or []),
            recent_intensities=list(self.session.recent_intensities or []),
            has_couples=bool(couples),
            max_intensity=max_intensity,
            eligible_mood_counts=eligible_mood_counts,
            rng=rng,
        )
        target_intensity = mood_plan.target_intensity
        if self.session.recent_intensities and self.session.recent_intensities[-1] >= 4:
            lighter = [item for item in eligible if item[0].intensity <= min(3, target_intensity + 1)]
            if lighter:
                eligible = lighter

        for tmpl, loc, vars_map, target_p, couple_keys, badge, norm_tmpl_moods, topics in eligible:
            # 4-tier historical novelty + mood + diversity + intensity curve
            seen_players = seen_by_map.get(str(tmpl.id), set())
            if not seen_players:
                novelty_score = 40.0
            elif active_player and str(active_player.id) not in seen_players:
                novelty_score = 25.0
            else:
                novelty_score = max(0.0, 15.0 - (len(seen_players) * 4.0))

            weight_map = tmpl.mood_weights or {}
            mood_score = 0.0
            if mood_plan.mood in norm_tmpl_moods:
                mood_score += 24.0 * float(weight_map.get(mood_plan.mood, 1.0))
            if tmpl.primary_mood == mood_plan.mood:
                mood_score += 8.0
            mood_score += 6.0 * len(preferred_moods & norm_tmpl_moods)
            if mood_plan.is_surprise_round and getattr(tmpl, "surprise_eligible", True):
                mood_score += 6.0

            topic_penalty = -15.0 if (topics & recent_topics) else 5.0
            intensity_score = max(0.0, 10.0 - abs(tmpl.intensity - target_intensity) * 2.5)
            q_val = getattr(tmpl, "quality_score", None)
            quality_bonus = max(0.0, (float(q_val) - 7.0) * 1.5) if q_val is not None else 0.0
            variety_bonus = 0.0
            if recent_mechanics:
                previous_targeting, previous_kind, previous_game = recent_mechanics[0]
                table_targets = {"ALL_PLAYERS", "SUBGROUP", "TEAM", "MULTI_PAIR", "COUPLE_VS_COUPLE"}
                if (previous_targeting in table_targets) != (tmpl.targeting_type in table_targets):
                    variety_bonus += 7.0
                if previous_game == game_id and previous_kind != tmpl.prompt_kind:
                    variety_bonus += 4.0
            relationship_bonus = 5.0 if any(
                relationship != "any" for relationship in (tmpl.allowed_relationships or [])
            ) else 0.0
            total_score = (
                novelty_score
                + mood_score
                + topic_penalty
                + intensity_score
                + quality_bonus
                + variety_bonus
                + relationship_bonus
                - (tmpl.exposure_count * 0.25)
            )

            scored.append((total_score, tmpl, loc, vars_map, target_p, couple_keys, badge))

        if not scored:
            _record_retrieval_metric((time.perf_counter() - t_start) * 1000.0, cache_hit, exhausted=True)
            return None

        scored.sort(key=lambda item: -item[0])
        top_slice = scored[:10]
        # Keep surprise among strong matches without flattening mood and cooldown preferences.
        weights = [max(1.0, 20.0 - (top_slice[0][0] - item[0])) for item in top_slice]
        _, chosen_tmpl, chosen_loc, vars_map, chosen_target, couple_keys, badge = rng.choices(
            top_slice, weights=weights, k=1,
        )[0]

        # Replenish 10-20 item upcoming buffer key
        buffer_ids = [str(item[1].id) for item in scored[: self.BUFFER_SIZE] if item[1].id != chosen_tmpl.id]
        cache.set(f"ah:buffer:{self.session.id}", buffer_ids, timeout=1800)

        rendered_text = _render_with_vars(chosen_loc.prompt_text, vars_map)
        secondary_text = (
            _render_with_vars(chosen_loc.secondary_text, vars_map)
            if chosen_loc.secondary_text
            else ""
        )
        options = [_render_with_vars(str(o), vars_map) for o in (chosen_loc.options_localized or [])]
        notice = (
            OPTIONAL_CONTACT_NOTICE
            if (chosen_tmpl.physical_contact_type != "none" or chosen_tmpl.requires_mutual_willingness)
            else None
        )

        _record_retrieval_metric((time.perf_counter() - t_start) * 1000.0, cache_hit, exhausted=False)
        return RetrievedPrompt(
            template=chosen_tmpl,
            localization=chosen_loc,
            rendered_text=rendered_text,
            secondary_text=secondary_text,
            options=options,
            target_player=chosen_target,
            targeted_couple_keys=couple_keys,
            relationship_badge=badge,
            optional_contact_notice=notice,
            targeting_type=chosen_tmpl.targeting_type,
            selected_mood=mood_plan.mood if mood_plan.mood in {
                LEGACY_MOOD_ALIASES.get(str(m).lower(), str(m).lower())
                for m in ([chosen_tmpl.primary_mood] + list(chosen_tmpl.mood_tags or []))
                if m
            } else MoodOrchestrationEngine.normalize_mood(chosen_tmpl.primary_mood),
            targeting_variables=vars_map,
            target_intensity=target_intensity,
            is_surprise_round=mood_plan.is_surprise_round,
            surprise_event=mood_plan.surprise_event,
        )

    def select_and_record_exposure(
        self,
        *,
        game_id: str,
        prompt_kind: str | None = None,
        active_player: PlayerProfile | None = None,
        rng: random.Random | None = None,
    ) -> RetrievedPrompt | None:
        picked = self.select_next_prompt(
            game_id=game_id,
            prompt_kind=prompt_kind,
            active_player=active_player,
            rng=rng,
        )
        if not picked:
            return None
        self.record_exposure(picked, active_player=active_player)
        return picked

    def record_exposure(
        self,
        picked: RetrievedPrompt,
        *,
        active_player: PlayerProfile | None = None,
    ) -> None:
        try:
            with transaction.atomic():
                QuestionExposure.objects.create(
                    session=self.session,
                    player=active_player if (active_player and active_player.id) else None,
                    template=picked.template,
                    cluster_id=picked.template.semantic_cluster_id or "",
                )
        except IntegrityError:
            pass
        QuestionTemplate.objects.filter(pk=picked.template.pk).update(
            exposure_count=F("exposure_count") + 1
        )
        self._mark_exposed_in_cache(
            str(picked.template.id), picked.template.semantic_cluster_id or ""
        )
        if picked.targeted_couple_keys:
            counts = dict(self.session.couple_exposure_counts or {})
            for ck in picked.targeted_couple_keys:
                counts[ck] = int(counts.get(ck, 0)) + 1
            self.session.couple_exposure_counts = counts
            self.session.save(update_fields=["couple_exposure_counts"])

        recent_moods = list(getattr(self.session, "recent_moods", []) or [])
        recent_moods.append(picked.selected_mood)
        self.session.recent_moods = recent_moods[-10:]

        recent_ints = list(self.session.recent_intensities or [])
        recent_ints.append(int(picked.template.intensity or 1))
        self.session.recent_intensities = recent_ints[-10:]

        mood_counts = dict(getattr(self.session, "mood_exposure_counts", {}) or {})
        mood_counts[picked.selected_mood] = int(mood_counts.get(picked.selected_mood, 0)) + 1
        self.session.mood_exposure_counts = mood_counts
        self.session.save(update_fields=["recent_moods", "recent_intensities", "mood_exposure_counts"])

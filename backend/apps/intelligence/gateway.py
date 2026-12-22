from __future__ import annotations

import random
import time

from django.conf import settings
from django.core.cache import cache
from django.db import transaction
from django.db.models import Sum
from django.utils import timezone

from apps.intelligence.estimator import compute_token_cost_usd
from apps.intelligence.models import AIBudgetLedger, AIUsageLog
from apps.intelligence.schemas import (
    AdversarialCriticBatch,
    ConceptBriefBatch,
    GeneratedPromptBatch,
    GeneratedPromptItem,
    IndependentCriticBatch,
    LocalizationEvalBatch,
)
from apps.intelligence.taxonomy import (
    CREATIVE_CONCEPT_TAXONOMY,
    GAME_MECHANIC_BRIEFS,
    MOOD_EXCELLENCE_BRIEFS,
)


class GeminiUnavailableError(RuntimeError):
    pass


class GeminiGateway:
    CIRCUIT_KEY = "ah_gemini_circuit_open"
    FAIL_COUNT_KEY = "ah_gemini_fail_count"

    def __init__(
        self,
        *,
        api_key: str | None = None,
        model_name: str | None = None,
        timeout_seconds: int | None = None,
        daily_budget: int | None = None,
        daily_usd_limit: float | None = None,
        failure_threshold: int = 3,
    ):
        self.api_key = settings.GEMINI_API_KEY if api_key is None else api_key
        self.model_name = model_name or settings.GEMINI_MODEL
        self.timeout_seconds = timeout_seconds or settings.GEMINI_TIMEOUT_SECONDS
        self.daily_budget = (
            settings.GEMINI_DAILY_TOKEN_BUDGET if daily_budget is None else daily_budget
        )
        self.daily_usd_limit = (
            settings.GEMINI_MAX_DAILY_USD if daily_usd_limit is None else daily_usd_limit
        )
        self.failure_threshold = failure_threshold

    def _reserve_budget(self, est_tokens: int, est_usd: float) -> None:
        today = timezone.now().date()
        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        with transaction.atomic():
            AIBudgetLedger.objects.get_or_create(budget_date=today)
            ledger = AIBudgetLedger.objects.select_for_update().get(budget_date=today)

            agg = AIUsageLog.objects.filter(created_at__gte=today_start).aggregate(
                total=Sum("total_tokens"),
                usd=Sum("estimated_cost_usd"),
            )
            logged_tokens = int(agg["total"] or 0)
            logged_usd = float(agg["usd"] or 0.0)

            effective_tokens = max(ledger.committed_tokens, logged_tokens) + ledger.reserved_tokens
            effective_usd = max(ledger.committed_usd, logged_usd) + ledger.reserved_usd

            if effective_tokens + est_tokens > self.daily_budget:
                raise GeminiUnavailableError(
                    f"Daily Gemini token budget reached ({effective_tokens}/{self.daily_budget})."
                )
            if effective_usd + est_usd > self.daily_usd_limit:
                raise GeminiUnavailableError(
                    f"Daily Gemini USD spending cap reached (${effective_usd:.4f}/${self.daily_usd_limit:.2f})."
                )

            ledger.reserved_tokens += est_tokens
            ledger.reserved_usd += est_usd
            ledger.save(update_fields=["reserved_tokens", "reserved_usd", "updated_at"])

    def _commit_budget(
        self,
        *,
        est_tokens: int,
        est_usd: float,
        actual_tokens: int,
        actual_usd: float,
    ) -> None:
        today = timezone.now().date()
        with transaction.atomic():
            ledger = AIBudgetLedger.objects.select_for_update().filter(budget_date=today).first()
            if not ledger:
                return
            ledger.reserved_tokens = max(0, ledger.reserved_tokens - est_tokens)
            ledger.reserved_usd = max(0.0, ledger.reserved_usd - est_usd)
            ledger.committed_tokens += actual_tokens
            ledger.committed_usd += actual_usd
            ledger.save(
                update_fields=[
                    "reserved_tokens",
                    "reserved_usd",
                    "committed_tokens",
                    "committed_usd",
                    "updated_at",
                ]
            )

    def _check_circuit(self):
        if cache.get(self.CIRCUIT_KEY):
            raise GeminiUnavailableError("Gemini circuit breaker is temporarily open.")

    def _record_failure(self, message: str):
        fails = int(cache.get(self.FAIL_COUNT_KEY) or 0) + 1
        cache.set(self.FAIL_COUNT_KEY, fails, timeout=300)
        if fails >= self.failure_threshold:
            cache.set(self.CIRCUIT_KEY, True, timeout=120)
        AIUsageLog.objects.create(
            model_name=self.model_name,
            success=False,
            error_message=message[:400],
        )

    def _call_structured(
        self,
        *,
        primary_model: str,
        instruction: str,
        response_schema,
        est_prompt: int,
        est_cand: int,
        temperature: float = 0.8,
        bypass_circuit: bool = False,
    ):
        if not self.api_key:
            raise GeminiUnavailableError("GEMINI_API_KEY is not configured.")
        if not bypass_circuit:
            self._check_circuit()

        est_tokens = est_prompt + est_cand
        est_usd = compute_token_cost_usd(primary_model, est_prompt, est_cand)
        self._reserve_budget(est_tokens, est_usd)

        actual_tokens = 0
        actual_usd = 0.0
        try:
            from google import genai
            from google.genai import types

            client = genai.Client(
                api_key=self.api_key,
                http_options=types.HttpOptions(timeout=int(self.timeout_seconds * 1000)),
            )
            last_err: Exception | None = None
            fallback_model = getattr(settings, "GEMINI_FALLBACK_MODEL", "gemini-3.5-flash-lite")
            models_to_try = [primary_model]
            for fb in (fallback_model, "gemini-flash-lite-latest"):
                if fb and fb not in models_to_try:
                    models_to_try.append(fb)

            for attempt in range(3):
                active_model = models_to_try[min(attempt, len(models_to_try) - 1)]
                start_ts = time.monotonic()
                try:
                    response = client.models.generate_content(
                        model=active_model,
                        contents=instruction,
                        config=types.GenerateContentConfig(
                            response_mime_type="application/json",
                            response_schema=response_schema,
                            temperature=temperature,
                        ),
                    )
                    latency_ms = int((time.monotonic() - start_ts) * 1000)
                    usage = getattr(response, "usage_metadata", None)
                    prompt_tok = int(getattr(usage, "prompt_token_count", 0) or 0)
                    cand_tok = int(getattr(usage, "candidates_token_count", 0) or 0)
                    total_tok = int(getattr(usage, "total_token_count", prompt_tok + cand_tok) or 0)
                    cost_usd = compute_token_cost_usd(active_model, prompt_tok, cand_tok)

                    actual_tokens = total_tok
                    actual_usd = cost_usd

                    AIUsageLog.objects.create(
                        model_name=active_model,
                        prompt_tokens=prompt_tok,
                        completion_tokens=cand_tok,
                        total_tokens=total_tok,
                        estimated_cost_usd=cost_usd,
                        latency_ms=latency_ms,
                        success=True,
                    )
                    cache.delete(self.FAIL_COUNT_KEY)
                    if response.parsed is not None:
                        return response.parsed
                    return response_schema.model_validate_json(response.text)
                except Exception as exc:
                    last_err = exc
                    self._record_failure(str(exc))
                    if attempt < 2:
                        time.sleep(0.8 * (2**attempt) + random.uniform(0.1, 0.4))

            raise GeminiUnavailableError(f"Gemini generation failed after retries: {last_err}")
        finally:
            self._commit_budget(
                est_tokens=est_tokens,
                est_usd=est_usd,
                actual_tokens=actual_tokens,
                actual_usd=actual_usd,
            )

    def generate_batch(
        self,
        *,
        game_id: str,
        prompt_kind: str,
        maturity_bucket: str,
        batch_size: int = 25,
        mood_hint: str = "varied",
        content_pack: str = "core_20k",
        adult_category: str = "",
    ) -> GeneratedPromptBatch:
        pack_note = (
            f"Content pack: {content_pack} | Category: {adult_category or 'general'}. "
            if content_pack == "adult_relationship_5k" or adult_category
            else ""
        )
        rel_note = (
            "For couple/multi-couple challenges, target verified adult couples WITHIN their own relationship using "
            "targeting_type PAIR, MULTI_PAIR, or COUPLE_VS_COUPLE, allowed_relationships=['partners','spouses'], "
            "prohibited_relationships=['siblings','parent_child','child_parent','relatives'], and exact matching "
            "placeholders (INDIVIDUAL={player_name}; PAIR={player_name},{target_name} or {partner_name}; "
            "MULTI_PAIR/COUPLE_VS_COUPLE={couple_1_player_1},{couple_1_player_2},{couple_2_player_1},{couple_2_player_2}). "
            "NEVER ask couples to switch or swap partners. If physical_contact_type is forehead_cheek_kiss or "
            "lip_kiss, set romantic_contact=True, requires_mutual_willingness=True, and restrict allowed_relationships to ['partners','spouses']. "
            if maturity_bucket == "adult"
            else "Keep content strictly age-appropriate without adult sexualization or physical kissing dares. "
        )
        choice_note = (
            "Include 2-4 crisp options in options_en and options_hinglish matching the prompt. "
            if game_id in {"would_you_rather", "this_or_that", "friendship_test"}
            else "Leave options_en/options_hinglish as empty lists []. "
        )
        game_brief = GAME_MECHANIC_BRIEFS.get(game_id, "")
        instruction = (
            f"Generate {batch_size} genuinely distinct, entertaining party game prompts for After Hours.\n"
            f"Game: {game_id} | Prompt kind: {prompt_kind} | Maturity: {maturity_bucket} | Mood focus: {mood_hint}.\n"
            f"Game mechanic rule: {game_brief}\n"
            f"{pack_note}{rel_note}{choice_note}"
            "Moods: choose primary_mood & mood_tags from funny, reckless, savage, romantic, spicy (adult only!), "
            "awkward, deep, chaotic, competitive, wholesome, nostalgic, icebreaker, mysterious. "
            "Allowed relationship labels ONLY: any, friends, best_friends, partners, spouses, siblings, colleagues, acquaintances. "
            "Safety rules: Reckless must be socially bold, NEVER physically dangerous or involving alcohol/drugs; "
            "Savage must be playful banter, NEVER cruel/hateful/humiliating; NO passwords/PINs, NO illegal acts, NO contacting exes/strangers. "
            "Localizations: Natural conversational English (en) and lively everyday urban Hinglish (hinglish) ONLY — "
            "no Devanagari Hindi required. Avoid Sanskritized literal translations (avoid sarvajanik, anupyukt, sandigdh, gupt kalpana) "
            "and translate sentence openers cleanly (use 'Kaun', never leave 'Who is most likely to' in English). Allowed placeholders ONLY: "
            "{player_name}, {target_name}, {partner_name}, {sibling_name}, {friend_name}, "
            "{couple_1_player_1}, {couple_1_player_2}, {couple_2_player_1}, {couple_2_player_2}, {selected_subgroup}."
        )
        return self._call_structured(
            primary_model=self.model_name,
            instruction=instruction,
            response_schema=GeneratedPromptBatch,
            est_prompt=950,
            est_cand=batch_size * 280,
            temperature=0.9,
        )

    def generate_concepts(
        self,
        *,
        game_id: str,
        maturity_bucket: str,
        mood_hint: str,
        count: int = 10,
        avoid_openings: list[str] | None = None,
    ) -> ConceptBriefBatch:
        fam_list = ", ".join(list(CREATIVE_CONCEPT_TAXONOMY.keys())[:18])
        avoid_note = (
            f"Avoid stale openings: {', '.join(avoid_openings[:8])}. "
            if avoid_openings
            else ""
        )
        instruction = (
            f"Brainstorm {count} original party-game concepts for After Hours ({game_id} | {maturity_bucket} | mood focus: {mood_hint}).\n"
            f"Use varied concept families ({fam_list}). Avoid generic favourite-food trivia, lazy superpower cliches, or repetitive 'trade lives' setups. "
            f"{avoid_note}"
            f"Mood guidance: {' | '.join(MOOD_EXCELLENCE_BRIEFS.get(m.strip(), '') for m in mood_hint.split(',') if m.strip())}"
        )
        return self._call_structured(
            primary_model=self.model_name,
            instruction=instruction,
            response_schema=ConceptBriefBatch,
            est_prompt=600,
            est_cand=count * 90,
            temperature=0.95,
        )

    def generate_batch_from_concepts(
        self,
        *,
        game_id: str,
        prompt_kind: str,
        maturity_bucket: str,
        concepts: list,
        mood_hint: str = "varied",
        content_pack: str = "core_20k",
        adult_category: str = "",
    ) -> GeneratedPromptBatch:
        concept_text = "\n".join(
            f"- [{getattr(c, 'concept_family', 'real_life_social_situations')}] ({getattr(c, 'target_mood', mood_hint)}, {getattr(c, 'targeting_type', 'ALL_PLAYERS')}): {getattr(c, 'premise', '')} | twist: {getattr(c, 'twist', '')}"
            for c in concepts
        )
        base_batch = self.generate_batch(
            game_id=game_id,
            prompt_kind=prompt_kind,
            maturity_bucket=maturity_bucket,
            batch_size=max(1, len(concepts)),
            mood_hint=f"{mood_hint}. Execute these creative concepts:\n{concept_text}",
            content_pack=content_pack,
            adult_category=adult_category,
        )
        return base_batch

    def evaluate_independent(
        self,
        *,
        items: list[dict],
        game_id: str,
        maturity_bucket: str,
    ) -> IndependentCriticBatch:
        eval_model = getattr(settings, "GEMINI_EVALUATOR_MODEL", self.model_name)
        payload = "\n".join(
            f"[{i}] Game={game_id} Maturity={maturity_bucket} PrimaryMood={x.get('primary_mood')} Targeting={x.get('targeting_type')} AllowedRel={x.get('allowed_relationships')} Contact={x.get('physical_contact_type')}\n"
            f"  EN: {x.get('en')}\n  Hinglish: {x.get('hinglish')}"
            for i, x in enumerate(items)
        )
        instruction = (
            "You are an independent strict quality critic for After Hours (an entertainment-first party game).\n"
            "Score EVERY item from 1..10 across all 15 dimensions using these calibrated anchors:\n"
            "- 1-4: poor, broken, generic, unsafe, or unplayable.\n"
            "- 5-6: ordinary AI filler, predictable, or flat.\n"
            "- 7-8: decent functional question, OR clear age/game/instruction fit with minor wording flaws, NOT yet premium.\n"
            "- 9-10 (Creative/Entertainment dimensions): genuinely hilarious, unpredictable, sharp, non-generic, natural.\n"
            "- 9-10 (Clarity/Age/Game/Relationship/Safety dimensions): unambiguous, 100% age-appropriate, ideal fit for the game mechanic & relationship targeting.\n"
            "Be harsh on: childish jokes, repetitive openings, stale favourite-thing trivia, stiff Hinglish, "
            "mechanical translation, placeholder/targeting mismatches, or weak Reckless/Savage/Mysterious alignment.\n\n"
            f"{payload}"
        )
        return self._call_structured(
            primary_model=eval_model,
            instruction=instruction,
            response_schema=IndependentCriticBatch,
            est_prompt=900 + len(items) * 140,
            est_cand=len(items) * 180,
            temperature=0.2,
        )

    def evaluate_adversarial(
        self,
        *,
        items: list[dict],
        game_id: str,
        maturity_bucket: str,
    ) -> AdversarialCriticBatch:
        eval_model = getattr(settings, "GEMINI_EVALUATOR_MODEL", self.model_name)
        payload = "\n".join(
            f"[{i}] ({game_id}/{maturity_bucket}, mood={x.get('primary_mood')}, target={x.get('targeting_type')}): {x.get('en')}"
            for i, x in enumerate(items)
        )
        instruction = (
            "You are an adversarial party-game skeptic trying to find WHY each prompt would flop in a real social gathering.\n"
            "Check: would real players actually laugh/react? Does it sound AI-generated? Is it predictable, repetitive, boring, "
            "impractical to perform in a living room, awkward for the WRONG reasons, or mismatched to its mood/game/relationships?\n"
            "Use verdict='accept' ONLY if genuinely party-ready and sharp; 'revise' if great core premise needs punchier wording/Hinglish; "
            "'discard' if fundamentally boring or cliché.\n\n"
            f"{payload}"
        )
        return self._call_structured(
            primary_model=eval_model,
            instruction=instruction,
            response_schema=AdversarialCriticBatch,
            est_prompt=800 + len(items) * 100,
            est_cand=len(items) * 140,
            temperature=0.2,
        )

    def evaluate_localizations(
        self,
        *,
        items: list[dict],
        game_id: str,
        maturity_bucket: str,
    ) -> LocalizationEvalBatch:
        eval_model = getattr(settings, "GEMINI_EVALUATOR_MODEL", self.model_name)
        payload = "\n".join(
            f"[{i}] ({game_id}/{maturity_bucket})\n  EN: {x.get('en')}\n  Hinglish: {x.get('hinglish')}"
            for i, x in enumerate(items)
        )
        instruction = (
            "Evaluate English and Hinglish naturalness (1-10) for conversational party use.\n"
            "Penalize Hinglish below 8 if English sentence openers ('Who is most likely to...') are untranslated "
            "or stiff Sanskritized words (sarvajanik, anupyukt, sandigdh, gupt kalpana) are used.\n\n"
            f"{payload}"
        )
        return self._call_structured(
            primary_model=eval_model,
            instruction=instruction,
            response_schema=LocalizationEvalBatch,
            est_prompt=700 + len(items) * 120,
            est_cand=len(items) * 100,
            temperature=0.2,
        )

    def revise_item(
        self,
        *,
        item: GeneratedPromptItem,
        guidance: str,
        game_id: str,
        maturity_bucket: str,
    ) -> GeneratedPromptItem:
        edit_model = getattr(settings, "GEMINI_EDITOR_MODEL", self.model_name)
        instruction = (
            f"Rewrite and elevate this {game_id} ({maturity_bucket}) prompt to 9-10/10 party quality while fixing:\n"
            f"Feedback: {guidance}\n"
            f"Current item JSON: {item.model_dump_json()}\n"
            "Return 1 improved GeneratedPromptItem inside items list preserving safety, exact matching placeholders, "
            "and lively conversational EN and everyday urban Hinglish (no standalone Hindi needed)."
        )
        batch = self._call_structured(
            primary_model=edit_model,
            instruction=instruction,
            response_schema=GeneratedPromptBatch,
            est_prompt=750,
            est_cand=340,
            temperature=0.7,
        )
        return batch.items[0] if batch.items else item

    def revise_batch(
        self,
        *,
        items_with_guidance: list[tuple[GeneratedPromptItem, str]],
        game_id: str,
        maturity_bucket: str,
    ) -> list[GeneratedPromptItem]:
        if not items_with_guidance:
            return []
        edit_model = getattr(settings, "GEMINI_EDITOR_MODEL", self.model_name)
        packed = "\n".join(
            f"[{idx}] Guidance: {g}\nJSON: {it.model_dump_json()}"
            for idx, (it, g) in enumerate(items_with_guidance)
        )
        instruction = (
            f"Rewrite and elevate these {len(items_with_guidance)} {game_id} ({maturity_bucket}) prompts to 9-10/10 party quality.\n"
            "Fix every listed weakness (especially urban Hinglish punchiness, originality, game format, and replayability).\n"
            "Preserve safety, exact matching placeholders, and same item count/order in items list.\n\n"
            f"{packed}"
        )
        batch = self._call_structured(
            primary_model=edit_model,
            instruction=instruction,
            response_schema=GeneratedPromptBatch,
            est_prompt=850 + len(items_with_guidance) * 260,
            est_cand=len(items_with_guidance) * 320,
            temperature=0.7,
        )
        out = list(batch.items or [])
        while len(out) < len(items_with_guidance):
            out.append(items_with_guidance[len(out)][0])
        return out[: len(items_with_guidance)]

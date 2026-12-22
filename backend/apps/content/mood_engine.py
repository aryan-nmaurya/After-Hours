from __future__ import annotations

import random
from dataclasses import dataclass

from apps.content.quotas import LEGACY_MOOD_ALIASES, MOOD_DEFINITIONS, MOOD_TAGS


@dataclass(frozen=True)
class MoodSelectionPlan:
    mood: str
    target_intensity: int
    is_surprise_round: bool
    surprise_event: str | None
    mood_transition_reason: str


class MoodOrchestrationEngine:
    """Deterministic dynamic mood rotation, intensity wave, and surprise orchestrator."""

    ADULT_ONLY_MOODS = {"spicy"}
    COOLDOWNS = {
        "spicy": 2,
        "deep": 2,
        "reckless": 1,
        "savage": 1,
    }
    MATURITY_INTENSITY_CAPS = {
        "normal": 2,
        "teen": 3,
        "adult": 5,
    }
    # Non-linear wave profile (modulo 10 rounds) alternating calm, spark, peak, cool-down
    _WAVE_OFFSETS = [0, 1, 2, -1, 1, 2, 0, 2, -1, 1]
    _MOOD_BASE_INTENSITY = {
        "icebreaker": 1,
        "wholesome": 1,
        "nostalgic": 2,
        "funny": 2,
        "competitive": 2,
        "chaotic": 3,
        "awkward": 3,
        "mysterious": 3,
        "deep": 3,
        "romantic": 3,
        "savage": 4,
        "reckless": 4,
        "spicy": 5,
    }
    _CONTRAST_MAP = {
        "deep": {"funny", "chaotic", "competitive"},
        "awkward": {"funny", "wholesome", "reckless"},
        "savage": {"wholesome", "funny", "romantic"},
        "funny": {"reckless", "savage", "romantic", "mysterious"},
        "wholesome": {"reckless", "chaotic", "savage"},
        "spicy": {"funny", "wholesome", "chaotic"},
    }
    _SURPRISE_EVENTS = (
        "rapid_spotlight",
        "unexpected_twist",
        "group_wild_card",
        "couple_spark",
    )

    @classmethod
    def normalize_mood(cls, mood: str) -> str:
        clean = str(mood or "").strip().lower()
        clean = LEGACY_MOOD_ALIASES.get(clean, clean)
        return clean if clean in MOOD_DEFINITIONS else "funny"

    @classmethod
    def normalize_mood_list(cls, moods: list[str] | None, *, maturity_mode: str) -> list[str]:
        seen: list[str] = []
        for m in moods or []:
            nm = cls.normalize_mood(m)
            if nm in cls.ADULT_ONLY_MOODS and maturity_mode != "adult":
                continue
            if nm not in seen:
                seen.append(nm)
        return seen

    @classmethod
    def eligible_moods_for_session(
        cls,
        *,
        mood_mode: str,
        selected_moods: list[str] | None,
        maturity_mode: str,
        has_couples: bool,
    ) -> list[str]:
        if mood_mode == "surprise":
            pool = list(MOOD_TAGS)
        else:
            pool = cls.normalize_mood_list(selected_moods, maturity_mode=maturity_mode)
            if not pool:
                pool = ["funny"]
            if mood_mode == "single":
                pool = [pool[0]]

        eligible = [
            m for m in pool if not (m in cls.ADULT_ONLY_MOODS and maturity_mode != "adult")
        ]
        if not eligible:
            eligible = ["funny"]
        # In teen/normal without couples, keep romantic lightweight unless explicitly chosen
        if mood_mode == "surprise" and not has_couples and maturity_mode == "normal":
            eligible = [m for m in eligible if m != "romantic"] or eligible
        return eligible

    @classmethod
    def target_intensity_for_round(
        cls,
        *,
        round_number: int,
        mood: str,
        maturity_mode: str,
        recent_intensities: list[int] | None = None,
        max_intensity: int = 5,
        rng: random.Random | None = None,
    ) -> int:
        cap = min(max_intensity, cls.MATURITY_INTENSITY_CAPS.get(maturity_mode, 2))
        base = min(cap, cls._MOOD_BASE_INTENSITY.get(cls.normalize_mood(mood), 2))
        wave = cls._WAVE_OFFSETS[(max(1, round_number) - 1) % len(cls._WAVE_OFFSETS)]
        target = base + wave
        if recent_intensities and len(recent_intensities) >= 2:
            if recent_intensities[-1] >= 4 and recent_intensities[-2] >= 4:
                # Cool down deliberately after consecutive high-intensity rounds
                target = max(1, target - 2)
        if rng is not None:
            target += rng.choice([-1, 0, 0, 1])
        return max(1, min(cap, target))

    def plan_next_round(
        self,
        *,
        mood_mode: str = "single",
        selected_moods: list[str] | None = None,
        maturity_mode: str = "normal",
        round_number: int = 1,
        recent_moods: list[str] | None = None,
        recent_intensities: list[int] | None = None,
        has_couples: bool = False,
        max_intensity: int = 5,
        eligible_mood_counts: dict[str, int] | None = None,
        rng: random.Random | None = None,
    ) -> MoodSelectionPlan:
        rng = rng or random.Random()
        recent = [self.normalize_mood(m) for m in (recent_moods or [])]
        candidates = self.eligible_moods_for_session(
            mood_mode=mood_mode,
            selected_moods=selected_moods,
            maturity_mode=maturity_mode,
            has_couples=has_couples,
        )

        if eligible_mood_counts:
            non_empty = [m for m in candidates if eligible_mood_counts.get(m, 0) > 0]
            if non_empty:
                candidates = non_empty

        if len(candidates) == 1:
            chosen = candidates[0]
            reason = "single_mode"
        else:
            last_mood = recent[-1] if recent else None
            # Prefer avoiding immediate repeat or cooldown-restricted mood when alternatives exist
            cool_candidates = []
            for m in candidates:
                cd = self.COOLDOWNS.get(m, 1)
                if m in recent[-cd:]:
                    continue
                cool_candidates.append(m)

            scored_pool = cool_candidates or [m for m in candidates if m != last_mood] or candidates
            recovering = last_mood in {"awkward", "deep"} or bool(
                recent_intensities and recent_intensities[-1] >= 4
            )
            if recovering:
                recovery_moods = {"funny", "wholesome", "icebreaker", "nostalgic"}
                scored_pool = [m for m in scored_pool if m in recovery_moods] or scored_pool
            weights: list[float] = []
            contrast_set = self._CONTRAST_MAP.get(last_mood or "", set())

            for m in scored_pool:
                w = float(MOOD_DEFINITIONS.get(m, {}).get("base_weight", 1.0))
                if m in contrast_set:
                    w *= 1.45
                if has_couples and m in {"romantic", "spicy"}:
                    w *= 1.35
                elif not has_couples and m in {"funny", "chaotic", "reckless"}:
                    w *= 1.25
                if recent.count(m) >= 2:
                    w *= 0.2
                if m == last_mood:
                    w *= 0.05
                weights.append(max(0.05, w))

            chosen = rng.choices(scored_pool, weights=weights, k=1)[0]
            reason = "surprise_mix" if mood_mode == "surprise" else "dynamic_mix"

        target_intensity = self.target_intensity_for_round(
            round_number=round_number,
            mood=chosen,
            maturity_mode=maturity_mode,
            recent_intensities=recent_intensities,
            max_intensity=max_intensity,
            rng=rng,
        )

        # Controlled surprise round trigger (~1 in 4 rounds after round 2 when mix or surprise active)
        is_surprise_round = False
        surprise_event: str | None = None
        if mood_mode in {"mix", "surprise"} and round_number >= 2:
            if rng.random() < (0.30 if mood_mode == "surprise" else 0.18):
                is_surprise_round = True
                options = [e for e in self._SURPRISE_EVENTS if e != "couple_spark" or has_couples]
                surprise_event = rng.choice(options)

        return MoodSelectionPlan(
            mood=chosen,
            target_intensity=target_intensity,
            is_surprise_round=is_surprise_round,
            surprise_event=surprise_event,
            mood_transition_reason=reason,
        )

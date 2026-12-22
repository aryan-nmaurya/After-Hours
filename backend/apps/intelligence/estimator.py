from __future__ import annotations

from apps.content.quotas import total_quota_summary

# Configurable indicative per-1M token USD pricing (verify against Google AI Studio before running)
MODEL_PRICING_USD_PER_1M: dict[str, tuple[float, float]] = {
    "gemini-3.5-flash-lite": (0.10, 0.40),
    "gemini-3.1-flash-lite": (0.10, 0.40),
    "gemini-3.5-flash": (0.15, 0.60),
    "gemini-3-flash-preview": (0.15, 0.60),
    "gemini-2.5-flash": (0.15, 0.60),
    "gemini-2.5-pro": (1.25, 10.00),
}


def compute_token_cost_usd(model_name: str, prompt_tokens: int, completion_tokens: int) -> float:
    in_rate, out_rate = MODEL_PRICING_USD_PER_1M.get(model_name, (0.30, 1.20))
    return round(
        (prompt_tokens / 1_000_000.0) * in_rate + (completion_tokens / 1_000_000.0) * out_rate,
        6,
    )


def estimate_library_generation_cost(
    *,
    model_name: str = "gemini-3.1-flash-lite",
    evaluator_model: str = "gemini-3.1-flash-lite",
    batch_size: int = 25,
    avg_prompt_tokens_per_batch: int = 850,
    avg_output_tokens_per_item: int = 235,
    retry_overhead_factor: float = 1.15,
    rejection_overhead_factor: float = 1.35,
    include_full_qa_stages: bool = True,
) -> dict:
    summary = total_quota_summary()
    combined_templates = summary["combined"]["total"]
    combined_localizations = summary["combined"]["localized_total"]

    # Account for ~35% rejection/regeneration volume to meet strict 9/10 threshold
    effective_candidates = int(combined_templates * (rejection_overhead_factor if include_full_qa_stages else 1.0))
    batches = (effective_candidates + batch_size - 1) // batch_size

    gen_in = int(batches * avg_prompt_tokens_per_batch * retry_overhead_factor)
    gen_out = int(effective_candidates * avg_output_tokens_per_item * retry_overhead_factor)

    if not include_full_qa_stages:
        est_usd = compute_token_cost_usd(model_name, gen_in, gen_out)
        return {
            "model_name": model_name,
            "core_templates": summary["core_20k"]["total"],
            "expansion_templates": summary["expansion_5k"]["total"],
            "combined_templates": combined_templates,
            "combined_localizations": combined_localizations,
            "batch_size": batch_size,
            "estimated_batches": batches,
            "estimated_prompt_tokens": gen_in,
            "estimated_output_tokens": gen_out,
            "estimated_total_tokens": gen_in + gen_out,
            "estimated_usd": round(est_usd, 2),
            "pricing_note": "Single-pass baseline estimate without multi-stage critic/editor overhead.",
        }

    # Multi-stage QA breakdown (batches at 25 items)
    concept_in = int(batches * 600 * retry_overhead_factor)
    concept_out = int(effective_candidates * 90 * retry_overhead_factor)

    ind_eval_in = int(batches * (900 + batch_size * 140) * retry_overhead_factor)
    ind_eval_out = int(effective_candidates * 180 * retry_overhead_factor)

    adv_eval_in = int(batches * (800 + batch_size * 100) * retry_overhead_factor)
    adv_eval_out = int(effective_candidates * 140 * retry_overhead_factor)

    # ~25% of candidates enter targeted editor + localization re-eval + final eval (2 locales: en + hinglish)
    revised_count = int(effective_candidates * 0.25)
    rev_in = int(revised_count * 620 * retry_overhead_factor)
    rev_out = int(revised_count * 260 * retry_overhead_factor)

    loc_eval_in = int(batches * (550 + batch_size * 90) * retry_overhead_factor)
    loc_eval_out = int(effective_candidates * 75 * retry_overhead_factor)

    final_eval_in = int((revised_count / batch_size) * (900 + batch_size * 140) * retry_overhead_factor)
    final_eval_out = int(revised_count * 180 * retry_overhead_factor)

    stage_breakdown = {
        "concept_generation": {
            "prompt_tokens": concept_in,
            "output_tokens": concept_out,
            "usd": round(compute_token_cost_usd(model_name, concept_in, concept_out), 2),
        },
        "candidate_generation": {
            "prompt_tokens": gen_in,
            "output_tokens": gen_out,
            "usd": round(compute_token_cost_usd(model_name, gen_in, gen_out), 2),
        },
        "independent_critic": {
            "prompt_tokens": ind_eval_in,
            "output_tokens": ind_eval_out,
            "usd": round(compute_token_cost_usd(evaluator_model, ind_eval_in, ind_eval_out), 2),
        },
        "adversarial_critic": {
            "prompt_tokens": adv_eval_in,
            "output_tokens": adv_eval_out,
            "usd": round(compute_token_cost_usd(evaluator_model, adv_eval_in, adv_eval_out), 2),
        },
        "revisions_and_localization_eval": {
            "prompt_tokens": rev_in + loc_eval_in,
            "output_tokens": rev_out + loc_eval_out,
            "usd": round(
                compute_token_cost_usd(model_name, rev_in, rev_out)
                + compute_token_cost_usd(evaluator_model, loc_eval_in, loc_eval_out),
                2,
            ),
        },
        "final_evaluator": {
            "prompt_tokens": final_eval_in,
            "output_tokens": final_eval_out,
            "usd": round(compute_token_cost_usd(evaluator_model, final_eval_in, final_eval_out), 2),
        },
    }

    total_in = sum(v["prompt_tokens"] for v in stage_breakdown.values())
    total_out = sum(v["output_tokens"] for v in stage_breakdown.values())
    total_usd = round(sum(v["usd"] for v in stage_breakdown.values()), 2)

    return {
        "model_name": model_name,
        "evaluator_model": evaluator_model,
        "core_templates": summary["core_20k"]["total"],
        "expansion_templates": summary["expansion_5k"]["total"],
        "combined_templates": combined_templates,
        "combined_localizations": combined_localizations,
        "effective_candidates_with_rejections": effective_candidates,
        "batch_size": batch_size,
        "estimated_batches": batches,
        "estimated_prompt_tokens": total_in,
        "estimated_output_tokens": total_out,
        "estimated_total_tokens": total_in + total_out,
        "estimated_usd": total_usd,
        "stage_breakdown": stage_breakdown,
        "pricing_note": "Full 14-stage Generator+Critic+Adversarial+Editor+Localization QA estimate; verify Google AI Studio rates before scale runs.",
    }

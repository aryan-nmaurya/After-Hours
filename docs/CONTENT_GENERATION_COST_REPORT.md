# After Hours — Content Generation Cost Report (2-Language 14-Stage QA Architecture)

> Historical evidence from the prior multilingual workflow. The current English-only scope and release status are in [Implementation Status](../IMPLEMENTATION_STATUS.md). Use the [specialist briefs](BULK_AUTHORING_ORCHESTRATION.md) and [editorial rubric](QUESTION_QUALITY_SCORING_RUBRIC.md) for new work.

**Active Product Languages:** English (`en`) and Hinglish (`hinglish`) only — **25,000 master templates / 50,000 localized entries**. Standalone Hindi (`hi`) is removed and archived.

**Actual Observed Pilot Spend:**
- **Pilot V2 Generation + 3-Locale QA (historical):** **\$0.158175 USD** (`564,862` tokens across `301` evaluated templates / `124` targeted revisions).
- **Pilot V2 Live 2-Language Re-Evaluation (`en` + `hinglish` + format guard):** **\$0.055738 USD** (`79,615` input + `119,448` output = `199,063` tokens, `78` calls on `gemini-3.1-flash-lite`, **`0` failures**).

## Full 25,000-Template / 50,000-Localization Multi-Stage Estimate (`1.35×` Baseline Overhead)
Generated from `estimate_library_generation_cost(model_name="gemini-3.1-flash-lite", evaluator_model="gemini-3.1-flash-lite", include_full_qa_stages=True)` for `33,750` candidates (`1,350` batches of 25):

| Pipeline Stage | Prompt Tokens | Output Tokens | Indicative USD (`flash-lite`) |
|---|---:|---:|---:|
| Concept Generation | 931,499 | 3,493,124 | \$1.49 |
| Candidate Generation | 1,319,625 | 9,120,937 | \$3.78 |
| Independent 15-Dim Critic | 6,830,999 | 6,986,249 | \$3.48 |
| Adversarial Critic | 5,123,250 | 5,433,750 | \$2.69 |
| Targeted Revisions & Localization Eval (`en` + `hinglish`) | 10,362,581 | 5,433,600 | \$3.21 |
| Final Evaluator | 1,707,648 | 1,746,458 | \$0.87 |
| **Total (`1.35×` overhead baseline)** | **26,275,602** | **32,214,118** | **\$15.52 USD** |

*(Down from `$17.71 USD` for 3 languages — **~$2.19 saved at baseline**, and **~$6–$10 saved** at higher rejection rates.)*

## Realistic Yield Sensitivity Analysis (`1 / (1 - rejection_rate)`)
Because Pilot V2 live EN+Hinglish re-evaluation proved that **only `3/301` (`1.0%`) passed ALL 15 dimensions `>= 9.0` simultaneously on first pass without new concept engineering** (weakest dimensions: `replayability=7.18`, `originality=7.33`, `creativity=7.47`), plan budget strictly around actual yield:

| Rejection Rate | Multiplier | Candidates Needed | Indicative USD (2-Language QA) |
|---:|---:|---:|---:|
| **35%** (optimistic target) | `1.54×` | `38,500` | **\$17.69 USD** |
| **50%** (realistic w/ concept upgrade) | `2.00×` | `50,000` | **\$22.99 USD** |
| **70%** (conservative w/ strict 9/10 gate) | `3.33×` | `83,250` | **\$38.27 USD** |
| **85%** (very strict) | `6.67×` | `166,750` | **\$76.65 USD** |
| **95%** (unoptimized Pilot V2 first-pass) | `20.00×` | `500,000` | **\$229.83 USD** |

> **Recommendation:** Do **not** launch full 25,000-template generation at a 95–99% rejection rate. First upgrade concept diversity + targeted revision prompts + playtest calibration to verify a `>= 30–50%` acceptance yield on a fresh 2-language mini-pilot before approving a **\$23–\$39 USD** full generation budget.

## Model Selection Findings
- **`gemini-3.1-flash-lite` (recommended primary generator/evaluator):** **`78/78` (`100%`)** reliability during the live 2-language re-evaluation, zero `503` stalls, `avg=8.2` matching `3.5-flash-lite`.
- **`gemini-3.5-flash-lite` (fallback):** Fast probe (`2.44s`), identical scores (`8.2`), higher transient `503` rate observed during Pilot V1.
- **`gemini-3-flash-preview` (optional blind auditor):** Slightly stricter (`avg=7.8`, `6.65s`); useful for random 5% calibration audits rather than every batch.

*All pricing figures use configurable indicative rate cards in [estimator.py](file:///c:/Users/aryan/Documents/AfterHours/backend/apps/intelligence/estimator.py) — verify current Google AI Studio pricing before authorizing full generation.*

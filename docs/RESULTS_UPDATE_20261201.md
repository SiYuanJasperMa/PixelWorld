# Results and writing-package update: 2026-12-01

This is the handoff for the latest writing-data update. Start with the
[new Hugging Face release](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-paper-20261201)
or [download the writing ZIP](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/pixelworld-paper-20261201/paper_writer_bundle.zip).
The previous November 30 release remains available and is not overwritten.
Source and protocols stay in GitHub; numerical results, token records and
generated artifacts stay in Hugging Face.

## What changed

| Update | Where to read it in the new ZIP |
|---|---|
| DeepSeek cost coverage for all fourteen retained conditions | `results/deepseek_claude_costs.csv` |
| Claude Opus costs for four main benchmarks and its separate Medium Physics-IQ profile | The same cost CSV; both Physics-IQ profiles remain separate |
| Token/cost records for the additional GPT runs and incoming Kimi/Qwen results | `records/additional_run_tokens.csv`, `records/additional_run_records.jsonl`, `results/additional_experiment_costs.csv` |
| Current complete-cohort physical scores and explicit pending cells | `results/main_physical_scores.csv`, `results/additional_experiments/` |
| Matched GPT-6.2-Sol Medium/Xhigh Verified results | `results/gpt62sol_medium_xhigh_physical.csv` |
| Kimi/Qwen physical, photographic and distribution-FVD results | `results/additional_experiments/progress.json` and `scores/`; use the live directory below for later completions |
| Tariffs, coverage checks and a reproducible cost exporter | `results/tariffs.json`, `results/price_sources/`, `results/cost_release_validation.json`, `results/export_cost_tables_from_records.py` |

The new accepted-run index covers 2,349 deliveries: Astra6's four main cohorts,
the two GPT62Sol reasoning controls, VBench2's three physical dimensions, and
the admitted Kimi/Qwen deliveries. The original core, Claude and supplementary
indices remain in `records/`; full observable traces are linked separately
rather than copied into one writing ZIP.

Actual-cache correction: DeepSeek original runs contain reported cache counters;
the older writing index omitted that field. Read [cache accounting](COST_CACHE_ACCOUNTING.md)
and the [actual-cache supplement](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-paper-20261201/actual_cache)
for the verified reported-cache estimates alongside the standardized 70% scenario.

## Cost definitions and gaps

- All primary estimates use the same 70% cache-hit scenario and the cited API
  tariff. Claude now has a documented Opus5.5 Standard tariff instead of empty
  cost cells. Its Xhigh main profile is not merged with its Medium profile.
- DeepSeek's existing off-peak reference is retained. Three cohorts have
  incomplete terminal token totals: Physics-IQ main has fifteen missing pairs,
  PCVE main has two, and Higher has one. The CSV reports accepted/accounted
  counts and a covered-sample mean; it never substitutes that mean for a
  complete-cohort cost.
- Output already includes reported reasoning tokens. They are not charged
  twice. Failed attempts, cache-write surcharges, GPU/tools and evaluators are
  excluded from the accepted-delivery reference, as in the previous tables.
- GPT context premiums use per-request sums when they match the accepted
  terminal totals. A base-rate fallback is identified. Subscription quota
  readings are distinct from API-equivalent dollar estimates.
- Kimi/Qwen token records are included; their tariffs are not invented.

To reproduce the cost CSV from the extracted ZIP:

```bash
python results/export_cost_tables_from_records.py \
  --records records/cost_run_records.jsonl \
  --tariffs results/tariffs.json \
  --output rebuilt_costs.csv
```

The same portable exporter is available as
[tools/export_cost_tables_from_records.py](../tools/export_cost_tables_from_records.py).

## New experiment status and live results

Astra6 main generation, both GPT62Sol reasoning-control generations, and all
VBench2 physical-subset generations are complete. Medium/Xhigh original
Physics-IQ grading is complete. Additional grading and upload stages are kept
separate from generation completion.

VBench2 remains **Mechanics, Thermotics and Material only**: 157 official
prompts, three independent videos each. The original evaluator and its pinned
LLaVA-Video model are retained. Diversity is outside this experiment. See
[the VBench2 protocol](VBENCH2_PHYSICS3_PROTOCOL.md).

Kimi/Qwen source admission is complete. RBench/PhyGenBench physical scores and
distribution FVD have completed; remaining physical grading and photographic
tail recovery use the same published protocols. Kimi K3's PCVE generation
failed, as confirmed by the experiment owner on December 1. No accepted PCVE
outputs were delivered. Report this cohort as **generation failed**, with
physical/appearance/FVD scores left unmeasured; do not label it awaiting delivery
or assign a zero score.

Read [the live additional-results directory](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-additional-20261130)
for subsequent grading completions. `progress.json` is the summary;
`scores/` contains score evidence. New videos, exact legal input assets and
sanitized full observable traces are being published under `videos/`,
`inputs/` and `records/`. `records/inventory.json` is the upload inventory.
An accepted generation or a prospective trace URL does not prove upload
completion: check the inventory and recorded hashes before using an asset.

## Compatibility fixes

The final Astra delivery was rejected because the static audit mistook integer
division inside an escaped Python code string for an outside file path. The
audit now retains source offsets while decoding a literal code block; actual
path strings remain blocked. Original code and RGB were preserved during
revalidation. The harness test suite and sandbox doctor passed.

The collaborator evaluation configs now expose every retained successful
attempt ordinal. This repairs cases previously missed by an evaluation-only
one-attempt window; it neither changes generation budgets nor launches new
Kimi/Qwen generation. Prompts and conditioning-image hashes were rechecked.
GPU scoring uses the existing pinned FFmpeg binary after fixing its search path.

For the complete older analysis, qualitative and trace map, continue with
[PAPER_WRITER_HANDOFF.md](PAPER_WRITER_HANDOFF.md). The compiled PDF retained
in the package is the previous manuscript; new machine-readable results and
the added cost table are the inputs for the next writing pass.

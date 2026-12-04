# December 4: actual-cache cost accounting

The current paper and dashboard use undiscounted Standard API list prices and
recorded cache, except one clearly marked estimate: GPT-6.1-Sol Physics-IQ main
uses an assumed 95% cache rate because its telemetry is flagged anomalous.
The original counters remain unchanged in the accounting release. The 70% scenario in older writing snapshots is archival.

Read the [actual-cost data release](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/actual_costs_20261204):

- `official_standard_tariffs.json`: model-specific rates, URLs and evidence dates.
- `all_actual_costs.json`: full-cohort prices and accounting coverage.
- `claude_actual_costs.csv`: separate collaborator High/Medium/Xhigh cohorts.
- `ANALYSIS_TABLE_SNAPSHOT.json`: current paper table and figure inputs.
- `paper_cost_figure_points.json`: the plotted Physics-IQ main comparison.

Rebuild with `tools.build_registered_cost_snapshot` and an explicit price file,
or use `tools.export_cost_tables_from_records` on accepted token records.
Missing cache counts, unverified context premiums and unavailable official prices stay unknown. Three DeepSeek points use the marked complete-usage means below.
The [accounting contract](COST_CACHE_ACCOUNTING.md) explains cache writes,
reasoning tokens, per-request context tiers and excluded non-token overhead.

The paper now keeps three video benchmarks in its main table and places image
results in a separate table after ablation. Table 1 no longer has the GT/VLM
label row or the Best prior method row. These presentation changes preserve
all underlying benchmark outputs and scores.

## Current cache appendix and model selection

- [All 94 cache rates and coverage](https://huggingface.co/datasets/HuggingFriends/PixelWorld/blob/main/paper_writing/actual_costs_20261204/CACHE_HIT_RATES.md).
- [CSV](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/actual_costs_20261204/cache_hit_rates.csv) and [JSON](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/actual_costs_20261204/cache_hit_rates.json).
- `paper_reported_costs.json` separates the marked 95% estimate from the original `all_actual_costs.json`. Never relabel an assumed cache share as an observed one.
- DeepSeek Physics-IQ Default, Physics-IQ Higher effort, and PCVE Vision report the mean over 183/198, 197/198, and 127/129 cases with complete usage. Coverage appears beside the points and in the paper captions.
- The two main ablation tables focus on GPT-6.2-Sol and DeepSeek-V4.1-Flash; the six-model tables remain in the appendix.
- `tables/cache_main.tex` and `tables/cache_analysis.tex` contain every video cost cohort, including the separately recorded GPT-6.2-Sol Medium/Xhigh conditions.
- Kimi K3 PCVE uses Fail for confirmed generation failure. Unmeasured results retain a dash. Seed must not be labeled all-failed: the fresh inventory finds accepted Physics-IQ and PhyGenBench cases, with unresolved PCVE infrastructure outcomes.

Read [the current manuscript source ZIP](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/actual_costs_20261204/manuscript_update.zip) for the corresponding appendix and figures. Older frozen writing ZIPs remain historical snapshots.

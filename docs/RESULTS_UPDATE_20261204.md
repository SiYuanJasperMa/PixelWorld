# December 4: actual-cache cost accounting

The current paper and dashboard use reported cache counters and undiscounted
Standard API list prices. The 70% scenario in older writing snapshots is archival.

Read the [actual-cost data release](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/actual_costs_20261204):

- `official_standard_tariffs.json`: model-specific rates, URLs and evidence dates.
- `all_actual_costs.json`: full-cohort prices and accounting coverage.
- `claude_actual_costs.csv`: separate collaborator High/Medium/Xhigh cohorts.
- `ANALYSIS_TABLE_SNAPSHOT.json`: current paper table and figure inputs.
- `paper_cost_figure_points.json`: the plotted Physics-IQ main comparison.

Rebuild with `tools.build_registered_cost_snapshot` and an explicit price file,
or use `tools.export_cost_tables_from_records` on accepted token records.
Missing cache counts, unverified context premiums and unavailable official
prices stay unknown; covered-run means do not substitute for complete cohorts.
The [accounting contract](COST_CACHE_ACCOUNTING.md) explains cache writes,
reasoning tokens, per-request context tiers and excluded non-token overhead.

The paper now keeps three video benchmarks in its main table and places image
results in a separate table after ablation. Table 1 no longer has the GT/VLM
label row or the Best prior method row. These presentation changes preserve
all underlying benchmark outputs and scores.

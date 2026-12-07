# PixelWorld: paper-writing handoff

Start here when writing or reviewing the manuscript. The source, result tables,
qualitative figures, per-run tokens and observable native conversations belong
to the same release. Do not infer scores from generation status or rerun accepted
videos to select better results.

Latest update: **Kimi K3 PCVE is now complete**, including official physical
evaluation and all five appearance metrics on 129 cases. The newer delivery
supersedes the December 1 failed-delivery status. Start with
[the December 8 writing update](EVALUATION_CLOSEOUT_20261208.md) and its linked
HF audit files before interpreting cells in older frozen ZIPs.

## Download the writing data

- [December 1 update: DeepSeek/Claude costs and new experiment results](RESULTS_UPDATE_20261201.md).
- [Public dataset](https://huggingface.co/datasets/HuggingFriends/PixelWorld).
- [Current writing update and verified result files](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/evaluation_closeout_20261208).
- [Download the verified December 8 writing ZIP](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/evaluation_closeout_20261208/paper_writer_update.zip): current manuscript snapshot, compiled PDF and corrected audit inputs. All VideoCoder reproduction videos are separately available from the linked update.
- The December 8 update incorporates corrected Claude cache-creation billing,
  original PCVE appearance values, completed Kimi evaluation and matched local
  PhyGenBench baselines. Its progress file distinguishes ongoing media upload
  from completed evaluations. The older bundles below remain frozen references.
- [Writing release](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-paper-20261130).
- [Download the writing ZIP](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/pixelworld-paper-20261130/paper_writer_bundle.zip).
- Start with `README.md` and `manifest.json` inside the ZIP.
- [Additional experiment scores and live progress](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-additional-20261130): Kimi/Qwen intake, GPT-6.0-Astra main completion, GPT-6.2-Sol Medium/Xhigh and the VBench2 three physical dimensions. Start with `progress.json` and `scores/`; these additions do not modify the frozen writing ZIP.
- Public dashboard: https://huggingfriends-pixelworld-dashboard.static.hf.space/index.html

The bundle contains:

| Directory | Contents |
|---|---|
| `manuscript/` | Current ICML LaTeX, bibliography, tables, figures, prompt assets and compiled PDF |
| `results/` | Main physical results, complete Text/Vision pairs, resolution/FPS/thinking score and cost tables, photographic ratings and FVD |
| `records/` | Per-run index, reported input/output tokens, immutable HF trace links and coverage/gap reports |
| `qualitative/` | Fixed case panels and source/provenance records for examples |

## Frozen November 30 result-to-source map

| Paper material | Frozen data in the writing ZIP | Evaluation / presentation instructions |
|---|---|---|
| Four-benchmark main table | `results/main_physical_scores.csv`, `manuscript/RESULTS_SNAPSHOT.json` | [Main protocol](MAIN_SUITE_20261124.md), `manuscript/appendix.tex` |
| Text versus Vision | `results/text_vision_score_cost_tokens.csv` | Complete matched pairs; main Vision is reused; `manuscript/tables/text_vision_full.tex` |
| Resolution, FPS, thinking | `results/resolution_fps_thinking_score_cost.csv` | Fixed-factor Physics-IQ conditions; `manuscript/tables/compute_settings_full.tex` |
| API-equivalent cost | The two analysis CSVs above, `results/main_other_costs.csv` | `manuscript/ANALYSIS_TABLE_SNAPSHOT.json`, `manuscript/generate_analysis_tables.py` |
| Photographic appearance | `results/appearance_analysis.json`, `results/video_quality_baselines.json`, `results/collaborator_all.json` | [Runbook evaluation section](EXPERIMENT_RUNBOOK.md#5-physical-evaluation-fvd-and-subjective-quality), exact rubric in `tools/evaluate_video_photographic_gpt61.py` |
| Distribution FVD | `results/fvd_all.json`, baseline/collaborator JSONs above | Frozen benchmark-specific reference pools; source-relative PCVE quality FVD remains separate from official target FVD |
| Per-run tokens and native conversations | `records/run_tokens.csv`, `records/accepted_run_records.jsonl`, collaborator/supplementary indices | `download_paper_records.py`, [recording contract](DATA_RECORDING_CONTRACT.md), coverage reports |
| Qualitative evidence | `qualitative/`, `manuscript/figures/`, `manuscript/tables/qualitative_sources.tex` | Fixed cases and their recorded provenance; follow native trace/video links for further inspection |
| Supplementary benchmark results | `results/supplementary_all.json`, `manuscript/RESULTS_SNAPSHOT.json` | [Supplementary protocols](SUPPLEMENTARY_RESULTS.md); full WorldArena EWM remains unavailable |

Earlier resumed experiments are separate from the November 30 frozen release:
GPT-6.0-Astra main completion, GPT-6.2-Sol Medium/Xhigh Physics-IQ controls,
and [the official VBench-2.0 physical subset](VBENCH2_PHYSICS3_PROTOCOL.md).
Their latest completion state is recorded in the December 8 update. Kimi PCVE
has since received a complete delivery and evaluation. Current reasoning
tables identify execution harness versions and the selected Xhigh cohort;
older cohorts retain their own provenance and are not silently merged into
an identical controlled setup.

GitHub holds source and protocol documents. Hugging Face holds score data,
manuscript snapshots, generated media and trace archives. The writing release
freezes the data used by the current paper; the dashboard's live metadata may
subsequently advance. Use `manifest.json` hashes and pinned record URLs for
reproducible presentation. All result edits should name their source snapshot.

The full native messages, model outputs, tool calls/returns and retained program
revisions are in the indexed trace archives, rather than duplicated inside one
large writing ZIP. They remain independently downloadable from the public HF
dataset. Credential and private-path redaction is documented; unavailable
original HTTP bodies and unreturned internal reasoning are not invented.
The release contains `collaborator_run_records.jsonl` for Claude's additional
profiles and examples, and `observable_text_archive_inventory.json` for grouped
full-text backfills. Its coverage report distinguishes a normal per-case trace,
a recovered observable-text archive, and an unresolved public-record gap.

## Read the current evidence

The main portfolio is Physics-IQ Verified (198 I2V), RBench Common Manipulation
(50 I2V), PhyGenBench (160 T2V) and PCVE-RigidBench (129 V2V editing).
Regular analysis uses six coding models, covering Text/Vision, 480p/1080p,
12/48 FPS and Low/Higher effort around the 720p/24 FPS/High baseline.
The retained regular analysis generation covers 10,350 videos.

Current complete main models are GPT-6.1-Sol, GPT-5.6-Sol/Terra/Luna,
DeepSeek-V4.1-Flash, GPT-6.2-Sol/Astra and Claude Opus 5.5. Claude's extra
198-case medium Physics-IQ profile remains separate from its xhigh main row.
Fable's two cases are examples, not a full benchmark. Hydrogen, Qwen4 and Kimi K3
remain marked pending until their own delivery/evaluation is verified.

The primary result is that existing coding agents and an interpreter can produce
competitive physical RGB predictions and especially strong counterfactual edits
without training a new video generator. Appearance depends strongly on the
available observations: T2V is weaker; I2V and V2V preserve much more appearance.
Fine manipulation remains difficult. Cross-benchmark appearance differences are
observational, not a causal reference-removal experiment.

## Interpret scores correctly

| Benchmark / measurement | Interpretation |
|---|---|
| Physics-IQ | Pinned official Verified metric; percent, not fraction |
| PCVE | Pinned released PES; all 129 cases, no separate removal-only Table 2 |
| RBench | Official GPT branch with GPT-6.1-Sol, normalized `(raw-1)/4`; not the combined GPT+Qwen board |
| PhyGenBench | Approved three-stage GPT-6.1-Sol adaptation; not numerically equivalent to native VQAScore |
| Photographic appearance | Separate GPT-6.1-Sol rubric, both presentation orders; PCVE reports source-relative change |
| FVD | Distribution distance with frozen extractor/sampling/reference pool; never a paired reconstruction score |

MiniMax H3 is the main video-model reference. Its Physics-IQ/PCVE values are
quoted official results; RBench/PhyGen values are our matched local H3
re-evaluations under the same adapted judge. Reported SOTA uses FLUX 3 large's
original single-sample I2V row and VideoPhysEdit (Wan-Move)'s PCVE Table 1.
Native RBench/PhyGen leaderboard scores do not enter the adapted columns.

FVD pools are Physics-IQ's 198 official references, PCVE's unedited source
distribution, PhyGen's WISA-2048 and RBench's RoVid-X-2048. Scores across these
different pools are not one shared realism scale. PCVE's target-reference
physical-evaluator FVD is separate from the source-reference quality analysis.

## Inspect input/output and token records

```bash
python -m tools.download_paper_records \
  --index paper_writer_bundle/records/accepted_run_records.jsonl \
  --output records --model gpt62-sol --condition physics_iq_fps48
```

This first prints a read-only plan. Add `--download` to fetch the archives and
verify recorded sizes/SHA256. Omit filters to download every available indexed
record. Use `run_records.jsonl` instead of `accepted_run_records.jsonl` to include
retained failed/infra attempts. Output is organized by benchmark, model,
condition, case and attempt. Read `record_coverage.json` and the gap report first.

Native archives can contain `logs/full_rollout.jsonl`, native event/session
JSONL, tool returns, `logs/token_budget.json`, task text, final code and recorded
revisions. Member names differ by execution version. A file existing is not a
promise that every original transport message or image was retained.
For a grouped backfill, the downloader saves one verified archive in
`_text_archives/` and a `record.json` in each selected run directory. The latter
identifies the member prefix for that run, avoiding repeated group downloads.

Input tokens include cached tokens. Reported counters are distinct from a single
context-window size. Do not add cumulative usage snapshots repeatedly.
The standard cost scenario assumes 70% cache hits and excludes failed attempts,
GPU/tools and judges; it is not actual subscription quota billing. Missing or
partial token accounting remains unknown and cannot become zero cost.

## Supplementary results and manuscript tasks

PhyGround has 250 completed local official PhyJudge-9B evaluations; its Overall
combines general and pooled physical-law scores. The exact value and per-law
results are in the bundle. Human leaderboard
references use a different judge. WorldArena2 has 1000 generated videos and three
completed original Qwen3-VL components; full EWMScore remains pending organizer
evaluation. The owner has submitted its email and will manage follow-up.

Main manuscript tables now separate physical results, Text/Vision comparisons,
compute settings and API-equivalent costs. Only the Physics-IQ cost-score plot
remains. The original seven-benchmark context figure is removed.

Remaining writing work: unified quality table, appropriate per-case uncertainty,
audited trace-behavior analysis, complete benchmark citations/judge prompts,
tariff/provenance tables and final layout. The three-model AA family association
is exploratory, not proof of a general capability correlation. Video-Coder uses
trained Blender drafts plus downstream video synthesis; PixelWorld evaluates
program-computed RGB directly. Solve Vision with Code is concurrent visual
reasoning work, and WorldCoder concerns executable environment models/planning.

Paused or discarded Flash/GLM/OpenCode/init routes are not paper results to
restart. Preserve separately tagged failed records for delivery analysis;
retry-window exhaustion alone is not a verified model-level failure.

Per-case analysis and figure assets: [writer guide](CASE_ANALYSIS_WRITER_GUIDE.md).

Gemini Hydrogen continuation, thinking profiles and automatic uploads: [protocol](GEMINI_THINKING_ANALYSIS.md).

# PixelWorld: paper-writing handoff

Start here when writing or reviewing the manuscript. The source, result tables,
qualitative figures, per-run tokens and observable native conversations belong
to the same release. Do not infer scores from generation status or rerun accepted
videos to select better results.

## Download the writing data

- [Public dataset](https://huggingface.co/datasets/HuggingFriends/PixelWorld).
- [Writing release](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-paper-20261130).
- [Download the writing ZIP](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/pixelworld-paper-20261130/paper_writer_bundle.zip).
- Start with `README.md` and `manifest.json` inside the ZIP.
- Public dashboard: https://huggingfriends-pixelworld-dashboard.static.hf.space/index.html

The bundle contains:

| Directory | Contents |
|---|---|
| `manuscript/` | Current ICML LaTeX, bibliography, tables, figures, prompt assets and compiled PDF |
| `results/` | Main physical results, complete Text/Vision pairs, resolution/FPS/thinking score and cost tables, photographic ratings and FVD |
| `records/` | Per-run index, reported input/output tokens, immutable HF trace links and coverage/gap reports |
| `qualitative/` | Fixed case panels and source/provenance records for examples |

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

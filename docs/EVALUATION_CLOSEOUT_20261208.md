# PixelWorld writing update — December 8, 2026

Start with the [current HF update and audit files](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/evaluation_closeout_20261208).
The manuscript tables and cost corrections are in Overleaf commit `d75533c`;
commit `480dd8f` then aligns the machine-readable result index with those tables.

This update supersedes the December 1 failed Kimi PCVE delivery status and the
older closeout page's PCVE source-delta presentation. GitHub stores protocol
and handoff documents; HF stores scores, measured costs, case records and media.

## What changed

- PCVE photographic realism, MUSIQ and CLIP-IQA+ report original generated-video
  means. FVD and JEDi retain their distances against the frozen source-video
  distribution. The main and appendix tables use the same presentation.
- Reasoning tables show execution harness versions. The selected GPT-6.2-Sol
  Xhigh cohort uses Codex 0.169.0. Other recorded cohorts remain archived.
- Claude's native logs expose one-hour cache-creation counters. The corrected
  cost audit includes cache creation, reads, ordinary input and output at
  undiscounted official Standard prices. All imported Claude token totals were
  checked against the exported case records.
- Cost coverage and incomplete image-delivery counts are documented in the
  appendix. The main numeric tables show scores and costs directly. DeepSeek
  costs use complete available usage records; the historical GPT-6.1-Sol
  Physics-IQ estimate remains explicitly labelled as a cache-rate scenario.
- Kimi PCVE official physical evaluation and all five appearance metrics are
  complete on the new 129-case delivery.
- Astra OmniPhys's Qwen judge now covers all 274 images. Its PhyEditBench
  aggregate uses 237 admitted outputs; the owner closed the final generation
  case without another retry.
- PhyGenBench baseline rows now use our own MiniMax H3 + PE, Cosmos3 Super,
  Wan2.2-TI2V-5B and Video-Coder-9B + MiniMax H3 reproductions. All numeric rows
  use the same GPT-6.1-Sol MCQ adaptation. Quoted native-paper values are
  excluded from this matched comparison.
- DeepSeek WorldArena2 was cancelled. Its original artifacts remain archived,
  and its row is removed from the embodied results table. MiniMax H3's local
  WorldArena2 evaluation is complete. Local-11 is distinct from official
  15-component EWMScore.

## Result files for writers

| Material | HF file or folder | How to use it |
|---|---|---|
| Displayed reasoning profiles and cost evidence | [reasoning_cost_audit.json](https://huggingface.co/datasets/HuggingFriends/PixelWorld/blob/main/paper_writing/evaluation_closeout_20261208/reasoning_cost_audit.json) | Match model, effort and harness; retain archived cohorts separately |
| Costs and official tariffs | [costs/](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/evaluation_closeout_20261208/costs) | Use corrected accepted-run cost and coverage; distinguish estimates from observed cache counters |
| Full original visual-quality values | [visual_quality_raw.json](https://huggingface.co/datasets/HuggingFriends/PixelWorld/blob/main/paper_writing/evaluation_closeout_20261208/visual_quality_raw.json) | Use original metrics, including PCVE; compare within each benchmark |
| Matched PhyGenBench baseline subscores | [phygenbench_matched_baselines.json](https://huggingface.co/datasets/HuggingFriends/PixelWorld/blob/main/paper_writing/evaluation_closeout_20261208/phygenbench_matched_baselines.json) | Four physical domains and overall under the shared judge |
| Kimi official PCVE aggregate and case metrics | [official/](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/evaluation/kimi_k3_pcve_20261207/official) | All 129 cases; includes property/scene aggregates and per-case CSVs |
| VideoCoder generation and evaluation | [VideoCoder reproduction](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/baselines/phygenbench/video-coder-9b-minimax-h3) | Manifest, final videos and full per-case judge decisions; check upload receipt before assuming media completion |
| Current completion and cancellation decisions | [progress.json](https://huggingface.co/datasets/HuggingFriends/PixelWorld/blob/main/paper_writing/evaluation_closeout_20261208/progress.json) | Completed evaluation is distinct from ongoing media upload |

The source ZIP, compiled PDF and all VideoCoder videos have been committed to
HF after [recovering the stalled Xet transport](HF_UPLOAD_TRANSPORT_RECOVERY.md).
The HF update records the final remote-file, ZIP and PDF verification receipt.
[Download the verified writing ZIP v2](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/evaluation_closeout_20261208/paper_writer_update_v2.zip).
The primary ZIP link also points to v2; v1 remains archived. Start with
`READ_FIRST.md` and the current `RESULTS_SNAPSHOT.json`. The current index has
all eleven video agents; historical pending rows remain only under
`legacy_snapshot`. Its numerical precision matches the displayed tables;
use the linked raw case records for unrounded statistical analyses.
Earlier writing bundles and trace indexes remain available through
[PAPER_WRITER_HANDOFF.md](PAPER_WRITER_HANDOFF.md).

The updated OmniPhys main table uses Qwen2.5-VL as its judge. Protected front
matter remains unchanged and may retain earlier GPT-6.1-Sol image-judge claims;
writers should reconcile those claims with the selected primary judge while
coordinating edits to the protected collaborator text.

## Work still authorized

All four official PhyGenBench local components are complete for all eleven
160-case cohorts (44/44 groups), with native output hashes and original
checkpoint versions verified. GPT-4o-dependent results remain blank; no paid GPT-4o call is
authorized. VideoCoCo's original code is available, but the public model
repository has not supplied the tuned transformer weights needed for its
reproduction. Keep its measurements blank until that checkpoint is available.

The [official local-component release](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/phygenbench_official_local_20261208)
contains complete per-case numeric results, native/published hashes and pinned
weight revisions. Its [dedicated progress page](https://huggingfriends-pixelworld-dashboard.static.hf.space/phygen_local_progress_20261208.html)
tracks the four local components separately. These components do not constitute
the complete official total without the GPT-4o-dependent measurements.

The [closeout progress page](https://huggingfriends-pixelworld-dashboard.static.hf.space/evaluation_closeout_20261208.html)
reports the observed snapshot. Main-paper physical results remain separate
from these local component progress counts.

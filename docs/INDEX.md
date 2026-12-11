# Documentation

Current code: https://github.com/SiYuanJasperMa/PixelWorld

Results: https://huggingfriends-pixelworld-dashboard.static.hf.space/index.html

## Start here

For manuscript work, start with [the paper-writing handoff](PAPER_WRITER_HANDOFF.md).
Read [the December 8 update](EVALUATION_CLOSEOUT_20261208.md) for the latest
cost audit, complete Kimi PCVE and current paper presentation.
It links one downloadable writing bundle and indexed full native records.

[Experiment runbook](EXPERIMENT_RUNBOOK.md) covers main/analysis experiments,
physical evaluation, FVD, subjective quality, video/record storage, progress,
publication and cleanup. On the owner's machine, repository-root
`EXPERIMENT_HANDOFF.local.md` adds exact private paths and the latest operator
decisions. `runtime.local.json` powers `python -m tools.ops.status`; neither
local file belongs in Git.

**New collaborator entry:** [Gemini Neon/Hydrogen and Astra 6.2 from zero](RUN_GEMINI_NEON_HYDROGEN_MAIN_FROM_ZERO.md) specifies the current three-video/two-image assignment, fixed clients, login, native input preparation, records, ZIP and HF delivery.

**Hunyuan HY4 completion:** [Physics-IQ / PhyGenBench task and full-trace delivery](RUN_HUNYUAN_HY4_VIDEO_COMPLETION.md) specifies the two remaining video benchmarks, the existing WorkBuddy client, per-request input/output/cache accounting, and ZIP/HF delivery.

**Last Exam collaborator task:** [HY4 / Kimi K3 / Qwen4 from zero](RUN_HY_KIMI_QWEN4_LAST_EXAM_FROM_ZERO.md) gives the pinned40-task input preparation, one-sample Vision-Agent setting, full code/RGB/trace/token/cache contracts and ZIP/HF delivery.

## Run main experiments

| Task | Guide |
|---|---|
| Inspect registered snapshots and actual owner processes without starting work | `python -m tools.ops.status --map runtime.local.json` |
| Understand the four benchmarks and protocol pins | [Current main suite](MAIN_SUITE_20261124.md) |
| Run an exact model with Codex 0.169.0 | [Add-model runbook](ADD_MODEL_RUNBOOK.md) |
| Claude collaborator: 537 Vision samples | [Claude assignment](RUN_CLAUDE_MAIN.md) |
| Kimi/Qwen collaborator: 537 samples each | [Kimi + Qwen assignment](RUN_KIMI_QWEN_MAIN.md) |
| Gemini with native Antigravity and measured subscription quota | [Antigravity runbook](RUN_ANTIGRAVITY_SUBSCRIPTION.md) |
| Hand a task to another collaborator | [Handoff template](COLLABORATOR_HANDOFF.md) |
| Choose configuration templates | [Configuration guide](../configs/README.md) |

## Evaluate and interpret results

| Task | Guide |
|---|---|
| Dispatch evaluation and monitor its coverage | [Automatic evaluation](AUTOMATIC_EVALUATION.md) |
| Keep accepted runs, evaluator versions and partial scores distinct | [Result provenance](RESULT_PROVENANCE.md) |
| Compare native video-model outputs | [Local baseline evaluation](PHYSICS_IQ_BASELINE_REEVALUATION.md) |
| Compare Codex, OpenCode and Claude Code | [Harness comparison](HARNESS_COMPARISON.md) |
| Review framework and analysis design | [Paper framework](FRAMEWORK_FOR_PAPER.md) |

Physical scores, GPT-6.1-Sol appearance scores and reference-pool FVD are
separate measurements. Full scores require complete, matching case coverage.

## Publish and operate

| Task | Guide |
|---|---|
| Use the canonical GitHub, HF and local locations | [Repository and publication ownership](REPOSITORY_AND_PUBLICATION.md) |
| Upload videos, sanitized complete traces and live progress | [HF publishing](HF_PUBLISHING.md) |
| Update the dataset and Space cards | [Dataset README](HF_DATASET_README.md) · [Space README](HF_SPACE_README.md) |
| Store and verify private originals | [Storage layout](STORAGE_LAYOUT.md) · [Storage policy](STORAGE_POLICY.md) |
| Record inputs, outputs, tokens and candidate history | [Recording contract](DATA_RECORDING_CONTRACT.md) |
| Retry failed deliveries without rerolling successful videos | [Retry policy](RETRY_POLICY.md) |
| Verify provider errors and preserve failed attempts during recovery | [Provider failure recovery](PROVIDER_FAILURE_RECOVERY.md) |
| Check filesystem and task boundaries | [Isolation](FILESYSTEM_ISOLATION.md) · [Workspace contract](WORKSPACE_AND_TASK.md) |
| Recover a stopped service | [Service recovery](SERVICE_RECOVERY.md) · [Monitoring recovery](MONITORING_RECOVERY.md) |
| Locate current command-line utilities | [Tools guide](../tools/README.md) |

## Historical material

[Archive index](archive/README.md) contains superseded protocols and experiments.
The [November 17 freeze](FINAL_EXPERIMENT_PROTOCOL.md),
[old main protocol](MAIN_EXPERIMENT_PROTOCOL.md), RoboJudge, Pi/DSH and Flash
records remain for provenance. Historical deployment URLs are not current
publishing targets. Use the current main suite and add-model runbook for new runs.

Image benchmark collaborators: [Kimi / Qwen image generation and editing runbook](RUN_IMAGE_BENCHMARKS.md).

- [Image results, all-model progress and Claude intake](IMAGE_RESULTS_AND_PROGRESS.md)

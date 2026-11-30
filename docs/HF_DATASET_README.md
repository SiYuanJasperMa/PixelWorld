---
license: other
task_categories:
- image-to-video
- text-to-video
- video-to-video
tags:
- pixelworld
- coding-agent
- physics
---

# PixelWorld: generated videos and agent traces

[Dashboard](https://huggingfriends-pixelworld-dashboard.static.hf.space/index.html) ·
[Code and current protocol](https://github.com/SiYuanJasperMa/PixelWorld) ·
[Upload guide](https://github.com/SiYuanJasperMa/PixelWorld/blob/main/docs/HF_PUBLISHING.md)

**Writing and review:** [Paper-writing handoff](https://github.com/SiYuanJasperMa/PixelWorld/blob/main/docs/PAPER_WRITER_HANDOFF.md)
and [downloadable writing release](paper_writing/pixelworld-paper-20261130/README.md).
The release contains ICML manuscript sources/PDF, main and analysis results,
qualitative panels, per-run token indices, and verified links to available full
native conversations and recovered text archives. Read its coverage report
before interpreting record completeness.

Coding agents write Python and emit RGB video frames directly. The current
main suite contains Physics-IQ Verified (198 I2V cases), RBench Common
Manipulation (50 I2V cases), PhyGenBench (160 T2V prompts), and PCVE-RigidBench
(129 V2V edits). Main quality is 720p at 24 FPS; PCVE retains its 4-second
editing timeline, the other tasks use 5 seconds. The code repository documents
protocol versions and judge adaptations.

The main roster includes GPT-6.2-Sol, GPT-6.1-Sol, GPT-5.6-Sol,
GPT-5.6-Terra, GPT-5.6-Luna, DeepSeek-V4.1-Flash, Seed-2.1-Pro-0915,
and **Gemini 4 Hydrogen High** (`gemini-4-hydrogen-high`). Hydrogen uses
the pinned native **Antigravity CLI 1.5.18** ACP harness, the same four
main benchmark inputs and media contracts, and a 1M output-token budget.
It appears in the normal main matrix and per-case video/trace browser.
Historical GPT-6-Astra results remain separate from the current main roster.
A registered model may still be generating or uploading. Use the coverage
report, not this card or the repository file count, to check completeness.


The additional native **GPT-6.2-Astra** cohort is keyed `gpt62-astra-native`.
It uses native OpenAI authentication and **Codex 0.172.0 / high / default**;
the TRAEX main and controlled Codex baseline remain pinned to **0.169.0**.
These routes and versions are explicitly separate. The completed 41-run quota
study has [per-run tokens and measured account-quota changes](metadata/astra62_native_quota_final.json).
Registration of this partial cohort does not claim a full benchmark score.

| Entry | Contents |
|---|---|
| [metadata/main_suite_status.json](metadata/main_suite_status.json) | Current model × benchmark progress and objective scores |
| [metadata/experiment_index.json](metadata/experiment_index.json) | Current main suite and harness index |
| [metadata/publication_coverage.json](metadata/publication_coverage.json) | Per-group current detail hashes and upload receipts |
| [live/catalogue.json](live/catalogue.json) | Current per-case discovery; includes historical groups |
| `live/<suite>/<model>/<track>/index.json` | Cases and permanent attempt record IDs |
| `live/<suite>/<model>/<track>/<record>.json` | Prompt, generation code, tokens, validation and candidate links |
| `live/<suite>/<model>/<track>/<record>.trace.tar.gz` | Sanitized full native trace, recorded tool images and code revisions |
| `data/assets/<hash>/` | Shared immutable video previews and posters |
| `data/`, `traces/` | Earlier compatible snapshots and aggregate trace bundles |
| `baselines/` | Separately identified video-generation comparators |
| `analyses/`, `analysis/` | Existing analysis artifacts, including retired conditions |

| `paper_writing/pixelworld-paper-20261130/` | Frozen manuscript/result bundle, record indices, grouped full-text archives and coverage |

## Retained analysis suite

The analysis roster is GPT-6.1-Sol, GPT-5.6-Sol, GPT-5.6-Terra,
GPT-5.6-Luna, DeepSeek-V4.1-Flash and **GPT-6.2-Sol**. Check recorded generation
and scoring coverage: a config or queued condition is not a completed run.

| Analysis | Scope |
|---|---|
| Text versus Vision | Physics-IQ, RBench Common Manipulation, PhyGenBench and PCVE; main Vision outputs are reused |
| Resolution | Physics-IQ: 480p / 720p / 1080p at 24 FPS |
| FPS | Physics-IQ: 12 / 24 / 48 FPS at 720p and a fixed five-second duration |
| Thinking | Physics-IQ: low / high / the model's verified higher or maximum mode |
| Agent harness | Physics-IQ, the same model and 720p/24 FPS: Codex 0.169.0 / OpenCode 1.19.6 / Claude Code 2.1.304 |
| Video quality | Separate GPT-6.1-Sol appearance scores and benchmark-specific FVD |

Harness effects require
matched cases, model settings and evaluator provenance; delivery counts alone
are not an effect score. Transport/usage-recording failures retain their
original evidence and must be separated from model-quality failures.

## Upload results and refresh the dashboard

From the code checkout, use the exporter to register and sanitize a run before
uploading. The owner must register its suite/model/track and durable run root
in the local `live_sources.json`; uploading an unindexed MP4 does not add a
model to the main table. Credentials belong in an authorized private token
file, never in this dataset or GitHub.

```bash
python -m tools.publish_hf_incremental \
  --source "$PUBLICATION_SOURCE" \
  --state "$PUBLICATION_LEDGER" \
  --token-file "$HF_TOKEN_FILE" --batch-size 8 --interval 60
```

This supervised uploader atomically publishes ready case records, playable
media and sanitized traces, retaining hash/commit receipts and reusing matching
uploads. A separate progress watcher and dataset-first dashboard publisher
refresh the index and paired HTML snapshot. The browser reads HF every 60
seconds; snapshot publication checks every minute. Media and trace
readiness are separate from generation completion. The complete workflow is
[HF_PUBLISHING.md](https://github.com/SiYuanJasperMa/PixelWorld/blob/main/docs/HF_PUBLISHING.md),
with a [collaborator assignment](https://github.com/SiYuanJasperMa/PixelWorld/blob/main/docs/COLLABORATOR_HANDOFF.md).

Existing paths remain for reproducibility. RoboJudge, Pi and retired Flash
artifacts are historical; they do not define the current main suite. Consult
the current index before pooling conditions. Objective physics scores,
subjective appearance scores and FVD remain separate metrics.

The budget is 1M reported output tokens per real attempt. Existing accepted
100k-budget deliveries are retained with their original budget. The ordinary
cap is five real model attempts; RBench permits one real candidate per sample.
Infrastructure records do not spend those caps and may produce a later record
ordinal. Failed attempts retain evidence and have no fabricated video.

The dashboard fetches the dataset status every 60 seconds and updates its main
table when the paired snapshot is available. The publisher checks every
minute. Video/trace uploads run independently; the coverage report describes
matching upload receipts, rather than a full remote byte audit.

Public exports exclude credentials, private machine paths, licensed standalone
benchmark inputs, references/masks and evaluator ground truth. Original API
request/response bodies and private readback archives remain in the owner's
private storage. A preview is compressed for browsing; official evaluation
uses the submitted RGB output. A source archive can be incomplete if native
recording was interrupted; its trace-status fields retain that limitation.

Private archive receipts describe original HTTP-body coverage. A sanitized full native trace does not establish that every raw HTTP request/response pair is present.

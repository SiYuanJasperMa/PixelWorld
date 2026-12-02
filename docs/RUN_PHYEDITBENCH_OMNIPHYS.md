# PhyEditBench and OmniPhys: image tasks in PixelWorld

PixelWorld was video-only (`i2v`, `v2v`, `t2v`, `video_edit`). Two image task types
were added so physics image benchmarks run through the same harness, sandbox and
recording:

| `task_type` | Input | Output | Used by |
|---|---|---|---|
| `image_edit` | `first_frame.png` + edit instruction | one edited RGB image | PhyEditBench |
| `t2i` | text prompt | one RGB image | OmniPhys |

Both require `frames: 1`. The agent still writes `generate.py` and calls
`artifact_io.save(frames, case_dir)` with shape `(1, H, W, 3)`; the image is
`frames/00.png`. Code: `pixelworld/media.py` (`contract`, `task_rules`) and
`pixelworld/runner.py` (`generation_task_text`, input copy). Test:
`tests/test_image_task_types.py`.

## PhyEditBench (image editing)

- Source: [Previsior/PhyEditBench](https://github.com/Previsior/PhyEditBench)
  (MIT), arXiv 2606.26551. Pinned commit `e5de0a12`.
- 238 real-world instances in 4 classes / 12 subclasses. Each instance is four
  frames cut from a real video (input → intermediate_1 → intermediate_2 → output),
  with three step instructions and one global instruction.
- Five official settings over the same data:

  | Type | Input | Target | Instruction |
  |---|---|---|---|
  | A | input | intermediate_1 | step 1 |
  | B | intermediate_1 | intermediate_2 | step 2 |
  | C | intermediate_2 | output | step 3 |
  | D | input | output | three steps concatenated (official packing) |
  | E | input | output | global "what would happen" instruction |

- **We run TypeE** (238 cases): the model must predict the physical outcome itself.
  The README leaderboard pools A–E, but paper Table 2 reports per-type scores for
  14 models, so TypeE is directly comparable (e.g. ChronoEdit-14B 8.23,
  Seedream4.0 8.15, GPT-Image-1.5 8.01).
- Prompt: the official instruction text, verbatim. Output resolution equals the
  input image (1280×1280, 1280×720 or 1920×1080).
- Prepare: `python tools/prepare_phyeditbench.py <repo>/bench inputs/phyeditbench TypeE`
  (any of TypeA–E; optional `primary/sub/id` filters).
- Scoring (not run here): official `gpt_eval.py`, VLM judge on 4 dimensions (1–10),
  weighted 0.2/0.3/0.4/0.1. Default judge is gpt-4o; `--judge_model` and
  `--base_url` allow another judge. Place outputs as
  `<model>/<Primary>/<Sub>/TypeE/<id>.png`.

## OmniPhys (text-to-image, replaces PhyBench)

- PhyBench (arXiv 2406.11802) has no public data (OpenGVLab/PhyBench returns 404),
  so OmniPhys is used for T2I.
- Source: [zjukg/OmniPhys](https://github.com/zjukg/OmniPhys) (CC BY 4.0, KDD 2026).
  Pinned commit `69c8fe32`. Test split: 839 queries over 14 physics concepts
  (density/buoyancy, levers, pressure, melting, reflection, refraction, diffraction,
  interference, …).
- Prompt: the official `query`, verbatim. No official resolution; we use 1024×1024.
- Prepare: `python tools/prepare_omniphys.py <repo>/data/splits/test.json inputs/omniphys`.
- Scoring (not run here): each query has yes/no diagnostic questions; official
  `ominiprompt/evaluate/eva_imgs.py` answers them with a **local** Qwen2.5-VL and
  reports accuracy (no paid API).

## Rendering policy

The image contracts forbid external simulation/rendering engines, learned weights and
external models, and allow local Python/numpy/PIL geometry and lighting, as in the main
Physics-IQ contract. They do **not** include the PhyGenBench photoreal clause
("construct directly in pixel space; do not build a scene/world model or simulation and
render it"). So a hand-written numpy ray tracer is allowed here. In the smoke runs, 3 of 5
OmniPhys cases used one (one also solved the flotation equilibrium before rendering); in
PhyEditBench about 5% of cases did, the rest edited the source pixels directly. Each
run keeps its exact `GENERATION_RULES.md` and `generate.py`, so these cases can be
filtered later if the policy changes.

## Run (Claude Code subscription, Opus 5.5)

Example configs: `configs/phyeditbench-typeE-claude.example.json`,
`configs/omniphys-test-claude.example.json` (fill `case_ids` with all prepared
cases). Same route as [RUN_CLAUDE_CODE_SUBSCRIPTION.md](RUN_CLAUDE_CODE_SUBSCRIPTION.md):
Opus 5.5, `reasoning_effort: high`, track `vision-agent`, one attempt per case.

## Smoke results (2026-12-02)

6/6 cases completed and passed output validation, no retries.

| Benchmark | Case | Output tokens | Minutes | API-equiv $ |
|---|---|---|---|---|
| PhyEditBench E | dice collision (120) | 15.4k | 3 | 0.58 |
| PhyEditBench E | liquid into petri dish (74) | 8.0k | 1 | 0.43 |
| PhyEditBench E | hammer on glass bottle (12) | 27.3k | 7 | 1.10 |
| OmniPhys | letter E before a mirror (0) | 12.7k | 5 | 0.42 |
| OmniPhys | aluminium toy in mercury (134) | 30.0k | 9 | 0.98 |
| OmniPhys | 8 kg lead vs paper plane on a seesaw (153) | 7.9k | 1 | 0.28 |

Mean about $0.63 per case at API prices. Weekly subscription usage went 0% → 1%
for these 6 cases. Last week's runs suggest roughly $5–8 per 1% of weekly quota,
so the full TypeE run (238) needs about 15–30% and OmniPhys (839) about 65–105%.

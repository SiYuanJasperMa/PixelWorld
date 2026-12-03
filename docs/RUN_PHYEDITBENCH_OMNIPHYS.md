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

- **OmniPhys (`t2i`)** follows the PhyGenBench photoreal contract word for word: construct
  the image directly in image/pixel space, do not build a separate scene/world model or
  physics simulation and render it, and make the scene as photorealistic as possible.
- **PhyEditBench (`image_edit`)** follows the main I2V contract (Physics-IQ, RBench):
  no external engines, weights or models; local numpy/PIL geometry, lighting, copying and
  warping are allowed. It has no pixel-space or photoreal clause.

Earlier OmniPhys smoke runs made under other wordings were archived (not deleted) and
rerun.

## Run (Claude Code subscription, Opus 5.5)

Example configs: `configs/phyeditbench-typeE-claude.example.json`,
`configs/omniphys-test-claude.example.json` (fill `case_ids` with all prepared
cases). Same route as [RUN_CLAUDE_CODE_SUBSCRIPTION.md](RUN_CLAUDE_CODE_SUBSCRIPTION.md):
Opus 5.5, `reasoning_effort: high`, track `vision-agent`, one attempt per case.

## Running another model (for other agents)

Use the same harness, rules and scope so results are comparable with the Claude
runs. Only the model block and the run root change.

1. **Get the code**: this branch (`claude-code-subscription-harness`), Python 3.11+,
   `uv sync`, `ffmpeg`. Follow [ADD_MODEL_RUNBOOK.md](ADD_MODEL_RUNBOOK.md) §1 for the
   Codex route (pinned Codex CLI, `PIXELWORLD_CODEX`, a `responses` provider with the
   exact versioned model ID, API key only in an environment variable). Claude uses
   [RUN_CLAUDE_CODE_SUBSCRIPTION.md](RUN_CLAUDE_CODE_SUBSCRIPTION.md), Gemini uses
   [RUN_ANTIGRAVITY_SUBSCRIPTION.md](RUN_ANTIGRAVITY_SUBSCRIPTION.md).
2. **Prepare inputs** (official data, verbatim prompts):
   ```bash
   git clone https://github.com/Previsior/PhyEditBench   # pinned e5de0a12
   git clone https://github.com/zjukg/OmniPhys            # pinned 69c8fe32
   python tools/prepare_phyeditbench.py PhyEditBench/bench inputs/phyeditbench TypeE   # 238 cases
   python tools/prepare_omniphys.py OmniPhys/data/splits/test.json inputs/omniphys     # 839 cases
   ```
   Case IDs are `phyedit_TypeE_<subclass>_<id>` and `omniphys_test_<index>`.
3. **Config**: copy `configs/phyeditbench-typeE-claude.example.json` /
   `configs/omniphys-test-claude.example.json` to `*.local.json`. Keep `protocol`,
   `max_attempts: 1`, `max_total_attempts: 1` and `output_token_budget: 1000000`; set
   `inputs_root`, a new `runs_root` for your model, `case_ids` = every prepared case
   (`sorted(os.listdir(inputs_root))`), and replace the `models` entry with yours
   (track `vision-agent`, `reasoning_effort: high`). Do not edit `task_spec.json`:
   the generation rules are produced from it by `pixelworld/media.py`.
4. **Run**: `pixelworld matrix run --config <your>.local.json`. One real attempt per
   case; do not rerun cases for quality. Each case writes `run_manifest.json`
   (`status`, `validation.pass`), `workspace/frames/00.png` and the full trace.
   Concurrency is `max_concurrency` (Claude used 16 on a 32-core host).
   **Memory**: give the launcher process at least ~1 GB per concurrent case. On
   2026-12-02/03 the Claude runs were launched under a 4 GB process memory limit
   (cgroup), the kernel OOM-killed the models' `generate.py` hundreds of times, and
   the affected cases (OmniPhys valid 119, PhyEditBench 33) were archived and rerun.
   The reruns use a launcher limit of 14 GB (OmniPhys, 16 concurrent) and 9 GB
   (PhyEditBench, 6 concurrent), kept well below host RAM (32 GB): an unbounded
   limit let one runaway `generate.py` (15-19 GB in a single allocation) exhaust
   the host. With a bounded limit a runaway script is killed on its own and the
   model sees `Killed` and retries smaller; a kill of a normal-sized (~2-3 GB)
   script means the limit is too tight and that case should be rerun.
   Check `journalctl -k | grep oom-kill` after a run.
5. **Package for scoring**:
   ```bash
   python tools/package_phyeditbench_for_eval.py <runs_root>/<model_key>/vision-agent \
       inputs/phyeditbench out/phyedit_generated <model_name>
   python tools/package_omniphys_for_eval.py <runs_root>/<model_key>/vision-agent \
       inputs/omniphys OmniPhys/data/splits/test.json out/omniphys_generated <model_name>
   ```
   PhyEditBench layout: `<model>/<Primary>/<Sub>/TypeE/<id>.png` for `gpt_eval.py
   --types TypeE`. OmniPhys layout: `<model>/<query>.png`. Note that the released
   `eva_imgs.py` reads a question format (`sample` / `questions`) different from
   `data/splits/test.json` (`generated_questions`), so it needs a small adapter:
   `python tools/omniphys_split_to_eva_imgs.py data/splits/valid.json valid_eva_imgs.json`.
   The Claude reference run uses the official **valid** split (274 queries, 350 questions).
6. **Publish**: HF dataset `HuggingFriends/PixelWorld`, suite folders parallel to the
   video benchmarks: `live/phyeditbench_typeE_<model>/`, `live/omniphys_valid_<model>/`
   (per-case records), plus `official_eval_layout/` inside the suite folder for the
   packaged images.

Claude Opus 5.5 reference (subscription route): PhyEditBench 238/238 valid, about
$0.54 per case at API prices; OmniPhys about $1.25 per case under the photoreal rule.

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

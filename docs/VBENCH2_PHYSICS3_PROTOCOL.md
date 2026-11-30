# VBench-2.0 physical dimensions: Video-Coder comparison

This supplementary experiment compares GPT-6.2-Sol PixelWorld outputs with the
reported physical results in [Video-Coder, Table 2](https://arxiv.org/html/2611.09894v1).
It uses the [official VBench-2.0 implementation](https://github.com/Vchitect/VBench/tree/master/VBench-2.0).
The frozen source revision is `fd18b3d055cb0fc6f066ca90fe2c3c8cbb698490`.

| Dimension | Official prompts | Independent videos per prompt | Required videos |
|---|---:|---:|---:|
| Mechanics | 57 | 3 | 171 |
| Thermotics | 50 | 3 | 150 |
| Material | 50 | 3 | 150 |
| Total | 157 | 3 | 471 |

Diversity and the remaining dimensions are outside this experiment. Report the
three physical scores and their arithmetic mean; this is not the full
18-dimension VBench-2.0 Total Score.

## Generation

Use the original English prompts, GPT-6.2-Sol, the main Vision-Agent interface,
1280×720 RGB, 24 FPS, 120 frames and no audio. VBench permits model-specific
resolution, duration and FPS; these settings preserve PixelWorld's five-second
main configuration. There is no conditioning image for this T2V task.

Every sample is a fresh independent agent session with its own case/attempt,
code, candidates, reported tokens and delivery hashes. Native API random seeds
are unavailable: retain the independent session identifiers and sample indices,
and do not invent a replayable model seed. Never copy one video into three
filenames. The ordinary budget is 1M reported output tokens per real attempt;
valid outputs are retained and compatible successes are reused.

The generation program directly computes RGB. Image/video generators, learned
renderers and physics engines are excluded. Native subscription continuation
and TRAEX records retain their respective CLI/provider provenance.

## Official physical evaluation

The selected source functions are `compute_mechanics`, `compute_thermotics` and
`compute_material`. Keep the original full-info metadata and VQA questions
outside generation workspaces.

- Judge: `lmms-lab/LLaVA-Video-7B-Qwen2`, frozen model revision
  `013210b3aff822f1558b166d39c1046dd109520f`.
- Preserve the upstream Qwen conversation template and video preprocessing:
  64 uniformly sampled frames with `force_sample=True`.
- Preserve bfloat16 inputs, `do_sample=False`, `temperature=0` and
  `max_new_tokens=4096`.
- Preserve the original yes/no parsing, eligibility gate and aggregation.
  Upstream `-1` means excluded by its validity gate. Report generated, valid,
  excluded and physically correct counts separately. A zero valid denominator
  is unscorable and must not be replaced with a fabricated zero or perfect score.
- Use `vbench_standard`, all three samples and the upstream filenames
  `prompt[:180]-0.mp4`, `prompt[:180]-1.mp4`, `prompt[:180]-2.mp4`, grouped by
  dimension. Export from the accepted RGB, preserving the recorded frame/FPS
  contract; missing samples remain missing.

```bash
cd "$VBENCH2_SOURCE"
VBENCH2_CACHE_DIR="$CHECKPOINT_ROOT" CUDA_VISIBLE_DEVICES="$GPU_SLOT" \
  "$EVALUATOR_PYTHON" evaluate.py \
  --dimension Mechanics --mode vbench_standard --load_ckpt_from_local True \
  --videos_path "$SUBMISSION_ROOT/Mechanics" \
  --output_path "$EVALUATION_ROOT/Mechanics"
```

Repeat for Thermotics and Material. Report each upstream score multiplied by
100. Compute the mean only after all three complete, finite dimension scores
are available. Retain the per-video results and model/source hashes.

This evaluator uses the original LLaVA checkpoint. The GPT-6.1-Sol judge
adaptations used by RBench and PhyGenBench are separate protocols and do not
replace this VBench evaluation. Video-Coder's reported values are cited
references; a comparable local score requires the complete official input and
evaluation protocol above. Score files and submission media belong on HF,
not in the code repository.

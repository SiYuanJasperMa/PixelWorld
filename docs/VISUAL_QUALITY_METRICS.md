# Visual quality beyond a VLM judge

The existing appearance rubric and population FVD answer different questions.
Additional measurements must be selected for their definition, not for a desired
model ordering. No metric below requires a generated clip to have a paired target.

| Metric | Input and reference | What it measures | Direction | Recommended use |
|---|---|---|---|---|
| NIQE | Generated frames; fixed natural-image statistical model | Deviation of local normalized luminance statistics from natural-image statistics | Lower | Classical image diagnostic, averaged per video |
| BRISQUE | Generated frames; distortion-trained regression model | Spatial image distortion and perceptual degradation | Lower | Alternative to NIQE; substantially overlapping evidence |
| DOVER | Generated video; pretrained quality evaluator | Separate technical and aesthetic video quality predictions | Higher | Primary non-VLM video-quality supplement |
| MUSIQ | Generated frames; pretrained image-quality evaluator | General perceptual image quality | Higher | Existing official WorldArena2 imaging-quality component |
| FVD | Generated population and an unpaired reference-video population | Distance between I3D feature distributions | Lower | Retain existing distribution-quality evidence |

NIQE is the most direct classical addition. DOVER adds temporal video evidence.
DOVER is learned and is not a VLM. NIQE is not a temporal measure; BRISQUE is
not specifically a photorealism detector. Clean CGI, low-motion clips, and plain
backgrounds can confound these measurements. Do not substitute one of them for
the photographic-realism rubric or claim that technical quality establishes
physical correctness.

## Proposed comparison

Use NIQE and DOVER as separate columns, not a composite score. Use one fixed
sampling/preprocessing rule for every model, retain per-video values and model
versions, and report invalid frames explicitly. Select no samples based on their
score. If frame sampling is required, freeze the indices before measuring and
label the resulting frame-averaged diagnostic. DOVER uses its official spatial
and temporal views rather than a hand-picked image grid. The proposed extension
is not a completed full-cohort evaluation.

For PCVE, the same no-edit source cohort can contextualize a change in perceived
quality; do not interpret a source-relative quality change as edit accuracy.
PSNR, SSIM and paired LPIPS are not added to this unpaired quality analysis.

## WorldArena2 local component release

WorldArena2 retains its own original per-frame MUSIQ and LAION aesthetic
implementations. Local component scores, sampling, checkpoint identities and
per-video evidence are released independently of the full EWMScore. No absent
component is imputed. Generated videos are not rerun to fill an evaluation gap.

## Sources

- NIQE: [Making a Completely Blind Image Quality Analyzer](https://live.ece.utexas.edu/research/Quality/niqe.html).
- BRISQUE: [No-Reference Image Quality Assessment in the Spatial Domain](https://live.ece.utexas.edu/research/Quality/BRISQUE_release.zip).
- DOVER: [official code and weights](https://github.com/VQAssessment/DOVER), ICCV 2023.
- [WorldArena2 official evaluator](https://github.com/WorldArena2/WorldArena-2.0).

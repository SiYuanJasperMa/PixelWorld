# Supplementary physical benchmarks

The [supplementary dashboard](https://huggingfriends-pixelworld-dashboard.static.hf.space/supplementary_results.html)
tracks GPT-6.2-Sol on WorldArena2 visual Track 1 and PhyGround. It reads
`metadata/supplementary_results.json` from `HuggingFriends/PixelWorld` every
60 seconds. Generation, verified exports, video upload and trace upload have
separate counters.

## WorldArena2

The scope is the official 1,000 episodes, with the permitted first image and
instruction. The recorded output contract uses 640 × 480 RGB frames at 24 FPS;
each episode obeys its official frame cap. Successful and active generations
are retained during recovery.

The evaluation source is pinned to
`5978ce5c81e55b8c8358f4f5966a13ce385ff155`; the input dataset revision is
`af1ac34d3881f84096345542c631fbb1b9540d50`. Original Qwen3-VL component scores
are distinct from the full EWMScore. Full reporting requires the correct
1,000-episode ground-truth set, all 15 components and the original motion caps.
The input archive and a smaller gallery do not supply that complete reference
set.

## Local WorldArena2 components

The existing submission repository is
[PixelWorld Track 1 submission](https://huggingface.co/datasets/HuggingFriends/pixelworld-gpt62sol_20261130_Track1_Submission).
Its `local_metrics/` folder contains all 1,000 original Qwen3-VL component
ratings and reasons, with an independently verified summary. Reference-free
MUSIQ imaging quality and LAION aesthetic quality are evaluated with the pinned
official implementations and published under `local_metrics/reference_free_core/`
once all cases pass identity and coverage checks. These component releases are
not the complete EWMScore; missing official reference-dependent components stay
unreported.

## RoboJudge

The new GPT-6.2-Sol experiment uses the frozen shared-50 input list, standard
720p/24 FPS Vision-Agent contract, high reasoning setting, and the retained
original task text. A validated first case gates the matrix. Every retained
attempt stays in the owner-side archive; recovery stops at the first accepted
delivery and never selects by a physical score.

An evaluation watcher waits for all 50 accepted outputs and then uses the pinned
original RoboJudge-9B checkpoint and inference code. Shared-50 scores are labeled
as that subset and must not be represented as the complete official benchmark.
The new cohort replaces the older GPT-6.1-Sol cohort for the intended additional
comparison once grading is complete; original results remain preserved.

## MiniMax supplementary references

All three supplementary comparisons reserve a MiniMax row. A reference must
retain its exact video-model identity, source, cohort size and judge. Existing
RoboJudge MiniMax results must be linked to their original evidence before use.
The PhyGround MiniMax reference is an owner-confirmed external collaborator evaluation, recorded in the PhyGround submission repository.
A WorldArena2 MiniMax row remains empty until an official result or an admitted
locally evaluated video cohort is available. Do not relabel Hailuo as H3 or infer
an unreported component from a total score.

## PhyGround

The scope is all 250 official prompts. The released PhyJudge 9B adapter is
merged into Qwen3.5-9B with the original merge script. The original scorer uses
`subq+human.yaml` and `--no-thinking`; its native sharding and skip flags allow
independent GPU shards and reuse of a verified smoke result.

Protocol identities:

- Evaluator: `339927784dac4f66bb19f11f0c5ddbcdd4b6e0a7`.
- Dataset: `daafe35165db3c3f6832d92039c9ae8d6808274a`.
- Base model: `c202236235762e1c871ad0ccb60c8ee5ba337b9a`.
- Released adapter: `101fa026da883a3f31d450909887665145412134`.

A successful process exit or a nonempty JSON object does not certify grading.
Admission checks the exact video count, unique video identities, prompt/law
joins, valid general scores and complete physical-law records. The physical
micro-average gives each scored law equal weight; general dimensions remain
separate. Published human scores and automatic PhyJudge scores retain their
judge labels.

## Public artifacts

The dataset stores results under
`supplementary/<benchmark>/gpt62-sol/{videos,code,traces,evaluation}/`.
The manifest enables links only after the corresponding asset upload is
acknowledged. Public traces use the established sanitized trace format;
credentials, private locations, reference videos and masks stay outside the
public delivery. Owner-side original records remain preserved separately.

## Additional visual-quality measurements

See [metric definitions and recommendations](VISUAL_QUALITY_METRICS.md).

## Local aggregation coverage

Five original WorldArena2 components are complete: Image Quality, Aesthetic
Quality, Interaction Quality, Perspectivity and Instruction Following.
`local_metrics/local5_average/` publishes a clearly named Local-5 Avg, not the
full EWMScore. Normalize original VLM ratings by five, MUSIQ by one hundred and
LAION aesthetic predictions by ten. Average exactly these five values per
video, then average equally over all one thousand videos.

Six further components require no external future reference: Dynamic Degree,
Flow Score, Motion Smoothness, Subject Consistency, Background Consistency and
Photometric Consistency. They are not included until their original scoring and
normalization are completed. JEPA Similarity, Trajectory Accuracy, Depth
Accuracy and Semantic Alignment require the matched official references.
Neither absent values nor a prompt substituted for a GT caption enter an average.

## Complete locally computable WorldArena2 scope

The requested local evaluation covers all eleven reference-free components.
The earlier Local-5 release is retained as a historical subset. Six remaining
official metrics are being completed with the original checkpoints and formulas.
Live per-component coverage and the fixed aggregation contract are at
[Local-11 results](https://huggingface.co/datasets/HuggingFriends/pixelworld-gpt62sol_20261130_Track1_Submission/tree/main/local_metrics/local11_average).

Local-11 Avg uses original normalization for each component, an equal mean over
exactly eleven components per video, then an equal mean over all one thousand
videos. Release requires complete unique identities for every component. Missing
values cannot change the denominator. This remains a named subset result rather
than the full fifteen-component EWMScore.

RoboJudge supplementary generation uses the retained native Codex GPT-6.2-Sol
subscription profile for future dispatch; an already executing TRAEX case is
preserved. Every attempt retains its actual route and execution provenance.

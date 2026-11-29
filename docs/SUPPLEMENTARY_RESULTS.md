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

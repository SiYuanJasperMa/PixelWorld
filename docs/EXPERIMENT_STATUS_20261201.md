# Experiment closeout status: December 1

Read this correction before using pending cells in older writing ZIPs. The
latest score files and per-case evidence are in the
[live additional results](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-additional-20261130).
Generation, physical evaluation, appearance evaluation, distribution FVD and
asset publication are separate stages.

## Collaborator correction

**Kimi K3 PCVE generation failed**, confirmed by the experiment owner on
December 1. No accepted PCVE outputs were delivered. Its physical, appearance
and FVD scores are unmeasured. Mark the generation outcome as failed and leave
metric values blank; do not assign zero or keep the cohort awaiting delivery.
This confirmation does not establish a count or cause of individual failed
attempts. Preserve supplied failure records without inventing missing ones.

Qwen4's complete four-benchmark delivery was accepted. Physics-IQ, RBench,
PhyGenBench, appearance and distribution FVD are complete. Its PCVE official
physical evaluation stopped during dependency verification because fontTools
was missing. It does not yet have a complete official PCVE score. The recovered
dependency is installed separately; original evaluator and dataset pins remain
unchanged.

## Remaining computation

| Cohort | Generation | Physical evaluation | Quality evaluation |
|---|---|---|---|
| Gemini Hydrogen, four main benchmarks | Full continuation running on the CPU worker | Full-cohort physical scores remain to be completed as accepted outputs arrive | Full-cohort appearance/FVD remain to be completed |
| Qwen4 | Complete | PCVE remains; other three complete | Appearance and all four FVD cohorts complete |
| Kimi K3 | Three delivered benchmarks complete; PCVE failed | Three delivered benchmarks complete; PCVE unmeasured | Delivered-cohort appearance/FVD complete; PCVE unmeasured |
| GPT-6.0-Astra | Four main benchmarks complete | PCVE remains; other three complete | Appearance complete; distribution FVD has one of four cohorts complete |
| GPT-6.2-Sol Medium/Xhigh Physics-IQ | Both complete | Both complete | Appearance complete; both distribution FVD cohorts remain |
| GPT-6.2-Sol VBench2 physical subset | Complete | All three official dimensions complete | No extra appearance/FVD matrix assigned |

The additional FVD tail has five remaining cohorts: Astra RBench, PhyGenBench
and PCVE, plus both reasoning profiles. The cached RGB stage contained an empty
derived array; recovery reconstructs it from accepted RGB and does not rerun
generation or change temporal sampling, crops, weights or reference pools.

The retained core-model main and regular Text/resolution/FPS/thinking generation
and physical score matrices are complete. Refresh the per-case writing index
after subsequent grading/publication; an older index may lag complete aggregate
reports. Missing indexed appearance links are not proof that the corresponding
aggregate evaluation was never run. Retired harness, GLM and discarded generation
routes are not active closeout tasks.

## External and publication stages

- WorldArena2 generation and the released three-VLM components are complete;
  official full EWMScore awaits the organizer submission follow-up. Do not label
  the three component average as EWMScore.
- PhyGround original official grading and submission package are complete.
- Additional trace/video publication and writing-index refresh continue
  independently of evaluation. Check the
  [asset inventory](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/pixelworld-additional-20261130/records/inventory.json)
  before citing a new media/trace URL.
- Gemini's current generation counts and subscription quota are in its
  [full-continuation progress](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/pixelworld-gemini-full-20261201/progress.json).

The frozen writing ZIP remains reproducible. This dated status note overrides
its old pending/delivery wording; original scores and record hashes are retained.

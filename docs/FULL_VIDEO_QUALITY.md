# Full video quality results

Open the [live per-cohort quality page](https://huggingfriends-pixelworld-dashboard.static.hf.space/quality_full.html) or the [HF full release](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/musiq_jedi_full_20261203). The current scope is 18,321 accepted video records in 117 cohorts across Physics-IQ, RBench Common Manipulation, PhyGenBench and PCVE: main models and local MiniMax, PCVE sources, and retained Text, resolution, FPS and thinking analysis. Separately stored GPT-6.2-Sol Medium/Xhigh cohorts are included. Kimi PCVE is owner-confirmed failed and unmeasured.

## Progress and completion

`latest.json` contains current progress and completed metric summaries. `progress.json` records expected and completed video counts per benchmark/model/condition, plus reference-feature coverage. Check `manifest_final` and `complete`; an earlier JEDi Physics-IQ pilot and incomplete cohorts do not establish full completion. The page reads HF every 60 seconds. Score publishing retries upload bytes only. Generation successes are never rerun for quality scoring.

## Protocol

- **MUSIQ-SPAQ, higher is better:** original checkpoint and pyiqa preprocessing; eight uniformly sampled frames including endpoints at native RGB size; equal frame mean, then equal video mean per cohort. This is no-reference frame quality, distinct from photographic-realism judging.
- **JEDi, lower is better:** original V-JEPA ViT-H16 encoder with the SSV2 attentive pooler; 16 uniformly sampled frames, resize the short edge to 224 and center crop to 224, original normalization, 1,280-dimensional features. The original biased homogeneous degree-2 polynomial MMD is multiplied by 100: `K(x,y)=(dot(x,y)/1280)^2`, `MMD=mean(K(X,X))+mean(K(Y,Y))-2*mean(K(X,Y))`. This is an unpaired distribution distance. JEDi does not use the Gaussian Frechet formula of FVD.
- **Reference populations:** official Physics-IQ take1, 198 videos; PCVE unedited source videos with 129 case weights; frozen WISA 2,048 videos for PhyGenBench; frozen RoVid-X 2,048 videos for RBench. Compare models within the same benchmark, extractor and reference population. Repeated PCVE sources keep their case weights.
- No missing frames, failed decodes or unmeasured cohorts are filled with zero. Full scores require every frozen expected source and reference feature.

Exact hashes and sampling are published in `PROTOCOL.json`. These supplementary quality metrics do not change official physical evaluation or the GPT-6.1-Sol adapted physical/appearance protocols described in the [runbook](EXPERIMENT_RUNBOOK.md).

## Full artifacts after completion

The full HF release publishes `musiq_summary.json`, `jedi_summary.json`, cohort CSVs, per-video `musiq_case_scores.jsonl`, and source/reference `*_bindings.jsonl`. Every join preserves benchmark, model, condition, case, source identity and media contract. `jedi_features.npz` stores deduplicated original features keyed by those bindings; JEDi itself is a cohort score rather than a scalar per-case score. Preview-based collaborator exports retain that provenance. No private filesystem paths or credentials are published.

Read `latest.json` before claiming the final artifact list exists. During execution the same release contains current coverage and protocol; completed summaries are added after verification.

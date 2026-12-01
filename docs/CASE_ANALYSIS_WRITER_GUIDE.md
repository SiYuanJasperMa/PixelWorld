# Per-case scores and figure assets

Download the [case-analysis dataset](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-case-analysis-20261201)
or its [ZIP](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/pixelworld-case-analysis-20261201/case_analysis_bundle.zip).
Start with `README.md`, `case_scores.csv` and `coverage.json`.

This index covers the retained coding-model main cohorts and their Text,
resolution, FPS and thinking profiles, plus available collaborator/native
additions. It is not limited to Claude or the two GPT-6.2 models. Fable demos
and historical artifacts without a primary-run link are separately labeled.

## Files for writers

| File / directory | Use |
|---|---|
| `case_scores.csv` / `case_scores.jsonl` | Join by benchmark, model, condition and case ID; inspect physical score, photographic rating, token counts, cost references and artifact URLs |
| `per_model/` | Smaller tables organized by model and condition |
| `coverage.json` | Actual score/asset coverage and unresolved source gaps; empty scores are never zero |
| `raw/` | Original per-case categories, stage grades, visible-evidence reasons and numeric metric components; private paths/credentials redacted |
| `cohort_fvd.csv` | Reference-distribution FVD; a cohort metric with no valid individual-video FVD |
| `examples/` | An actually generated three-model comparison, PNG/PDF and source receipt |
| `render_case_panels.py` | Download existing previews and render comparison figures without any generation/judge calls |

Physics-IQ expands the official scenario table into the exact scenario/view
cases, using the original Verified arithmetic and preserving view identifiers.
Exported per-case means are checked against the recorded cohort score. PCVE
joins the official `global_id`; scene-local edit IDs alone are not unique.
RBench retains its GPT-branch score and categories. PhyGenBench retains the
approved three-stage GPT61 MCQ scores. See
[the experiment runbook](EXPERIMENT_RUNBOOK.md) for protocol details.

## Build a qualitative comparison

From the extracted `case_analysis` directory:

```bash
python render_case_panels.py --index case_scores.csv \
  --benchmark rbench --case 0001 \
  --models claude-opus-5-5 gpt62-sol gpt62-astra-native \
  --output figures/rbench_0001
```

Use `--condition physics_iq_text` (or another indexed condition) for an analysis
profile. Add `--times 0 2.5 4.9` to choose timestamps; the actual decoded frame
indices are saved in `.sources.json`. The output includes PNG and PDF. Existing
previews are lossy; their precision is distinct from the original-RGB scoring
contract. Dependencies are OpenCV and Matplotlib.

Source tool:
[tools/render_case_panels.py](../tools/render_case_panels.py).

For a physical-quality/appearance contrast, filter within a single benchmark
and setting for high physical score and low photographic score. For a model
comparison, keep the same case and input contract. Use raw grading evidence
and trace/code links to explain the outcome. Do not select a newly generated
reroll, interpret FVD as a per-video score, or combine different benchmark
scales into an unqualified average.

Check `photographic_trials`, `photographic_complete`, `record_role` and the
score source. A partial rating or an unlinked artifact is not a full-cohort
result. A prospective URL is not proof that upload completed; inspect the
live [publication inventory](https://huggingface.co/datasets/HuggingFriends/PixelWorld/resolve/main/paper_writing/pixelworld-additional-20261130/records/inventory.json)
when using newly published videos/traces.

For aggregate tables and costs, use
[the writing handoff](PAPER_WRITER_HANDOFF.md) and
[the December 1 update](RESULTS_UPDATE_20261201.md).

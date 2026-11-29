# Import collaborator results

Keep the original export, its manifest and all retained attempt/session records.
Admit a video by its declared final RGB/tensor hash, case identity, prompt and
media contract. Record the source model, reasoning profile and native harness
version. A collaborator export does not require a fabricated local Codex run.

For pixel metrics, prefer the retained lossless RGB tensor. When an export only
provides a compressed native-size preview, record that evaluation input explicitly
and label the resulting cohort. Do not describe that import as recovered lossless
RGB. Keep native-session coverage and raw-transport coverage separate.

## Progress and full-scope scores

The main publisher optionally reads
`$NIGHTLY_ROOT/collaborator_main_status.json`. Its schema is
`pixelworld-collaborator-main-v1`. It contains a `models` object; each model has
a display `label`, an `admission_manifest_sha256`, and `benchmarks` entries.
Each entry supplies `provided`, `complete`, `scored`, `score`,
`reasoning_effort`, `last_delivery_utc`, and `score_provenance`.

`tools.collaborator_main_status.project` admits only a finite full-scope score
with the current evaluator provenance. An unfinished or missing benchmark keeps
`score: null`. An unprovided benchmark is labeled separately from model failure.
Retained failed sessions do not establish failure on cases that were never run.

| Benchmark | Cases | Public units | Required provenance |
|---|---:|---|---|
| Physics-IQ | 198 | Percent, 0–100 | Official source/dataset pins; explicit fraction-to-percent conversion |
| RBench Common Manipulation | 50 | Normalized GPT-branch score, 0–1 | Current GPT-6.1-Sol official-branch protocol |
| PhyGenBench | 160 | Current MCQ score, 0–1 | `phygen-gpt61-sol-three-stage-mcq-v1`, GPT-6.1-Sol |
| PCVE | 129 | Official floored PES, -1–1 | Official source/dataset pins; 129 numeric physical measurements |

Physics-IQ's upstream `final_score_view` is a **fraction**. Public main-table
scores multiply it by 100. The provenance must include `score_unit: "percent"`
and `raw_verified_score_fraction`; the projection checks their exact relationship.

Preserve distinct profiles. Choose a displayed profile from a declared policy,
such as the highest supplied reasoning effort, rather than from its measured
benchmark score. Record the selected profile and retain the others for analysis.

## Public files

The main table links imported cohorts to `collaborator_results.html`. This page
reads `metadata/collaborator_results.json` from the canonical HF dataset and
refreshes every minute. Its per-case index contains model/profile, benchmark,
case, media specification, hashes, reported usage, and public video/detail/trace
links. A video becomes playable only after its upload acknowledgment.

Use a separate namespace for collaborator data, for example
`<collaborator>/accepted/<benchmark>/<model>/videos/<case>.mp4` and the original
sanitized `live/` trace paths. Keep private absolute paths, credentials, licensed
standalone input files, references and masks out of these public records.

The public export accompanies the private, organized source archive. Preserve
original input/output text and available request usage there; document missing
native events or transport bodies rather than reconstructing them.

# Image results and live progress

[Open the image dashboard](https://huggingfriends-pixelworld-dashboard.static.hf.space/image_benchmarks.html)
· [Machine-readable progress](https://huggingface.co/datasets/HuggingFriends/PixelWorld/blob/main/live/image_benchmarks_progress.json)
· [Run the two image benchmarks](RUN_IMAGE_BENCHMARKS.md)
· [Gemini and Astra collaborator guide from zero](RUN_GEMINI_NEON_HYDROGEN_MAIN_FROM_ZERO.md)

The main image scope is **PhyEditBench TypeE (238 cases)** and **OmniPhys validation (274 cases)**. The page lists every registered model. A collaborator row marked “等待合作者交付” is a planned delivery, not a locally running job. Historical smoke outputs remain separately accessible through the page navigation.

Current local full runs use TRAEX through the established Codex harness: GPT-6.2-Sol, GPT-6.1-Sol, GPT-5.6-Sol/Terra/Luna, and DeepSeek-V4.1-Flash. Subscription Astra and Gemini runs are collaborator assignments. Exact provider and harness provenance must be retained per run.

## What the counts mean

- **完成 / 总数** records generated deliveries in the frozen benchmark scope. Imported originals can be marked delivered before physical scoring.
- **运行** and **待生成** describe the registered generation controllers. They are independent of uploading and scoring.
- **未交付 / 待核验** retains unsuccessful or unverified outcomes. It must not silently become a successful output or a confirmed model failure.
- **图片已同步** counts original images with a published browser binding.
- **已交付原图 · 评分待进行** describes an imported image. It does not imply a physical score or verification of a complete native trajectory.

The page fetches HF progress every 30 seconds. Each case links to its original-size image and, where supplied, its code, case record and trace. Missing token or runtime values are displayed as missing, not as zero.

## Storage in the public dataset

All links below belong to [HuggingFriends/PixelWorld](https://huggingface.co/datasets/HuggingFriends/PixelWorld):

| Content | Dataset path |
|---|---|
| Unified image progress | `live/image_benchmarks_progress.json` |
| Current locally generated images, code and public traces | `data/image_main_20261203/<benchmark>/<model>/<case>/` |
| Claude PhyEditBench original images | `live/phyeditbench_typeE_claude-opus-5-5/official_eval_layout/claude-opus-5-5/` |
| Claude PhyEditBench case records and traces | `live/phyeditbench_typeE_claude-opus-5-5/claude-opus-5-5/vision-agent/` |
| Claude OmniPhys validation original images | `live/omniphys_valid_claude-opus-5-5/official_eval_layout/claude-opus-5-5/` |

The Claude intake contains all 238 TypeE originals with 238 case records and 238 trace archives, and all 274 validation originals. The validation delivery currently has a diagnostic-question list but **no per-case token/session records in that prefix**. Do not substitute older OmniPhys test traces for validation traces. The import freezes a dataset revision and matches official category/id or query filename to each local case; subsequent local image verification records the original checksum and dimensions.

Official scoring consumes the original-size images in the pinned official layout. Browser thumbnails are for display. Generation, physical evaluation, downloadable originals and complete token/trajectory coverage are separate claims.

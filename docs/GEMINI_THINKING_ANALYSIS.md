# Gemini Hydrogen thinking analysis and automatic publication

The owner authorized additional thinking analysis when subscription quota is
available after the four main Gemini cohorts finish. High reuses the main
Physics-IQ cohort. Low, Medium and Xhigh each use the same frozen 198 Physics-IQ
cases, Vision-Agent, 720p, 24 FPS, five seconds, direct RGB generation and the
standard per-attempt output-token budget. No new High generation is needed.

| Profile | Native model ID | Additional cases |
|---|---|---:|
| Low | `gemini-4-hydrogen-low` | 198 |
| Medium | `gemini-4-hydrogen-medium` | 198 |
| High | `gemini-4-hydrogen-high` | Reused main cohort |
| Xhigh | `gemini-4-hydrogen-xhigh` | 198 |

All four IDs were present in the pinned Antigravity model catalogue. The
execution route, client version, inputs, pixel-output contract and evaluator
pins are preserved. The logical family key follows the retained High cohort;
the actual native model ID and reasoning effort are saved for each profile.
Do not infer a profile's effort from that family key alone.

Each new profile first needs one valid delivery before its remaining cases are
dispatched. The controller starts after main generation finishes and a fresh
native quota reading confirms spare quota. It reserves capacity for in-flight
work, waits for quota reset when needed, and leaves accepted outputs unchanged.
Generation runs on the CPU worker; private state and all new outputs use the
owner-selected writable storage. Locations are in the private operational map,
not this repository.

Official Physics-IQ evaluation watches each full cohort independently. Scores
remain separate by thinking profile. Subscription quota history, reported
input/output/cache tokens and estimated API-equivalent cost are distinct data.

Accepted videos and observable traces are published automatically in bounded
HF commits, using the normal live catalogue and sample viewer. Upload retries
do not invoke the generator. The publisher carries task input assets, source
hashes, token counters, code/tool history and a playable preview; original
lossless RGB and private wire records remain in the project archive.

- [Main progress and publication inventory](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-gemini-full-20261201).
- [Thinking progress](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/pixelworld-gemini-thinking-20261201).
- [Main sample viewer](https://huggingfriends-pixelworld-dashboard.static.hf.space/videos.html?benchmark=physics_iq&model=gemini-4-hydrogen-high).

Use the published asset inventory and pinned revisions to distinguish uploaded
records from pending assets. Generation completion is separate from grading,
preview export and HF publication. No successful video is regenerated to retry
an upload or to select a better score.

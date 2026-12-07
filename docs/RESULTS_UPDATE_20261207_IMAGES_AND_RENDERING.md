# Image benchmark tables and full Physics-IQ rendering references

The image extension now has two independently captioned tables, using the same table style as the video benchmarks. `tables/omniphys_main.tex` reports prompt-level VQA and Joint; `tables/phyedit_main.tex` reports the four official rubric dimensions and weighted overall. Both retain the GPT-6.1-Sol main judge. Evaluation details and accepted-subset coverage remain explicit. The image extension follows video ablation and visual analysis, before the embodied section.

Published result packages:

- [Separate image table data and LaTeX](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/image_benchmarks_separate_20261207)
- [Audited full198 rendering references and case metrics](https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/main/paper_writing/physics_iq_rendering_controls_full198_20261207)

The latter package covers all official take1 views for the GPT-6.2-Sol + Blender, Blender + MiniMax H3 PE, and MiniMax H3 official PE reference pipelines. Video hashes, all case/view identities, and official aggregation were independently checked. The primary native Physics-IQ metric is `final_score_view`. The original full198 and center66 summary is retained. The complete video/PE ZIP is uploading separately.

An independent GPT-6.2-Sol High cohort is regenerating all OmniPhys validation images through the established Code2RGB harness and TRAEX route on formal Merlin CPU workers. Its official-format GPT61 VQA/Joint evaluation starts after generation completion; images, traces and original results remain distinct. The existing Qwen72B judge comparison continues on the original accepted image cohorts.

Additional reference quality evaluations use the same frozen Physics-IQ reference distribution and existing MUSIQ-SPAQ, CLIP-IQA+, original JEDi and I3D FVD protocols. Photographic ratings use GPT-6.1-Sol, the unchanged appearance-only rubric, and both blind clip orders. First-frame CLIP/SSIM/PSNR in the raw baseline summary are reference-fidelity diagnostics, not substitutes for these quality metrics.

A bounded Pillow runtime-directory discovery command was incorrectly classified as an outside path. The audit fix exempts that exact read-only interpreter-library listing while retaining blocks on unrelated traversal, file reads and shell injection. Closed valid deliveries can be recovered with the existing audit-revalidation tool, preserving code/pixels and the original audit record.

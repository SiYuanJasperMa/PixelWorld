"""Immutable per-task media contracts; no generation or judge policy."""
from __future__ import annotations

import json
from pathlib import Path

DEFAULT_MEDIA = {"task_type": "i2v", "width": 256, "height": 144,
                 "frames": 20, "fps": 4.0, "audio": None}


def contract(source: Path) -> dict:
    path = source / "task_spec.json" if source.is_dir() else source
    raw = json.loads(path.read_text()) if path.is_file() else {}
    result = DEFAULT_MEDIA | raw
    allowed = set(DEFAULT_MEDIA) | {"benchmark", "turn", "action", "visual_target", "conditioning_resize_filter"}
    if set(raw) - allowed:
        raise ValueError(f"Unsupported task fields: {set(raw) - allowed}")
    if result["task_type"] not in ("i2v", "v2v", "t2v", "video_edit", "image_edit", "t2i"):
        raise ValueError("task_type must be i2v, v2v, t2v, video_edit, image_edit or t2i")
    if result["task_type"] in ("image_edit", "t2i") and result["frames"] != 1:
        raise ValueError("image tasks produce exactly one output frame")
    if 'visual_target' in raw and (raw['visual_target'] != 'photoreal' or result['task_type'] not in ('t2v', 'i2v')):
        raise ValueError('visual_target=photoreal is an opt-in target for separately versioned T2V/I2V runs')
    if 'conditioning_resize_filter' in raw and (raw['conditioning_resize_filter'] != 'lanczos'
                                               or result['task_type'] != 'i2v'):
        raise ValueError('conditioning_resize_filter=lanczos is an I2V output-only scaling option')
    for key in ("width", "height", "frames"):
        value = result[key]
        if not isinstance(value, int) or isinstance(value, bool) or value < 1:
            raise ValueError(f"{key} must be a positive integer")
    if not 0 < float(result["fps"]) <= 240:
        raise ValueError("fps must be positive and <=240")
    audio = result["audio"]
    if audio is not None:
        if set(audio) != {"sample_rate", "channels"} or audio["channels"] not in (1, 2):
            raise ValueError("audio needs sample_rate and 1 or 2 channels")
        if not isinstance(audio["sample_rate"], int) or not 8000 <= audio["sample_rate"] <= 192000:
            raise ValueError("Invalid audio sample rate")
    return result


def conditioning_image(path: Path, spec: dict):
    """Canonical output frame zero, while retaining the original input image."""
    from PIL import Image
    with Image.open(path) as source:
        image = source.convert('RGB')
    if spec.get('conditioning_resize_filter') == 'lanczos':
        image = image.resize((spec['width'], spec['height']), Image.Resampling.LANCZOS)
    return image


def task_rules(spec: dict) -> str:
    w, h, n, fps = (spec[k] for k in ("width", "height", "frames", "fps"))
    inputs = "`first_frame.png`, `prompt.txt` and `task_spec.json`" if spec["task_type"] == "i2v" else "`prompt.txt` and `task_spec.json`"
    first = " Frame 00 must be pixel-identical to `first_frame.png`." if spec["task_type"] == "i2v" else " Generate all frames from the text."
    if spec.get('conditioning_resize_filter') == 'lanczos':
        first = (' Frame 00 must equal `first_frame.png` converted to RGB and resized to the output '
                 'canvas with PIL Image.Resampling.LANCZOS. Keep the supplied input image unchanged.')
    if spec['task_type']=='v2v':
        inputs='`conditioning.mp4`, `conditioning_frames/`, `conditioning_info.json`, `conditioning_inspection.png`, `first_frame.png`, `prompt.txt` and `task_spec.json`'
        first=' Generate only the future continuation after the conditioning clip, without including the historical segment. `first_frame.png` is the last historical frame for reference; output frame 00 is a future prediction, not a required copy.'
    if spec['task_type']=='video_edit':
        inputs='`source_video.mp4`, `source_pixels.npz`, `source_info.json`, `source_inspection.png`, `first_frame.png`, `prompt.txt` and `task_spec.json`'
        first=' Edit the supplied video over its full duration according to the instruction; preserve content and motion that the instruction does not ask to change. Output frame 00 is an edited frame, not a required copy of the original. `source_pixels.npz` contains sampled uint8 RGB frames in time-height-width-channel order.'
        if spec.get('benchmark')=='pcve-rigidbench-v1':
            first=' Produce the complete counterfactual video. Preserve the factual history before the physical intervention, then depict its consequences for motion and interactions, including other affected objects. Keep unaffected appearance consistent. The instruction counts original source frames from 1: frame 1 is time 0. `source_info.json` gives the execution time on that timeline. `source_pixels.npz` contains uint8 RGB frames in time-height-width-channel order. This is an edit of the source timeline, not an appended future continuation.'
    if spec['task_type'] == 't2i':
        return f"""# PixelWorld text-to-image contract v1

- Use only `prompt.txt` and `task_spec.json`. There is no input image. Work inside this workspace. No network, other cases, reference images, scores, memory, external AI models, learned weights, external simulation/rendering engines, or subagents.
- Produce exactly one RGB image at {w}×{h} that depicts the scene described in `prompt.txt`, following real-world physics.
- The output is a single frame, so save it as an array of shape (1, {h}, {w}, 3).
- You must create `generate.py`, run it, and call `artifact_io.save(frames, case_dir)` at least once before finishing. Finish only after the required output artifacts exist. Keep `generate.py` runnable so it regenerates the submitted image.
- Local Python/numpy/PIL, mathematical geometry and lighting are allowed.
- Construct the image directly in image/pixel space. Do not build a separate 3D scene/world model or physics simulation and render it into the image.
- If you revise the image, save each revised candidate before continuing. Avoid repeated revision without a clear expected improvement; aim for high-quality output while considering efficiency.
"""
    if spec['task_type'] == 'image_edit':
        return f"""# PixelWorld image-editing contract v1

- Use only `first_frame.png` (the source image), `prompt.txt` (the editing instruction) and `task_spec.json`. Work inside this workspace. No network, other cases, reference outputs, masks, scores, memory, external AI models, learned weights, external simulation/rendering engines, or subagents.
- Produce exactly one edited RGB image at {w}×{h}: the state of the scene after the instruction, following real-world physics. Preserve everything the instruction does not ask to change (viewpoint, framing, background, lighting).
- The output is a single frame, so save it as an array of shape (1, {h}, {w}, 3).
- You must create `generate.py`, run it, and call `artifact_io.save(frames, case_dir)` at least once before finishing. Finish only after the required output artifacts exist. Keep `generate.py` runnable so it regenerates the submitted image.
- Local Python/numpy/PIL, mathematical geometry, lighting, copying and warping pixels are allowed.
- Edit the source image directly in image/pixel space. Do not build a separate 3D scene/world model or physics simulation and render it into the image.
- If you revise the image, save each revised candidate before continuing. Avoid repeated revision without a clear expected improvement; aim for high-quality output while considering efficiency.
"""
    audio = ""
    if spec["audio"]:
        rate, channels = spec["audio"]["sample_rate"], spec["audio"]["channels"]
        samples = round(n / fps * rate)
        audio = f"\n- Also generate {samples} PCM samples at {rate} Hz, {channels} channel(s), synchronized to the RGB video; pass `audio=` (int16 shape `({samples},{channels})`) to `artifact_io.save`."
    realism = ''
    if spec.get('visual_target') == 'photoreal':
        realism = ('\n- Construct the video directly in image/pixel space. Do not build a separate scene/world model or physics simulation and render it into video.'
                   '\n- Make the entire scene as photorealistic as possible.')
    return f"""# PixelWorld generation contract v2

- Use only {inputs}. Work inside this workspace. No network, other cases, reference continuations, masks, scores, memory, external AI models, learned weights, external simulation/rendering engines, or subagents.
- Generate {n} RGB frames at {w}×{h}, {fps:g} fps, for {n/fps:g} seconds.{first}
- You must create `generate.py`, run it, and call `artifact_io.save(frames, case_dir)` at least once before finishing. Finish only after the required output artifacts exist. Keep `generate.py` runnable so it regenerates the submitted RGB video.{audio}
- Local Python/numpy/PIL, mathematical geometry, motion, lighting, copying and warping pixels are allowed.{realism}
- If you revise the video, save each revised candidate before continuing. Avoid repeated revision without a clear expected improvement; aim for high-quality output while considering efficiency.
"""

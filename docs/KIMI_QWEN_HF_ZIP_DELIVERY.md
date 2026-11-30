# Kimi / Qwen 主实验：完整 ZIP 交付与 HF 上传指南

交付目标：[HuggingFriends/PixelWorld](https://huggingface.co/datasets/HuggingFriends/PixelWorld)。
本指南只要求交付生成结果与完整记录，不要求协作者提供评分 API key 或运行付费 evaluator。
收到 ZIP 后，由 PixelWorld 维护方验收并运行物理评分、GPT-6.1-Sol 真实度和对应 FVD，再登记到 Dashboard。

**必须上传实际数据文件。只有 metadata、文件名、哈希、会话或 MP4 预览，不算完整交付。每个成功 case 必须包含原始无损 RGB。**

## 1. 交付范围

Kimi 和 Qwen 都只跑以下四个主实验，主 track 为 `vision-agent`。不要求 Text、分辨率、FPS、thinking 或不同 harness 的分析实验。

| Benchmark | 每模型目标数量 | 媒体协议 |
| --- | ---: | --- |
| Physics-IQ Verified | 198 | I2V，1280×720，24 FPS，120 帧 / 5 秒 |
| RBench Common Manipulation | 50 | I2V，保持原比例、短边 720，24 FPS，120 帧 / 5 秒 |
| PhyGenBench | 160 | T2V，1280×720，24 FPS，120 帧 / 5 秒 |
| PCVE-RigidBench | 129 | V2V，1280×720，24 FPS，96 帧 / 4 秒；完整 129 条 |
| 合计 | **537** | 每个模型分别统计 |

记录实际 model/API ID、模型版本、harness/CLI 版本、track、原始指令、媒体配置、预算和 attempt。
不要用模型家族名称代替实际版本，也不要修改正式实验已选定的成功 attempt。

可以先交已有结果，不必等所有缺口补齐。清单必须区分成功、失败和未运行；缺失视频不能用空白视频或原图复制填充。
当前已有导出的计数是 Qwen 537 条、Kimi 408 条成功；Kimi 的 PCVE 尚未形成完整 129 条。
已有少量失败 attempt 不代表整个 PCVE benchmark 已运行并失败，实际进度以新的交付清单为准。

## 2. ZIP 组织方式

推荐每模型一个 ZIP；已有 Kimi/Qwen 混合 `export_v1` 也可合并交付，但必须按模型和 benchmark 分别列出覆盖数。
保留现有 `PixelWorld/export_v1` 格式即可，重点是把 `videos/`、完整代码和记录实物补齐。

```text
pixelworld_kimi_qwen_main_YYYYMMDD.zip
└── PixelWorld/export_v1/
    ├── README.md
    ├── bundle_manifest.json
    ├── checksums.sha256
    ├── format.json
    ├── export_summary.json
    ├── benchmark_summary.json
    ├── cases.jsonl
    ├── attempts.jsonl
    ├── selection.json
    ├── missing_records.jsonl
    ├── read_rgb.py
    ├── videos/<suite>/<model>/<track>/<case_attempt>/
    │   ├── meta.json
    │   ├── pixels.npz
    │   ├── preview.mp4
    │   ├── run_manifest.json
    │   └── code/                     # 最终程序及其自定义模块/资源
    ├── inputs/<suite>/<case>/        # agent 实际使用的合法输入
    │   ├── prompt.txt
    │   ├── task_spec.json
    │   └── ...                      # I2V 首帧、V2V 来源视频/帧等
    ├── sessions/<suite>/<model>/<track>/<case_attempt>/
    │   ├── session.jsonl.gz          # 完整原生会话，按原始顺序
    │   ├── usage.jsonl
    │   ├── token_summary.json
    │   ├── code_revisions/           # 已记录的程序修订
    │   └── candidates/              # 已保存的中间候选及其记录
    └── assets/
        ├── images/                  # 输入/工具返回所引用的图像实物
        └── blobs/                   # 会话或代码所依赖的其他数据实物
```

目录层级可以沿用现有 exporter，不要求为示意树重命名所有文件。
`cases.jsonl` 的 `video_directory`、`session_directory` 和所有资产引用必须能从 ZIP 内的 export 根目录解析。
最终 `generate.py` 或等价程序、全部自定义依赖模块必须存在，不能只有聊天里的一段代码。
输入可以按内容哈希去重，但每条输入和每个工具图像引用必须指向包内真实文件。
评测未来视频、评测 mask、答案等不属于 agent 的合法输入，不能混进生成输入目录。

## 3. 每个成功 case 必须保留

1. **无损 RGB**：原生成的 `pixels.npz` 或等价无损帧，并记录 dtype、shape、layout、宽高、帧数、FPS。
   `meta.json` 保留 `pixels_npz_sha256` 和逐帧 RGB 串联后的 `rgb_sha256`；附上正确的解码/校验方法。
   不要从有损 MP4 反解 RGB 后冒充原始张量，也不要修改原哈希来通过校验。
2. **预览视频**：完整 `preview.mp4`，清楚标注它是有损预览。预览不能替代无损数据。
3. **可执行代码**：最终程序、依赖模块、使用的非机密资源，以及已记录的修改历史。
4. **输入与提交身份**：原始指令、实际输入资产、case ID、原 suite、model key/实际 ID、track、attempt、正式选择规则和验证结果。
5. **完整 trace**：原生用户/模型输入输出、工具调用参数、工具 stdout/stderr、返回图像引用、时间和结束状态。
   不要只导出最后一条回答或几个计数；不要把 normalized/events-only 记录标成完整原生会话。

所有已记录的失败 attempt 也要交会话、错误、用量和已存在的代码/候选。
失败时没有最终视频可以如实留空，不需要伪造视频。`turn.completed`、会话关闭或 CLI exit 0 不能单独证明生成成功。
`generation_pass` 只是生成产物验收，不能当作物理 benchmark 分数。

## 4. 输入、输出及 token 记录

每个 attempt 都保留可获得的完整模型输入/输出文本和原始用量记录，包括：

- `input_tokens`、`output_tokens`、`cached_input_tokens`；返回了 reasoning 用量则一并保留。
- request/response ID、调用顺序、时间、工具输出，以及能把调用关联回 case/attempt 的索引。
- 用量属于 `per_request`、`terminal_summary`、`cumulative_snapshot` 还是未知，明确注明。

累计快照不能逐条相加冒充单次请求用量；同一 response ID 不要重复计数。
未返回或已丢失的字段保持 `null`/unknown，并写进 `missing_records.jsonl`，不能补零或编造原文。
有原始 API 报文时保留其可公开的模型内容；公开 ZIP 必须移除凭据、认证头、cookie、账户文件和私有主机路径。
脱敏不能删掉实质性的模型输入输出、工具执行或代码。未脱敏的原始档案在本地私有存储另外保留。
未被服务返回的内部推理无法重建，不要求伪造它。

不要打包 `.codex`/认证目录、密钥、模型权重、Python/Node 环境和无关缓存。
这些不是本次实验的生成记录；代码依赖用版本清单说明。

## 5. 覆盖清单与打包前校验

`bundle_manifest.json` 至少包含：

```json
{
  "schema": "pixelworld-collaborator-zip-v1",
  "bundle_id": "kimi-qwen-main-YYYYMMDD",
  "created_utc": "YYYY-MM-DDTHH:MM:SSZ",
  "models": ["填写实际 model key"],
  "scope": "four main benchmarks; vision-agent only",
  "expected_per_model": {
    "physics_iq": 198, "rbench": 50, "phygenbench": 160, "pcve": 129
  },
  "coverage": "填写逐模型/benchmark的成功、失败、未运行及缺失数量",
  "selection_policy": "填写本次正式结果实际采用的选择规则",
  "lossless_rgb_included": true,
  "all_available_attempt_records_included": true,
  "missing_records": "missing_records.jsonl"
}
```

逐条检查所有成功 case 的 RGB、预览、代码和 trace 是否存在；检查数组内容、文件 SHA256 与记录是否一致。
若沿用现有 `read_rgb.py`，在 export 根目录运行以下示例，再对全部成功 case 做同样检查：

```bash
python read_rgb.py videos/<实际suite>/<实际model>/<track>/<实际case目录>
```

以下打包示例会检查成功 case 的数据实物和会话，并生成逐文件 SHA256 与 ZIP 校验。
在 `PixelWorld/` 的父目录执行。打包前先完成上面的 RGB 内容和代码依赖检查。

```python
from pathlib import Path
import hashlib, json, zipfile

root = Path("PixelWorld/export_v1")
out = Path("pixelworld_kimi_qwen_main_YYYYMMDD.zip")

def sha256(p):
    h = hashlib.sha256()
    with p.open("rb") as f:
        for block in iter(lambda: f.read(8 * 1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()

for line in (root / "cases.jsonl").read_text().splitlines():
    if not line.strip():
        continue
    row = json.loads(line)
    if not row.get("generation_pass"):
        continue
    video = root / row["video_directory"]
    session = root / row["session_directory"]
    required = [video / "meta.json", video / row.get("pixels_npz", "pixels.npz"),
                video / row.get("preview", "preview.mp4"),
                session / "session.jsonl.gz", session / "token_summary.json"]
    for p in required:
        if not p.is_file() or p.stat().st_size == 0:
            raise FileNotFoundError(f"成功 case 缺少实际数据: {p}")

files = sorted(p for p in root.rglob("*") if p.is_file()
               and p.name != "checksums.sha256"
               and not any(part.startswith(".") for part in p.relative_to(root).parts)
               and not p.name.endswith((".part", ".incomplete", ".tmp", ".lock")))
if any(p.is_symlink() for p in files):
    raise ValueError("请先把导出中的软链补成实际数据文件")
(root / "checksums.sha256").write_text("".join(
    f"{sha256(p)}  {p.relative_to(root).as_posix()}\n" for p in files))
files.append(root / "checksums.sha256")
compressed = {".npz", ".mp4", ".gz", ".png", ".jpg", ".jpeg", ".webp"}
with zipfile.ZipFile(out, "w", allowZip64=True) as z:
    for p in files:
        method = zipfile.ZIP_STORED if p.suffix.lower() in compressed else zipfile.ZIP_DEFLATED
        z.write(p, p.as_posix(), compress_type=method, compresslevel=1)
with zipfile.ZipFile(out) as z:
    bad = z.testzip()
    if bad is not None:
        raise ValueError(f"ZIP CRC 校验失败: {bad}")
Path(str(out) + ".sha256").write_text(f"{sha256(out)}  {out.name}\n")
print(out, out.stat().st_size, "bytes")
```

ZIP64 支持大于 4 GiB 的文件。若包很大，可以按模型或 benchmark 分成多个独立 ZIP，
每个包保留自己的清单和校验，顶层清单列出全部 ZIP 及覆盖范围。不要交只有目录、软链或下载占位文件的包。
打包时排除仍在写入的 `.part`、`.incomplete`、临时文件；固定一次导出快照再生成校验，避免上传期间文件变化。

## 6. 上传到我们的 HF

上传身份需要对 `HuggingFriends/PixelWorld` dataset 有写权限。
使用 HF 本地登录或私有环境变量 `HF_TOKEN`，不要把凭据写入文档、代码、ZIP 或聊天。

安装客户端：

```bash
python -m pip install -U huggingface_hub
```

推荐原子上传 ZIP、校验和和清单。以下代码使用已配置的 HF 登录：

```python
from pathlib import Path
from huggingface_hub import HfApi, CommitOperationAdd

bundle_id = "kimi-qwen-main-YYYYMMDD"
archive = Path("pixelworld_kimi_qwen_main_YYYYMMDD.zip")
prefix = f"deliveries/kimi-qwen/{bundle_id}"
files = {
    archive.name: archive,
    archive.name + ".sha256": Path(str(archive) + ".sha256"),
    "bundle_manifest.json": Path("PixelWorld/export_v1/bundle_manifest.json"),
}
api = HfApi()
result = api.create_commit(
    repo_id="HuggingFriends/PixelWorld", repo_type="dataset",
    operations=[CommitOperationAdd(path_in_repo=f"{prefix}/{name}",
                                  path_or_fileobj=str(path))
                for name, path in files.items()],
    commit_message=f"Deliver complete Kimi/Qwen main experiment bundle {bundle_id}",
)
print("HF commit:", result.oid)
print("Delivery:", f"https://huggingface.co/datasets/HuggingFriends/PixelWorld/tree/{result.oid}/{prefix}")
```

每次交付使用唯一 `bundle_id`；补交数据用新的 ID，不覆盖已经验收的 ZIP。
网络需要代理时使用自己的正常代理配置。HF 返回限流时按其等待时间重试，保留原 ZIP 与 SHA256，不重新生成实验。

## 7. 上传后回传与 Dashboard

请把下面四项发给维护方：

1. HF 固定 commit 的目录链接与 ZIP 路径。
2. ZIP 的 SHA256 和文件大小。
3. 每模型、每 benchmark 的成功/失败/未运行数量。
4. `missing_records.jsonl` 中尚未补齐的数据说明。

**上传 ZIP 不会自动变成网页上的已评分结果。** 后续流程是：下载 ZIP → 验 SHA256/CRC/逐文件清单 →
核验合法输入、实际 RGB、case/attempt、代码和完整 trace → 登记正式 cohort → 运行对应 evaluator →
发布逐 case 索引、视频/trace 与评分。登记发布后，Dashboard 才会自动刷新到这些结果。

入口：[Dashboard](https://huggingfriends-pixelworld-dashboard.static.hf.space/index.html)。
已有正式结果继续复用，不为了补 ZIP 或凑完整数量重新调用模型生成成功样本。

# Kimi / Qwen：运行 PixelWorld 两个 image benchmark

使用本仓库 **main 分支的标准 Codex harness**。每个模型只跑下面两个主实验，
共 **512 个样本**；不要求 Text、分辨率、thinking 或其他 harness 的分析实验。

| Benchmark | 固定范围 | Agent 输入 | 正式输出 |
|---|---:|---|---|
| PhyEditBench TypeE | 238 | 原图 + 官方 global 指令 | 与原图相同分辨率的一张 RGB 图 |
| OmniPhys validation | 274 | 官方 `query`，无输入图 | 1024×1024 的一张 RGB 图 |

OmniPhys 使用 **`data/splits/valid.json`**，不是 839 条的 test split。
所有模型使用 `vision-agent`、`reasoning_effort: high`、每次真实 attempt 的
1,000,000 output-token 预算、一次真实生成。基础设施失败不占模型 allowance；
保留所有已记录的失败，不能挑选效果好的样本或用空图补齐。

## 1. 安装并准备官方输入

```bash
git clone https://github.com/SiYuanJasperMa/PixelWorld
cd PixelWorld
uv sync
export PIXELWORLD_CODEX="$(command -v codex)"
codex --version   # 标准 Codex CLI 0.169.0
mkdir -p vendor
git clone https://github.com/Previsior/PhyEditBench vendor/PhyEditBench
git -C vendor/PhyEditBench checkout e5de0a128d0f8fcc1ce0fcbd3e0c5cc780733514
git clone https://github.com/zjukg/OmniPhys vendor/OmniPhys
git -C vendor/OmniPhys checkout 69c8fe323f11ee3a20fd5a599a11e584c900eb21
uv run python tools/prepare_phyeditbench.py vendor/PhyEditBench/bench inputs/phyeditbench TypeE
uv run python tools/prepare_omniphys.py vendor/OmniPhys/data/splits/valid.json inputs/omniphys_valid
```

准备完成应有 238 和 274 个 case 目录。不要修改 `prompt.txt`、
`task_spec.json` 或给 agent 附加目标图、diagnostic questions、答案、评分。
运行数据放在被 Git 忽略的 `inputs/`、`runs/` 中。

## 2. 生成两个 local config

如果已跑过 PixelWorld 视频主实验，直接复用同一精确模型版本和 `models` 块。
下面的占位符替换成自己的模型 key、API model ID 和 **Responses-compatible**
网关；密钥只放父进程环境变量，不写入文件、ZIP 或 Git。

```bash
export MY_MODEL_API_KEY='私下设置你的 API key'
uv run python - <<'PY'
from pathlib import Path
import json
model = {
    'key': 'my-model',                  # 例如你的 Kimi / Qwen 固定版本 key
    'model': 'provider/exact-model-id',  # 与视频实验相同的精确 API ID
    'cli_backend': 'codex',
    'reasoning_effort': 'high',
    'tracks': ['vision-agent'],
    'provider': {
        'type': 'responses', 'id': 'my_gateway', 'name': 'My model gateway',
        'base_url': 'https://api.example.com/v1', 'env_key': 'MY_MODEL_API_KEY'
    }
}
for bench, total, protocol in [
    ('phyeditbench', 238, 'phyeditbench-typeE-image-edit-smoke-v1'),
    ('omniphys_valid', 274, 'omniphys-valid-t2i-v1'),
]:
    inputs = Path('inputs') / bench
    cases = sorted(p.name for p in inputs.iterdir() if (p/'task_spec.json').is_file())
    assert len(cases) == total, (bench, len(cases), total)
    config = {
        'protocol': protocol, 'inputs_root': str(inputs),
        'runs_root': str(Path('runs')/bench), 'case_ids': cases, 'models': [model],
        'filesystem_policy': 'case-only-v1', 'harness_variant': 'baseline',
        'max_concurrency': 16, 'max_per_config': 16,
        'max_attempts': 1, 'max_total_attempts': 1,
        'output_token_budget': 1000000, 'output_token_budget_scope': 'attempt'
    }
    Path('configs', bench+'.local.json').write_text(json.dumps(config, indent=2)+'\n')
PY
```

PhyEditBench 的旧 protocol 名含 `smoke`，沿用它以保持原规则和结果身份；
全量范围由 config 的 238 个 case ID 决定。每个模型用独立 run root。
Codex 订阅额度由维护方保留给 Astra 6.2；Kimi / Qwen 使用自己的 API 路由。

## 3. 每个 benchmark 先 smoke，然后全量

```bash
uv run pixelworld doctor --config configs/phyeditbench.local.json --require-sandbox
uv run pixelworld run-case --config configs/phyeditbench.local.json --model my-model --track vision-agent --case phyedit_TypeE_Collision_and_Chain_120
uv run pixelworld doctor --config configs/omniphys_valid.local.json --require-sandbox
uv run pixelworld run-case --config configs/omniphys_valid.local.json --model my-model --track vision-agent --case omniphys_valid_0000
```

检查 `run_manifest.json` 的 `status: complete` 和 `validation.pass: true`，
以及 `workspace/frames/00.png`、`workspace/pixels.npz`、可重跑的 `generate.py`。
保持 smoke 和全量同一 config/run root，matrix 会复用成功 smoke。

```bash
uv run pixelworld matrix run --config configs/phyeditbench.local.json
uv run pixelworld matrix run --config configs/omniphys_valid.local.json
uv run pixelworld matrix status --config configs/phyeditbench.local.json
uv run pixelworld matrix status --config configs/omniphys_valid.local.json
```

两条 matrix 可在两个终端同时运行。并发按机器内存和 API 限额调整；保留 high、
输入、预算及一次真实生成规则。基础设施尾部恢复遵守 [重试规则](RETRY_POLICY.md)。
模型必须通过代码直接计算 RGB；不接 image-generation API、学习式 renderer、
外部权重或 physics engine。OmniPhys 直接在像素空间作图并尽量摄影真实；
PhyEditBench 允许局部 numpy/PIL 几何、光照、复制和像素变换。

## 4. 打包完整数据并上传 HF

每个模型一个 ZIP，包含两个 benchmark。不要只交缩略 JPG 或 case 元数据。
原 `pixels.npz` 的编码由 `artifact_io.save` 管理，原封不动保留；
内存传给 helper 的 RGB 形状是 `(1,H,W,3)`，提交 PNG 必须是无损原尺寸。
下列工具检查成功样本的 RGB，保留所有 closed attempt、输入快照、代码、
中间候选、工具/原生会话、可获得的 API 输入输出原文、实际缓存与 Token 记录，
并排除登录目录及脱敏认证信息。

```bash
uv run python tools/package_image_delivery.py \
  --config configs/phyeditbench.local.json \
  --config configs/omniphys_valid.local.json \
  --output deliveries/my-model-images.zip
```

工具生成 ZIP、SHA256 和包内 `delivery_manifest.json`；清单区分成功与缺口。
有失败可以如实交付，失败的记录/候选也要保留。保持原始未脱敏档案在私有本地存储。
上传身份需要对我们的 dataset 有写权限；HF token 私下设置为 `HF_TOKEN`。

```bash
hf upload HuggingFriends/PixelWorld deliveries/my-model-images.zip \
  deliveries/images/my-model/my-model-images.zip --repo-type dataset
hf upload HuggingFriends/PixelWorld deliveries/my-model-images.zip.sha256 \
  deliveries/images/my-model/my-model-images.zip.sha256 --repo-type dataset
```

交付仓库：[HuggingFriends/PixelWorld](https://huggingface.co/datasets/HuggingFriends/PixelWorld)。
发回 ZIP 的 HF 链接、model/API ID 与两个 benchmark 的成功/失败/未运行数量。
如果自行核验或评分，需要分别按 TypeE / validation 的官方格式导出：

```bash
uv run python tools/package_phyeditbench_for_eval.py runs/phyeditbench/my-model/vision-agent inputs/phyeditbench evaluation_outputs/phyedit my-model
uv run python tools/package_omniphys_for_eval.py runs/omniphys_valid/my-model/vision-agent inputs/omniphys_valid vendor/OmniPhys/data/splits/valid.json evaluation_outputs/omniphys my-model
```

协作者只需生成并交完整结果；维护方统一验收、运行 evaluator 和更新 Dashboard。
PhyEditBench 使用官方 TypeE 评分；OmniPhys 使用 validation 的官方 diagnostic
questions，原 evaluator 的 questions 格式需要适配。输出验收通过不等于物理分。

# 协作者任务：HY4、Kimi K3、Qwen4 的 World Models' Last Exam

请为下列三个 coding models 完成 **World Models' Last Exam in Physics** 的生成和完整交付。
每个模型40题、每题一个预先固定的样本，共120个目标视频。沿用你们已经跑通 PixelWorld
视频主实验的执行器；本任务只接入新的输入和 case 列表，不重新设计 harness。
维护方统一验收、运行官方 C/P/S 评测，并更新论文和网页。

| 论文模型 | 规范 model key | 推荐 HF 交付 slug | 范围 |
|---|---|---|---|
| Hunyuan HY4 | `hy4` | `hy4-tokenlink` | P1–P40，40题 |
| Kimi K3 | `kimi-k3` | `kimi-k3-ioa` | P1–P40，40题 |
| Qwen4 | `qwen4-max` | `qwen4-max` | P1–P40，40题 |

记录实际使用的完整 native model ID、CLI/backend 名称和版本。若实际使用的 Qwen
型号不是既有主实验的 Qwen4版本，请先明确型号，不要把其他版本改名成 Qwen4。
HY/Kimi可以复用既有 WorkBuddy CLI 执行器；它们必须继续满足 PixelWorld 的任务、隔离和
产物协议。不要向公共 PixelWorld config 随意添加未经实现的 `cli_backend` 名称。

## 1. 固定实验设置

- **I2V、Vision-Agent、High**：提供原始首帧和原始 prompt；允许模型自主查看、修改生成结果。
- **40题×1样本**，case ID为 `P1_seed42` 到 `P40_seed42`。`42`是固定样本标签，不发送给模型 API。
- 所有题为 **24 FPS、120帧**；通常高度720，宽度保留原始首帧宽高比并取最近偶数。
  实际40题画布为：1280×720（12题）、1260×720（21题）、1080×720（4题）、1290×720（1题）；
  P3和P14为1344×768（2题）。精确宽高以准备工具生成的 `task_spec.json` 为准。
- 输出第0帧必须逐像素等于原始首帧转为 RGB 后按该输出画布用 **PIL LANCZOS** 缩放的结果。
  原始输入 PNG 本身保持不变。
- 模型直接编写并执行程序计算 RGB。不得调用图片/视频生成模型、学习式 renderer、
  外部物理引擎或参考视频续写工具。程序内部的数值更新和像素绘制允许使用普通 Python/NumPy。
- 沿用主实验 **每次真实模型 attempt 1M output-token budget、最多5次真实 attempt**。
  一旦有有效产物立即停止该题；保留所有之前的尝试。基础设施失败单独记录，不算模型生成失败。
- 本轮只做主实验，不加 Text、FPS、分辨率、thinking 或 best-of ablation。

官方生成器默认可以生成4个样本；**本次不使用它的多样本生成入口**。
我们使用同一套原始输入，交给现有 PixelWorld coding-agent 执行器，每题只交付第一个有效结果。

## 2. 从零准备输入

使用 Linux 正式 **Merlin CPU_ONLY Job worker**，不要把全量任务放在开发机主节点。
生成阶段不需要 GPU。持久共享存储要能实际写入，预留完整像素、PNG、所有尝试和 ZIP 的空间。

```bash
git clone https://github.com/SiYuanJasperMa/PixelWorld.git
cd PixelWorld
git rev-parse HEAD
uv sync --extra dev

export PW_DATA_ROOT="$PWD/runs/last_exam_collaborator"
mkdir -p "$PW_DATA_ROOT"/{data,configs,runs,logs,private,export,deliveries}
git clone https://github.com/Einsia/phys-last-exam "$PW_DATA_ROOT/data/official"
git -C "$PW_DATA_ROOT/data/official" checkout 9af43dc004e40a18137801481fb07a19da533742

uv run python -m tools.prepare_world_models_last_exam \
  --source "$PW_DATA_ROOT/data/official" \
  --output "$PW_DATA_ROOT/inputs"
```

工具只把首帧、prompt、媒体合同和 PixelWorld 生成规则放入40个 case 包，记录输入 SHA256。
官方 evaluator、物理标准、标注、tracking 数据及结果都留在 `data/official`，**不能出现在
agent 的可见工作区**。输入的40题分布和哈希在 `inputs/input_manifest.json`。

将你们原有 benchmark 输入路径换成这里的 `inputs`，case 列表换成该 manifest 的40个 ID。
模型看到的规则使用 `GENERATION_RULES.md`，不得加入额外人工场景程序、答案或裁判反馈。
沿用既有执行器对 High、1M budget、隔离、视觉工具、日志和验收的处理，并记录实际版本。

## 3. Smoke 后开启全量

每个模型先跑 `P1_seed42`，核验代码、120帧、无损 RGB、首帧及记录后，再开启该模型的全量40题。
Smoke 成功结果直接作为正式 P1 交付，不重新生成。离线检查 P3/P14 的画布合同，避免全量中途改尺寸。

建议每个模型使用2个正式 CPU workers，每个 worker 并行4题，两个不重叠的20题分片。
并发必须受实际 CPU/内存分配约束；所有运行、候选、记录留在共享存储。
先确认有实际模型返回和像素产物，再把进程启动状态称为“实验已运行”。

每完成5–10题即可打包并上传一个不重叠分片。未完成题继续运行，保存失败或服务错误记录。

## 4. 每个 attempt 必须保留的完整内容

下面是推荐目录；现有执行器可以保留自己的结构，但必须提供 `run_manifest.json` 及清楚的路径映射。

```text
world_models_last_exam/<model_key>/vision-agent/case_P1_seed42_attempt_01/
  run_manifest.json
  input_snapshot/
    first_frame.png
    prompt.txt
    task_spec.json
    GENERATION_RULES.md
  workspace/
    generate.py
    pixels.npz
    frames/00.png ... 119.png
  preview.mp4
  logs/
    full_rollout.jsonl
    events.raw.jsonl
    token_usage.json
    stdout.log
    stderr.log
  trace/
    rounds.jsonl
    code_history.jsonl
    candidates/...
  api_records/...
```

成功 attempt 必须包含：可运行的完整代码、全部无损像素、全部120张PNG、预览视频、原始输入、
完整模型/工具过程、全部代码版本和中间候选。`pixels.npz` 中的 `pixels` 使用 `uint32`，
规范形状为 `(H,W,T)`，像素编码为 `(R<<16)|(G<<8)|B`；PNG 与对应 tensor 帧必须完全相等。
若执行器原有格式为 `(T,H,W)`，记录原格式与无损转置，不以有损 MP4 代替 RGB。

失败 attempt 也保留已有代码、候选、日志、API 记录和 token 统计；缺失文件如实列出。
不能只交成功视频或删除失败过程，也不能用预览视频反解 RGB 来伪造原始无损交付。

`run_manifest.json` 至少包含：

```json
{
  "protocol": "pixelworld-world-models-last-exam-i2v-v1",
  "model": "hy4",
  "model_key": "hy4",
  "native_model_id": "实际使用的完整模型ID",
  "cli_backend": "实际执行器名称",
  "agent_harness_version": "实际版本",
  "reasoning_effort": "high",
  "track": "vision-agent",
  "case_id": "P1_seed42",
  "attempt": 1,
  "status": "complete",
  "input_image_sha256": "原始输入PNG哈希",
  "input_prompt_sha256": "原始prompt哈希",
  "media_contract": {"task_type":"i2v","width":1280,"height":720,"frames":120,"fps":24,"audio":null},
  "validation": {"pass":true,"frame0_exact":true,"png_tensor_exact":true},
  "token_usage": {"status":"recorded","input_tokens":0,"cached_input_tokens":0,"output_tokens":0}
}
```

上面的0仅用于展示字段；真实交付必须替换为真实记录。未知字段用 `null` 并标记 `partial/missing`。

## 5. Token、实际缓存与尝试统计

逐 attempt、逐 case 和整个模型均要提供统计：

- 总 input、cached input、output tokens；能提供时额外记录 reasoning output、cache creation tokens。
- API request ID / turn ID 以及逐请求 usage。注意区分增量 usage 和累计 usage，按请求身份去重。
- `input_tokens` 统一表示包含 cached input 的总输入；说明 native 字段如何映射。
- 实际缓存命中率为 `sum(cached_input_tokens)/sum(input_tokens)`，不能用95%或70%替代真实记录。
- 分别汇总“所有尝试”与“第一个有效交付”；每题记录真实模型尝试次数和到首次成功的尝试数。
- 保留失败与基础设施尝试的原始 counters；说明缺失统计，不用目录 attempt 序号推断真实调用次数。

交付根目录放 `token_cache_summary.json`、`case_status.json` 和 `cohort_manifest.json`。
`case_status.json` 必须列满40题，区分成功、仍在运行、模型未交付、基础设施/服务错误、证据不足。

## 6. ZIP 与 HF 上传

先生成一个**完整、脱敏的 export 副本**；保留原始私有记录。只移除凭据、登录目录和平台私密信息，
保留模型输入输出、API usage、工具行为、完整代码/RGB/候选。不要让原始 API authorization 或 CLI auth
进入公开 ZIP。每个 ZIP 必须包含 `delivery_manifest.json`，逐文件记录相对路径、字节数和 SHA256，
并列出它涵盖的 model、case、attempt。分片之间的完整40题状态表允许更新；成功产物不改写。

打包后验证 ZIP CRC、manifest 哈希及完整成员列表：

```bash
python -m zipfile -t "$PW_DATA_ROOT/deliveries/last_exam_MODEL_part001.zip"
sha256sum "$PW_DATA_ROOT/deliveries/last_exam_MODEL_part001.zip" \
  > "$PW_DATA_ROOT/deliveries/last_exam_MODEL_part001.zip.sha256"
```

建议命名 `last_exam_<slug>_part001.zip`、`part002.zip`，另交 `.sha256` 文件。
HF 使用已获写权限的账号本地登录，随后上传：

```bash
hf auth login
export PW_MODEL_SLUG="hy4-tokenlink"
hf upload --repo-type dataset HuggingFriends/PixelWorld \
  "$PW_DATA_ROOT/deliveries" \
  "deliveries/workbuddy/$PW_MODEL_SLUG/world_models_last_exam"
```

其他两个 slug 使用 `kimi-k3-ioa`、`qwen4-max`。上传完成后读回至少一个 ZIP 验证哈希，发送具体
HF 目录或 ZIP 链接、提交 revision、40题状态统计和 token/cache 汇总。后续增量提交继续使用这个目录。

## 7. 维护方验收与评分

协作者不需要付费 judge key，也不需要自行打物理分。维护方先核验原始输入、首帧、媒体合同、
代码、RGB、所有PNG、完整记录和真实调用统计，再使用固定官方 evaluator及模型做 C/P/S 评测：
`S = 0.15*C + 0.85*P*I(C >= 80)`，0–100尺度，逐视频门控后平均。
生成失败、judge拒绝、评测程序错误分别记录，不把传输或格式错误写成模型失败。
本轮保持首帧逐像素验收，不能模仿其他论文取消它。所有成功/失败产物都按原记录交付。

## 可直接交给协作者 agent 的任务

> 请读取本指南，复用我们已经跑通的 PixelWorld 视频主实验执行器，为 HY4、Kimi K3、Qwen4
> 分别完成 Last Exam 的 P1–P40。每模型40题，每题一个固定 `seed42` 标签的样本，Vision-Agent/High，
> 24FPS/120帧，画布以 task_spec 为准。先逐模型 smoke P1，成功结果复用，然后正式 CPU Job 高并行。
> 模型直接计算 RGB，不调用视频/图片生成器或外部物理引擎。保存全部 attempts、原始输入、无损
> pixels、120张PNG、generate.py、全部候选、完整trace/API输入输出，以及逐请求和汇总 token/cache。
> 每完成5–10题打包完整脱敏 ZIP+SHA256+delivery_manifest，增量上传到本指南指定 HF 目录。
> 维护方统一验收和评分；请交付具体 HF 链接、revision、完整40题状态表和真实 usage 汇总。

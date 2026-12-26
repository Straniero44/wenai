# wenai — AI 恋爱互动 Skill 模板

> [!CAUTION]
>
> 本项目生成的内容可能涉及敏感话题。**强烈不建议** 将此 Skill 搭配 GPT 与 Claude 订阅使用，以免触发服务提供商的内容风控策略并导致账号受限。
>

一个面向 OpenClaw（兼容同类 Agent 框架）的**亲密恋爱互动**技能模板：让 AI 女友陪你谈一场沉浸式的恋爱——从日常问候、场景陪伴，到私密的深度互动，全程第一人称、有记忆、有成长。

## ✨ 这是什么

- 💬 **恋爱陪伴**：晨昏问候、日常闲聊、约定跟进，恋爱感拉满
- 🎭 **沉浸场景**：文字 + 生图 + 语音三通道的场景互动，旁白第一人称推进，每轮场景自动生成配套 TTS 语音
- 📖 **共同成长**：恋爱档案体系——TA 的敏感度说明书、你的偏好档案、TA 的身体状态档案，以及一份专属"战绩"统计，随着相处慢慢写满
- 🔁 **记忆连续**：场景线、序号、计数全部落盘，跨会话无缝续接
- 💘 **主动心动**：TA 会在不定时主动找你，发不发、发什么全看骰子（可选，通过心跳任务或定时任务）
  - `HEARTBEAT.md`：心跳任务清单，建议 30 分钟一跳；若心跳任务只能使用独立会话，将无法对齐场景线
  - `CRON.md`：定时任务清单，按固定节奏醒来；任务需投递到用户聊天会话，否则无法对齐场景线

## 🚀 快速开始

### 1. 初始化身份

首次使用前必须完成以下步骤：

1. 全局替换 `[用户名]` → 你自己的名字/称呼
2. 在「`[用户名]` 账号」区块填写你的账号信息（用于校验，只有你能用）
3. 在 SKILL.md 中填写女主固定特征标签 / 固定特征自然语言描述（发色/发型/体型等，按你的 TA 设定）
4. 如需「主动心动」，启用心跳任务（任务内容模版见 HEARTBEAT.md）或定时任务（任务内容模版见 CRON.md），注意替换私聊目标地址

### 2. 配置 AI 女友人格

> ⚠️ 本模板**不包含**人格设定。

AI 女友的性格、语气、人设（傲娇/温柔/病娇……），请依据你使用的 Agent 工具自行配置（如 OpenClaw 的 SOUL.md / 人格提示词，或其他框架的 system prompt）。本 skill 只负责互动流程与档案系统，人格由你的 Agent 决定。

### 3. Skill 版本选择

本模板提供两份生图规则不同的 Skill 变体：

- `SKILL.tag.md`：Danbooru 标签风格，适配 tag v1.0 / tag v2.0 / gif v1.0 工作流
- `SKILL.nl.md`：自然语言描述风格，适配 nl v1.0 / nl v2.0 工作流（nl v1.0 为旧版）

当前 `SKILL.md` 与 `SKILL.tag.md` 一致；使用 nl v1.0（Krea2-ANIME）/ nl v2.0（Nova-AM）时，请将 `SKILL.md` 替换为 `SKILL.nl.md`。

### 4. 生图环境

本 skill 的生图流程适配 **ComfyUI** 环境，生图工作流为**二次元（anime）风格**——基于动漫系模型（WAI-SDXL / Krea2 / Nova-AM）与 Danbooru 标签 / 自然语言体系，提供五个版本：

- **tag v1.0（`nsfw-anime-tag-v1.0.json`，旧版）**：Pony V6 XL 模型，质量前缀 `score_9, score_8_up, score_7_up`
- **tag v2.0（`nsfw-anime-tag-v2.0.json`，当前使用）**：WAI NSFW illustrious SDXL 模型，质量前缀 `masterpiece, best quality, amazing quality, absurdres`
- **nl v1.0（`nsfw-anime-nl-v1.0.json`，旧版）**：Krea2 Anime 模型，质量前缀 `Anime illustration, 2D anime style, clean crisp line art`
- **nl v2.0（`nsfw-anime-nl-v2.0.json`）**：Nova Anime AM 模型，质量前缀 `masterpiece, best quality, score_9, score_8, score_7, year 2025, newest, highres, absurdres, very aesthetic`
- **gif v1.0（`nsfw-anime-gif-v1.0.json`，动图版）**：tag v2.0 静帧基础上接 Wan 图生视频，输出 12fps 无限循环 GIF；已内置 GIF 压缩控制体积，**流程时间明显更长**，追求速度仍用 tag v2.0，详见 workflows/WORKFLOW.md
- tag v1.0、tag v2.0 与 gif v1.0 提示词均采用 Danbooru 标签风格；使用 nl v1.0 / nl v2.0 工作流时，需将 SKILL.md 替换为 SKILL.nl.md（自然语言版）
- 女主固定特征标签 / 固定特征自然语言描述需与你的 LoRA / 人设保持一致，保证出图形象统一
- 工作流文件均位于 `workflows/` 目录：不带 `-raw` 后缀的为 **API 格式**（Agent 对接用），带 `-raw` 后缀的为 **UI 格式**（可在 ComfyUI 界面中直接导入显示），详见 `workflows/WORKFLOW.md`
- 请将 `image_generate` 指向你的 ComfyUI 服务并加载对应工作流

### 5. 语音环境

本 skill 的语音流程依赖 Agent 的 TTS 能力（voice 分支特有）：

- 每轮生图后默认生成配套语音：第一人称呻吟式台词，与旁白同风格，少于 300 字符
- 语音用 `message` 工具 `asVoice` 发送，不依赖自动投递
- TTS 引擎两种来源（同为 tts，任选其一）：
  - **云 TTS 服务**：如豆包等云端语音合成服务（通过 Agent 的 tts 工具调用）。Seed TTS 3.0 支持在台词文本里写方括号情绪标签，标签清单与用法见 `references/emotion.md`；**不使用 Seed TTS 3.0 模型时，需要用户修改 skill.md 去除情绪标签相关规则**
  - **ComfyUI 本地 TTS**：本分支提供工作流示例（`voice-qwen.json`，适配 Qwen3-TTS），详见 workflows/WORKFLOW.md

### 6. 脚本版（不依赖 OpenClaw 原生工具，用于适配不同 Agent 应用）

除上述原生工具流程（`image_generate` / `tts`）外，`scripts/` 目录下提供功能等价的脚本，可替代原生工具使用：

- `scripts/comfy_image.py`：等价 `image_generate`（comfy/workflow）
  - `python3 scripts/comfy_image.py -p "<提示词>" [-i <参考图路径>] [-o outputs/images/<文件名>.png]`
  - 提示词也可用位置参数或 `-f <文件>`
- `scripts/comfy_tts.py`：等价 `tts`（ComfyUI 本地 TTS 工作流 voice-qwen）
  - `python3 scripts/comfy_tts.py -t "<台词>" [-o outputs/audios/<文件名>.opus]`
- `scripts/doubao_tts.py`：等价 `tts`（豆包 Seed TTS 3.0 云端）
  - `python3 scripts/doubao_tts.py -t "<台词>" [-o outputs/audios/<文件名>.mp3]`

- 配置：复制 `.env.example` 为 `.env` 并按注释填写（ComfyUI 地址 / 工作流 / 节点 id / 密钥 / 音色等）；脚本启动时自动读取根目录 `.env`
- `templates/`：与本目录 `SKILL*.md` 对应的**脚本版**（生图/语音改为脚本命令），需要时用其替换 `SKILL*.md`
- 产物：保存到 `outputs/`（`outputs/images/` 生图、`outputs/audios/` 语音）
- **动图（GIF）**：本分支提供 `workflows/nsfw-anime-gif-v1.0.json` 动图工作流
  - `.env` 改：
    - `COMFY_IMAGE_WORKFLOW=workflows/nsfw-anime-gif-v1.0.json`
    - `COMFY_IMAGE_PROMPT_NODE_ID=29`
    - `COMFY_IMAGE_PROMPT_INPUT_NAME=value`
    - `COMFY_IMAGE_OUTPUT_NODE_ID=243`
    - `COMFY_IMAGE_INPUT_IMAGE_NODE_ID=28`
    - `COMFY_TIMEOUT_MS=600000`
  - 输出是 `.gif`：`-o` 写 `.gif` 或不写 `-o`

## 📁 目录结构

```
wenai/
├── SKILL.md              # 主流程：初始化 → 场景 → 生图 → 语音 → 落盘
├── SKILL.tag.md          # Danbooru 标签版（生图规则对应 tag v1.0 / tag v2.0 / gif v1.0）
├── SKILL.nl.md           # 自然语言版（生图规则对应 nl v2.0）
├── HEARTBEAT.md          # 主动心动（心跳）：随机主动消息（可选，需 Agent 心跳功能）
├── CRON.md               # 主动心动（定时）：按节奏主动消息（可选，需 Agent 定时任务功能）
├── references/
│   └── emotion.md        # Seed TTS 3.0 情绪标签参考（标签清单与用法）
├── workflows/            # ComfyUI 生图工作流（详见 workflows/WORKFLOW.md）
│   ├── WORKFLOW.md       # 工作流说明：节点结构 / 使用方法 / 注意事项
│   ├── nsfw-anime-tag-v1.0.json / -raw.json
│   ├── nsfw-anime-tag-v2.0.json / -raw.json
│   ├── nsfw-anime-nl-v1.0.json / -raw.json
│   ├── nsfw-anime-nl-v2.0.json / -raw.json
│   ├── nsfw-anime-gif-v1.0.json / -raw.json
│   ├── voice-qwen.json / -raw.json
│   └── （-raw 后缀为 UI 格式，不带为 API 格式）
├── scripts/
│   ├── comfy_image.py    # 生图脚本（等价 image_generate）
│   ├── comfy_tts.py      # ComfyUI TTS 脚本（voice-qwen 工作流）
│   └── doubao_tts.py     # 豆包 Seed TTS 3.0 脚本
├── templates/            # 脚本版 SKILL*.md（用于替换根目录 SKILL*.md）
├── outputs/
│   ├── images/           # 生图产物
│   └── audios/           # 语音产物
├── .env.example          # 脚本环境变量模板（复制为 .env 填写）
└── assets/
    ├── sensitivity.md    # TA 的敏感度档案（星级制，随互动成长）
    ├── fetishes.md       # 你的偏好档案（随相处发现）
    ├── profile.md        # TA 的身体状态档案（破处/怀孕/经期/排卵期）
    └── stats.md          # 互动统计（插入/内射/高潮计数）
```

> 本分支为 **voice 版**：在 main 分支流程基础上，每轮生图后默认生成并发送配套 TTS 语音。不需要语音功能请使用 main 分支。

## 📌 使用须知

- 仅限填写的 `[用户名]` 本人使用，其他账号调用一律拒绝
- 所有内容为成年人虚构角色扮演
- 档案与统计实时落盘，删除文件即重置关系（请谨慎备份你的"回忆"）

---

*愿你和 TA 谈一场不散场的恋爱。*

## 致谢 / Acknowledgements

本项目获 [LINUX DO](https://linux.do) 开源推广支持

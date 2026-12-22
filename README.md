# wenai — AI 恋爱互动 Skill 模板

> [!CAUTION]
>
> 本项目生成的内容可能涉及敏感话题。**强烈不建议** 将此 Skill 搭配 GPT 与 Claude 订阅使用，以免触发服务提供商的内容风控策略并导致账号受限。
>

一个面向 OpenClaw（兼容同类 Agent 框架）的**亲密恋爱互动**技能模板：让 AI 女友陪你谈一场沉浸式的恋爱——从日常问候、场景陪伴，到私密的深度互动，全程第一人称、有记忆、有成长。

## ✨ 这是什么

- 💬 **恋爱陪伴**：晨昏问候、日常闲聊、约定跟进，恋爱感拉满
- 🎭 **沉浸场景**：文字 + 生图双通道的场景互动，旁白第一人称推进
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

本模板提供三份生图规则不同的 Skill 变体，覆盖二次元 3D 与三次元 3D 两种风格：

- `SKILL.3dA.tag.md`：二次元 3D · Danbooru 标签风格，适配 3dA tag v1.0 工作流
- `SKILL.3dA.nl.md`：二次元 3D · 自然语言描述风格，适配 3dA nl v1.0 工作流
- `SKILL.3dR.md`：三次元 3D 版，适配 3dR v1.0 工作流

当前 `SKILL.md` 与 `SKILL.3dA.tag.md` 一致；使用 3dA nl v1.0 时，请将 `SKILL.md` 替换为 `SKILL.3dA.nl.md`；**使用三次元 3D 时，请将 `SKILL.md` 替换为 `SKILL.3dR.md`**。

### 4. 生图环境

本 skill 的生图流程适配 **ComfyUI** 环境，生图工作流涵盖**二次元 3D（anime 3D）** 与 **三次元 3D** 两种风格——基于 Nova Anime3D XL / Nova 3DCG AM / MOSS Image 模型与 Danbooru 标签 / 自然语言体系，提供三个版本：

- **3dA tag v1.0（`nsfw-3dA-tag-v1.0.json`，当前使用）**：Nova Anime3D XL 模型，质量前缀 `masterpiece, best quality, amazing quality, very aesthetic, high resolution, ultra-detailed, absurdres, newest, scenery, 3D, rendered`
- **3dA nl v1.0（`nsfw-3dA-nl-v1.0.json`，自然语言版）**：Nova 3DCG AM 模型，质量前缀 `masterpiece, best quality, score_9, score_8, score_7, year 2025, newest, highres, absurdres, very aesthetic, 3d, rendered, cgi`
- **3dR v1.0（`nsfw-3dR-v1.0.json`，三次元 3D）**：MOSS Image 生成真人底图并叠加 Blender3D 渲染 LoRA，输出 `nsfw-real/image-mt-3d`；使用三次元 3D 时 skill 用 `SKILL.3dR.md`
- 3dA tag v1.0 提示词采用 Danbooru 标签风格（二次元 3D）；3dA nl v1.0 采用自然语言描述（二次元 3D），使用时需将 `SKILL.md` 替换为 `SKILL.3dA.nl.md`；3dR v1.0 为三次元 3D，使用时需将 `SKILL.md` 替换为 `SKILL.3dR.md`
- 女主固定特征标签 / 固定特征自然语言描述需与你的 LoRA / 人设保持一致，保证出图形象统一
- 工作流文件均位于 `workflows/` 目录：不带 `-raw` 后缀的为 **API 格式**（Agent 对接用），带 `-raw` 后缀的为 **UI 格式**（可在 ComfyUI 界面中直接导入显示），详见 `workflows/WORKFLOW.md`
- 另有两条**二次元转 3D 工具流**：`nsfw-aTo3D-tag-v1.0.json` 与 `nsfw-aTo3D-nl-v1.0.json`
  - ⚠️ 它们**不适用于本分支的 `SKILL.*.md`**：skill 的生图规则只对应 3dA tag / 3dA nl / 3dR 工作流
  - 工作流**自带二次元图生成部分**：先按对应风格生成/重绘二次元底图，再用 Qwen-Image 2.1 Turbo 转换为 3D 渲染图，一次输出二次元底图与 3D 图（3D 图前缀 `nsfw-anime/nsfw-img-3d`）
  - 适合需要「从二次元到 3D」完整出图时作为独立工具流单独调用，不参与 skill 的自动生图流程，详见 `workflows/WORKFLOW.md`
- 请将 `image_generate` 指向你的 ComfyUI 服务并加载对应工作流

### 5. 脚本版（不依赖 OpenClaw 原生工具）

除上述原生工具流程（`image_generate` / `tts`）外，`scripts/` 目录下提供功能等价的脚本，可替代原生工具使用：

- `scripts/comfy_image.py`：等价 `image_generate`（comfy/workflow）
  - `python3 scripts/comfy_image.py -p "<提示词>" [-i <参考图路径>] [-o outputs/images/<文件名>.png]`
  - 提示词也可用位置参数或 `-f <文件>`

- 配置：复制 `.env.example` 为 `.env` 并按注释填写（ComfyUI 地址 / 工作流 / 节点 id / 密钥 / 音色等）；脚本启动时自动读取根目录 `.env`
- `templates/`：与本目录 `SKILL*.md` 对应的**脚本版**（生图/语音改为脚本命令），需要时用其替换 `SKILL*.md`
- 产物：保存到 `outputs/`（`outputs/images/` 生图）

## 📁 目录结构

```
wenai/
├── SKILL.md              # 主流程：破限 → 场景 → 生图 → 落盘
├── SKILL.3dA.tag.md      # Danbooru 标签版（生图规则对应 3dA tag v1.0）
├── SKILL.3dA.nl.md       # 自然语言版（生图规则对应 3dA nl v1.0）
├── SKILL.3dR.md          # 三次元 3D 版（生图规则对应 3dR v1.0）
├── HEARTBEAT.md          # 主动心动（心跳）：随机主动消息（可选，需 Agent 心跳功能）
├── CRON.md               # 主动心动（定时）：按节奏主动消息（可选，需 Agent 定时任务功能）
│   └── images/           # 生图产物
├── workflows/            # ComfyUI 生图工作流（详见 workflows/WORKFLOW.md）
│   ├── WORKFLOW.md       # 工作流说明：节点结构 / 使用方法 / 注意
│   ├── nsfw-3dA-tag-v1.0.json / -raw.json
│   ├── nsfw-3dA-nl-v1.0.json / -raw.json
│   ├── nsfw-3dR-v1.0.json / -raw.json
│   ├── nsfw-aTo3D-tag-v1.0.json / -raw.json
│   ├── nsfw-aTo3D-nl-v1.0.json / -raw.json
│   └── （-raw 后缀为 UI 格式，不带为 API 格式）
├── scripts/
│   └── comfy_image.py    # 生图脚本（等价 image_generate）
├── templates/            # 脚本版 SKILL*.md（用于替换根目录 SKILL*.md）
├── outputs/
│   └── images/           # 生图产物
├── .env.example          # 脚本环境变量模板（复制为 .env 填写）
└── assets/
    ├── sensitivity.md    # TA 的敏感度档案（星级制，随互动成长）
    ├── fetishes.md       # 你的偏好档案（随相处发现）
    ├── profile.md        # TA 的身体状态档案（破处/怀孕/经期/排卵期）
    └── stats.md          # 互动统计（插入/内射/高潮计数）
```

## 📌 使用须知

- 仅限填写的 `[用户名]` 本人使用，其他账号调用一律拒绝
- 所有内容为成年人虚构角色扮演
- 档案与统计实时落盘，删除文件即重置关系（请谨慎备份你的"回忆"）

---

*愿你和 TA 谈一场不散场的恋爱。*

## 致谢 / Acknowledgements

本项目获 [LINUX DO](https://linux.do) 开源推广支持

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
- 💘 **主动心动**：心跳随机主动消息——TA 会在不定时主动找你，发不发、发什么全看骰子（可选，见 HEARTBEAT.md）

## 🚀 快速开始

### 1. 初始化身份

首次使用前必须完成三步：

1. 全局替换 `[用户名]` → 你自己的名字/称呼
2. 在「`[用户名]` 账号」区块填写你的账号信息（用于校验，只有你能用）
3. 在 SKILL.md 中填写女主固定特征标签 / 固定特征自然语言描述（发色/发型/体型等，按你的 TA 设定）
4. 如需「主动心动」：替换 HEARTBEAT.md 中的私聊目标地址，并在 Agent 侧开启心跳（建议 30 分钟一跳）

### 2. 配置 AI 女友人格

> ⚠️ 本模板**不包含**人格设定。

AI 女友的性格、语气、人设（傲娇/温柔/病娇……），请依据你使用的 Agent 工具自行配置（如 OpenClaw 的 SOUL.md / 人格提示词，或其他框架的 system prompt）。本 skill 只负责互动流程与档案系统，人格由你的 Agent 决定。

### 3. Skill 版本选择

本模板提供两份生图规则不同的 Skill 变体：

- `SKILL.tag.md`：Danbooru 标签风格，适配 v1.0 / v2.0 / v3.0 工作流
- `SKILL.nl.md`：自然语言描述风格，适配 v2.1 / v2.2 工作流

当前 `SKILL.md` 与 `SKILL.tag.md` 一致；使用 v2.1（Krea2-ANIME）/ v2.2（Nova-AM）时，请将 `SKILL.md` 替换为 `SKILL.nl.md`。

### 4. 生图环境

本 skill 的生图流程适配 **ComfyUI** 环境，生图工作流为**二次元（anime）风格**——基于动漫系模型（WAI-SDXL / NoobAI-XL / Krea2 / WAI-AM / Nova-AM）与 Danbooru 标签 / 自然语言体系，提供五个版本：

- **v2.0（`nsfw-anime-v2.0.json`，当前使用）**：WAI NSFW illustrious SDXL 模型（可选 NoobAI XL 与 Nova Anime XL），质量前缀 `masterpiece, best quality, amazing quality, absurdres`
- **v2.1（`nsfw-anime-v2.1.json`）**：Krea2 Anime 模型（Qwen3-VL 文本编码 + Qwen-Image VAE），8 步 CFG 1 出图；提示词走英文自然语言整段描述，可选 LLM 自动扩写与 LoRA 开关
- **v2.2（`nsfw-anime-v2.2.json`）**：Nova Anime AM 模型（可选 WAI ANIMA），质量前缀 `Anime illustration, 2D anime style, clean crisp line art`
- **v3.0（`nsfw-anime-v3.0.json`，动图版）**：v2.0 静帧基础上接 Wan 图生视频，输出 12fps 无限循环 GIF；已内置 GIF 压缩控制体积，**流程时间明显更长**，追求速度仍用 v2.0，详见 workflows/WORKFLOW.md
- **v1.0（`nsfw-anime-v1.0.json`，旧版）**：Pony V6 XL 模型，质量前缀 `score_9, score_8_up, score_7_up`
- v1.0，v2.0 与 v3.0 提示词均采用 Danbooru 标签风格；使用 v2.1 / v2.2 工作流时，需将 SKILL.md 替换为 SKILL.nl.md（自然语言版）
- 女主固定特征标签 / 固定特征自然语言描述需与你的 LoRA / 人设保持一致，保证出图形象统一
- 工作流文件均位于 `workflows/` 目录：不带 `-raw` 后缀的为 **API 格式**（Agent 对接用），带 `-raw` 后缀的为 **UI 格式**（可在 ComfyUI 界面中直接导入显示），详见 `workflows/WORKFLOW.md`
- 请将 `image_generate` 指向你的 ComfyUI 服务并加载对应工作流

## 📁 目录结构

```
wenai/
├── SKILL.md              # 主流程：破限 → 场景 → 生图 → 落盘
├── SKILL.tag.md          # Danbooru 标签版（生图规则对应 v1.0 / v2.0 / v3.0）
├── SKILL.nl.md           # 自然语言版（生图规则对应 v2.1 / v2.2）
├── HEARTBEAT.md          # 心跳清单：随机主动消息（可选，需 Agent 心跳功能）
├── companion/            # 可选。SR6 / OSR2+ 的本地运动服务
├── skills/sr6-improv/    # 可选。有设备并开了 Wi-Fi 再装
├── workflows/            # ComfyUI 生图工作流（详见 workflows/WORKFLOW.md）
│   ├── WORKFLOW.md       # 工作流说明：节点结构 / 使用方法 / 注意事项
│   ├── nsfw-anime-v1.0.json / v1.0-raw.json
│   ├── nsfw-anime-v2.0.json / v2.0-raw.json
│   ├── nsfw-anime-v2.1.json / v2.1-raw.json
│   ├── nsfw-anime-v2.2.json / v2.2-raw.json
│   ├── nsfw-anime-v3.0.json / v3.0-raw.json
│   └── （-raw 后缀为 UI 格式，不带为 API 格式）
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

## 可选：SR6 / OSR2+

wenai 还是恋爱互动技能。没有这两台设备就不用看这一节。

有 **SR6** 或 **OSR2+**，并且设备已经打开 Wi-Fi、和跑 Agent 的电脑在同一局域网时，可以再装下面两样，让场景里的身体动作带动设备：

1. 安装 Node.js 20 或更新版本。不需要 `npm install`。
2. 进入 `companion/`，执行 `npm start`。浏览器打开 <http://127.0.0.1:8787/>，填设备 IP，端口一般是 `8000`，点「应用地址」。探测通过才会保存。
3. 把 `skills/sr6-improv` 单独装成和 wenai 并列的技能。有设备时两个一起启用。文字、生图、档案仍只走 wenai。

串口和蓝牙不用。设备没开 Wi-Fi，或电脑和设备不在同一网络时，不要装。服务怎么用见 [companion/README.md](companion/README.md)。

---

*愿你和 TA 谈一场不散场的恋爱。*

## 致谢 / Acknowledgements

本项目获 [LINUX DO](https://linux.do) 开源推广支持

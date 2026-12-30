# ComfyUI Workflow 说明

本目录包含两个生图工作流版本（nsfw-anime-nl-v1.0.json = nl v1.0 旧版 / nsfw-anime-nl-v2.0.json = nl v2.0 现行版）。另有语音工作流（voice-qwen.json，仅 voice 分支）。

---

# 生图工作流 nl v1.0（nsfw-anime-nl-v1.0.json，旧版）

> **旧版（Krea2-ANIME）**。自然语言提示词请改用 nl v2.0（Nova-AM）；本章保留供回退参考。

适配模型：**Krea2 Anime**

## 节点结构

| 节点 | 类型 | 作用 |
|---|---|---|
| 30:10 | UNETLoader | 加载 Krea2 Anime 主模型 |
| 30:11 | CLIPLoader | 加载 Qwen3-VL-4B 文本编码器（type krea2） |
| 30:12 | VAELoader | 加载 Qwen-Image VAE |
| 30:15 | LoraLoaderModelOnly | NSFW LoRA（强度 0.8） |
| 30:51 | LoraLoaderModelOnly | 风格 LoRA（强度 0.8） |
| 30:23 / 30:22 | PrimitiveBoolean / ComfySwitchNode | NSFW LoRA 开关（默认关闭，使用原版模型时开启） |
| 30:53 / 30:54 | PrimitiveBoolean / ComfySwitchNode | 风格 LoRA 开关（默认开启） |
| 30:18 | PrimitiveStringMultiline | 系统提示词 |
| **52** | PrimitiveStringMultiline | **用户提示词输入口（52 的 value）** |
| 30:16 | TextGenerate | LLM 自动扩写提示词（Qwen3-VL） |
| 30:24 / 30:21 | PrimitiveBoolean / ComfySwitchNode | 扩写开关（默认关闭） |
| 30:17 / 30:27 / 30:28 | StringConcatenate ×2 / ComfySwitchNode | 提示词拼接与风格 LoRA 触发词拼接 |
| 30:6 | CLIPTextEncode | 正向条件编码 |
| 30:13 | ConditioningZeroOut | 负向条件（CFG 1 下为零化占位） |
| 30:5 | EmptyLatentImage | 画布（由 49 分辨率选择器决定） |
| 49 | ResolutionSelector | 分辨率：4:3 / 1MP / 8 对齐 |
| 30:3 | KSampler | 采样：euler / simple，8 步，CFG 1 |
| 30:8 | VAEDecode | 解码 |
| 29 | SaveImage | 输出（前缀 nsfw-anime/nsfw-img） |

## 使用方法

1. 导入 JSON 到 ComfyUI，确保已下载：Krea2 Anime 主模型、Qwen3-VL-4B 文本编码器、Qwen-Image VAE；需要时再装两个 LoRA
2. 正面提示词写入节点 **52 的 value**
   - 开头固定：`Anime illustration, 2D anime style, clean crisp line art`
   - 接英文自然语言整段描述
3. 扩写模式（可选）：节点 30:24 置 True，由 Qwen3-VL 按系统提示词自动扩写，适合简短输入
4. LoRA：NSFW LoRA 由节点 30:23 控制（默认关闭）；风格 LoRA 由节点 30:53 控制（默认开启），触发词在节点 30:27 填写（当前为空）
5. Agent 对接：comfy 插件配置 `workflowPath` 指向本文件，`promptNodeId: 52`，`promptInputName: value`

## 注意

- Krea2 走自然语言提示词，不认 Danbooru 标签；括号权重在普通 CLIP 编码下无效
- CFG 为 1，负向条件被 `ConditioningZeroOut` 置零；负面词在此工作流基本不起作用
- 分辨率由节点 49 控制（默认 4:3 / 1MP），改画幅请改这里

---

# 生图工作流 nl v2.0（nsfw-anime-nl-v2.0.json）

> **Nova-AM 版本**：自然语言提示词的生图工作流。旧版 nl v1.0（Krea2-ANIME）保留供回退参考。

适配模型：**Nova Anime AM**

## 节点结构

| 节点 | 类型 | 作用 |
|---|---|---|
| 1 | UNETLoader | 加载 Nova Anime AM 主模型 |
| 2 | CLIPLoader | 加载 Anima 文本编码器 Qwen3-0.6B（type stable_diffusion） |
| 3 | VAELoader | 加载 Anima 专用 16 通道 VAE（qwen_image_vae） |
| 4 / 5 / 6 / 7 | LoraLoader / PrimitiveBoolean / ComfySwitchNode ×2 | 可选 Anima LoRA 及模型/CLIP 开关（默认关闭） |
| 8 | PrimitiveStringMultiline | **正面提示词输入口**（默认示例描述，可整段替换） |
| 9 | PrimitiveStringMultiline | 负面提示词（质量/结构/画风负面词，已内置） |
| 18 | PrimitiveStringMultiline | 画风后缀（`@asanagi`） |
| 19 | StringConcatenate | 拼接正面提示词（A + B） |
| 20 / 21 / 22 / 23 / 24 | LoadImage / ImageBatchFilter / VAEEncode / easy mathString / easy ifElse | 参考图检测与 Latent 切换（纯黑占位图=文生图，上传图=图生图） |
| 11 | EmptyLatentImage | 空 Latent 画布：1280×1024 |
| 12 / 13 | CLIPTextEncode | 正 / 负条件编码 |
| 14 | KSampler | 采样：euler_ancestral / normal，28 步，CFG 4.5 |
| 15 | VAEDecode | 解码 |
| 16 | SaveImage | 输出（前缀 nsfw-anime/nsfw-img） |

## 使用方法

1. 导入 JSON 到你的 ComfyUI，确保已下载：Nova Anime AM 主模型、Qwen3-0.6B 文本编码器、Qwen-Image VAE；需要时再装 LoRA
2. 正面提示词写入节点 **8 的 value**（会自动拼接节点 18 的画风后缀）：
   - 固定开头：`masterpiece, best quality, score_9, score_8, score_7, year 2025, newest, highres, absurdres, very aesthetic`
   - 接英文自然语言整段描述或 Danbooru 风格标签（如 `1girl, black hair, ...`）
3. 可选 LoRA：节点 5 置 True 启用节点 4 的 Anima LoRA（默认关闭）
4. 图生图（可选）：节点 20 上传参考图；保留纯黑占位图则为文生图
5. Agent 对接：comfy 插件配置 `workflowPath` 指向本文件，`promptNodeId: 8`，`promptInputName: value`

## 注意

- Nova-AM 走自然语言提示词，或 Danbooru 标签与自然语言混合
- 参考图节点 20 默认是纯黑占位图，用于区分文生图 / 图生图
- 分辨率由节点 11 固定为 1280×1024，改画幅请改这里
# 语音工作流（voice-qwen.json）

适配模型：**Qwen3-TTS-12Hz-1.7B-CustomVoice**（本地部署的 Qwen3 TTS，含 instruct 情感指令控制）

## 节点结构

| 节点 | 类型 | 作用 |
|---|---|---|
| 1 | Qwen3TTSEngineNode | TTS 引擎：加载 Qwen3-TTS 模型，voice_preset=Serena，中文，**instruct 情感指令**（默认：连声浪叫、鼻音哭腔破音） |
| 2 | UnifiedTTSTextNode | **台词输入口（text）**：含分块（400字/块）、缓存、seed |
| 3 | SaveAudioAdvanced | 输出 opus（128k，前缀 audio/voice） |
| 4 | PreviewAny | 预览 |

## 使用方法

1. ComfyUI 安装 Qwen3-TTS 自定义节点，下载模型 `Qwen3-TTS-12Hz-1.7B-CustomVoice`
2. 台词写入节点 **2 的 text**（对应 SKILL 语音流程中的"纯台词，<300字符"）
3. 情感风格在节点 **1 的 instruct** 调整（如：撒娇/哭腔/喘息等自然语言描述）
4. 语色在节点 1 的 voice_preset 切换（默认 Serena）

## 注意

- `runtime_mode` 默认 Shared Runtime（⚠️ 开头为正常显示，非错误）
- 分块参数 max_chars_per_chunk=400，台词较长时自动切分并 100ms 静音衔接
- enable_audio_cache=true：相同台词+参数命中缓存，重复生成零耗时

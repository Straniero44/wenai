# ComfyUI Workflow 说明

本目录为二次元 3D 生图工作流，包含两个版本（`nsfw-3dA-tag-v1.0.json` = 标签版 / `nsfw-3dA-nl-v1.0.json` = 自然语言版；nl 版暂以 `nsfw-anime-nl-v2.0.json` 为底稿，待替换为 3D 专用工作流后更名）。

---

# 生图工作流 3dA tag v1.0（nsfw-3dA-tag-v1.0.json）

> **当前使用版本（二次元 3D 标签版）**。

适配模型：**Nova Anime3D XL**（Nova3DCGILV9.safetensors）

## 节点结构

| 节点 | 类型 | 作用 |
|---|---|---|
| 1 | CheckpointLoaderSimple | 加载 Nova3DCGILV9 主模型 |
| 18 | PrimitiveString | 画风前缀（`@asanagi, 3D, rendered`） |
| **17** | StringConcatenate | **正面提示词拼接（string_b 为提示词输入口）** |
| 173 / 174 | easy pipeIn / easy pipeEdit | 正向条件编码（A1111 BREAK 分段解析） |
| 3 | CLIPTextEncode | 负向条件编码（内置质量/结构/画风负面词） |
| 4 | EmptyLatentImage | 画布：1280×1024 |
| 5 | KSampler | 采样：euler_ancestral / normal，25 步，CFG 4 |
| 6 | VAEDecode | 解码 |
| 7 | SaveImage | 输出（前缀 nsfw-anime/nsfw-img） |
| 19~23 | 图像输入组 | 图生图入口（不连入时走文生图） |

## 使用方法

1. 导入 JSON 到你的 ComfyUI，确保已下载：Nova3DCGILV9 主模型，并已安装 `comfyui-easy-use` 插件（用于 `easy pipeIn` / `easy pipeEdit` 的 `BREAK` 分段解析）
2. 正面提示词写入节点 **17 的 string_b**（会自动拼接节点 18 的画风前缀）：
   - 固定开头：`masterpiece, best quality, amazing quality, very aesthetic, high resolution, ultra-detailed, absurdres, newest, scenery, 3D, rendered`
   - 接 Danbooru 风格标签（如 `1girl, black hair, ...`）；多人场景支持大写 `BREAK` 分块防特征混淆
3. 负面提示词已内置在节点 3，一般无需修改
4. Agent 对接：comfy 插件配置 `workflowPath` 指向本文件，`promptNodeId: 17`，`promptInputName: string_b`

## 注意

- 主模型文件名需与本机 models 目录一致，缺失就在节点 1 替换
- 分辨率在节点 4 调整；3D 渲染推荐 1024~1536 区间
- 3D 风格避免写实照片类提示词，不使用 photorealistic / realistic / skin texture 之类

---

# 生图工作流 3dA nl v1.0（nsfw-3dA-nl-v1.0.json）

> **自然语言版（二次元 3D）**：节点结构沿用 `nsfw-anime-nl-v2.0.json`，待 3D 专用工作流就绪后替换并更名。

适配模型：**Nova Anime3D XL**

## 节点结构

| 节点 | 类型 | 作用 |
|---|---|---|
| 1 | UNETLoader | 加载 Nova Anime 3D 主模型 |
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

1. 导入 JSON 到你的 ComfyUI，确保已下载：Nova Anime 3D 主模型、Qwen3-0.6B 文本编码器、Qwen-Image VAE；需要时再装 LoRA
2. 正面提示词写入节点 **8 的 value**（会自动拼接节点 18 的画风后缀）：
   - 固定开头：`masterpiece, best quality, score_9, score_8, score_7, year 2025, newest, highres, absurdres, very aesthetic`
   - 接英文自然语言整段描述或 Danbooru 风格标签（如 `1girl, black hair, ...`）
3. 可选 LoRA：节点 5 置 True 启用节点 4 的 Anima LoRA（默认关闭）
4. 图生图（可选）：节点 20 上传参考图；保留纯黑占位图则为文生图
5. Agent 对接：comfy 插件配置 `workflowPath` 指向本文件，`promptNodeId: 8`，`promptInputName: value`

## 注意

- 走自然语言提示词，或 Danbooru 标签与自然语言混合
- 参考图节点 20 默认是纯黑占位图，用于区分文生图 / 图生图
- 分辨率由节点 11 固定为 1280×1024，改画幅请改这里
- **当前文件仍为 `nsfw-anime-nl-v2.0.json`，3D 专用模板就绪后替换并更名为 `nsfw-3dA-nl-v1.0.json`**

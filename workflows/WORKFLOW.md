# ComfyUI Workflow 说明

本目录包含两类工作流：

- **3dA 生图工作流**（`nsfw-3dA-tag-v1.0.json` = 标签版 / `nsfw-3dA-nl-v1.0.json` = 自然语言版）：供本分支 `SKILL.*.md` 对接使用，直接生成二次元 3D 图。
- **aTo3D 二次元转 3D 工具流**（`nsfw-aTo3D-tag-v1.0.json` / `nsfw-aTo3D-nl-v1.0.json`）：**不供 SKILL 对接使用**，工作流自带二次元图生成部分：先生成/重绘二次元底图，再转换为 3D 渲染图。
- **3dR 真人 3D 生图工作流**（`nsfw-3dR-v1.0.json`）：供 `SKILL.3dR.md` 对接使用，MOSS Image 出真人底图并叠加 Blender3D 渲染 LoRA，再由 Krea2 Turbo 做换头/换脸修正。

---

# 生图工作流 3dA tag v1.0（nsfw-3dA-tag-v1.0.json）

> **当前使用版本（二次元 3D 标签版）**。

适配模型：**Nova Anime3D XL**

## 节点结构

| 节点 | 类型 | 作用 |
|---|---|---|
| 1 | CheckpointLoaderSimple | 加载 Nova Anime3D XL 主模型 |
| 18 | PrimitiveString | 画风前缀（`@asanagi, 3D, rendered`） |
| **17** | StringConcatenate | **正面提示词拼接（string_b 为提示词输入口）** |
| 173 / 174 | easy pipeIn / easy pipeEdit | 正向条件编码（A1111 BREAK 分段解析） |
| 3 | CLIPTextEncode | 负向条件编码（内置质量/结构/画风负面词） |
| 4 | EmptyLatentImage | 画布：1280×1024 |
| 5 | KSampler | 采样：euler_ancestral / normal，25 步，CFG 4 |
| 6 | VAEDecode | 解码 |
| 7 | SaveImage | 输出（前缀 nsfw-anime/nsfw-img-3d） |
| 19~23 | 图像输入组 | 图生图入口（不连入时走文生图） |

## 使用方法

1. 导入 JSON 到你的 ComfyUI，确保已下载：Nova Anime3D XL 主模型，并已安装 `comfyui-easy-use` 插件（用于 `easy pipeIn` / `easy pipeEdit` 的 `BREAK` 分段解析）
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

> **自然语言版（二次元 3D）**。

适配模型：**Nova 3DCG AM**

## 节点结构

| 节点 | 类型 | 作用 |
|---|---|---|
| 1 | UNETLoader | 加载 Nova 3DCG AM 主模型 |
| 2 | CLIPLoader | 加载 Anima 文本编码器 Qwen3-0.6B（type stable_diffusion） |
| 3 | VAELoader | 加载 Anima 专用 16 通道 VAE（qwen_image_vae） |
| 4 / 5 / 6 / 7 | LoraLoader / PrimitiveBoolean / ComfySwitchNode ×2 | 可选 Anima LoRA 及模型/CLIP 开关（默认关闭） |
| 8 | PrimitiveStringMultiline | **正面提示词输入口**（默认示例描述，可整段替换） |
| 9 | PrimitiveStringMultiline | 负面提示词（质量/结构/画风负面词，已内置） |
| 18 | PrimitiveStringMultiline | 画风后缀（`@asanagi, 3D, rendered`） |
| 19 | StringConcatenate | 拼接正面提示词（A + B） |
| 20 / 21 / 22 / 23 / 24 | LoadImage / ImageBatchFilter / VAEEncode / easy mathString / easy ifElse | 参考图检测与 Latent 切换（纯黑占位图=文生图，上传图=图生图） |
| 11 | EmptyLatentImage | 空 Latent 画布：1280×1024 |
| 12 / 13 | CLIPTextEncode | 正 / 负条件编码 |
| 14 | KSampler | 采样：euler_ancestral / normal，25 步，CFG 5 |
| 15 | VAEDecode | 解码 |
| 16 | SaveImage | 输出（前缀 nsfw-anime/nsfw-img-3d） |

## 使用方法

1. 导入 JSON 到你的 ComfyUI，确保已下载：Nova 3DCG AM 主模型、Qwen3-0.6B 文本编码器、Qwen-Image VAE；需要时再装 LoRA
2. 正面提示词写入节点 **8 的 value**（会自动拼接节点 18 的画风后缀）：
   - 固定开头：`masterpiece, best quality, score_9, score_8, score_7, year 2025, newest, highres, absurdres, very aesthetic, 3d, rendered, cgi`
   - 接英文自然语言整段描述或 Danbooru 风格标签（如 `1girl, black hair, ...`）
3. 可选 LoRA：节点 5 置 True 启用节点 4 的 Anima LoRA（默认关闭）
4. 图生图（可选）：节点 20 上传参考图；保留纯黑占位图则为文生图
5. Agent 对接：comfy 插件配置 `workflowPath` 指向本文件，`promptNodeId: 8`，`promptInputName: value`

## 注意

- 走自然语言提示词，或 Danbooru 标签与自然语言混合
- 参考图节点 20 默认是纯黑占位图，用于区分文生图 / 图生图
- 分辨率由节点 11 固定为 1280×1024，改画幅请改这里
- 3D 风格避免写实照片类提示词，不使用 photorealistic / realistic / skin texture 之类

---

---

# 生图工作流 3dR v1.0（nsfw-3dR-v1.0.json）

> **真人 3D 版**，供 `SKILL.3dR.md` 对接使用。

适配：**MOSS Image**（真人底图 + Blender3D 渲染 LoRA）+ **Krea2 Turbo**（换头/换脸一致性修正）

## 流程（两段式，输出两张图）

1. **真人 3D 底图（MOSS）**：LoadImage（节点 76，默认真人参考图）→ 可选 TextGenerate 扩写提示词 → MOSS Image KSampler（节点 18:7，12 步 / CFG 1）+ MOSS NSFW LoRA（0.7）+ Blender3D 渲染 LoRA（0.8）→ 输出 `nsfw-real/image-mt-3d`
2. **换头/换脸修正（Krea2）**：以 MOSS 结果为第一图、节点 76 为第二图 → Krea2EditGroundedEncode（节点 78 选 head_swap / face_swap）→ Krea2 Turbo KSampler（节点 75:73，8 步 / CFG 1）→ 输出 `nsfw-real/image-kt-3d`

## 节点结构（关键）

| 节点 | 类型 | 作用 |
|---|---|---|
| 19 | ResolutionSelector | 画幅：3:4，约 1MP，16 对齐 |
| 76 | LoadImage | 真人参考图（默认 aria-real.jpg） |
| 85 | PrimitiveStringMultiline | 正面提示词输入口 |
| 86 | PrimitiveStringMultiline | 负向提示词（`@blender`） |
| 18:11 / 18:16 | TextGenerate / ComfySwitchNode | 可选提示词扩写（默认关闭） |
| 18:1 / 18:2 / 18:3 | UNETLoader / CLIPLoader / VAELoader | MOSS Image + Qwen3.5 9B + Flux2 VAE |
| 18:37 / 18:87 | LoraLoaderModelOnly | MOSS NSFW LoRA（0.7）/ Blender3D 渲染 LoRA（0.8） |
| 18:7 | KSampler | 12 步 / CFG 1 / euler / simple |
| 18:8 | VAEDecode | MOSS 结果 → `nsfw-real/image-mt-3d` |
| 81 / 82 / 78 | PrimitiveStringMultiline ×2 / ComfySwitchNode | 换头（head_swap）/ 换脸（face_swap）提示切换 |
| 75:64 / 75:65 / 75:66 / 75:67 | UNETLoader / LoraLoaderModelOnly / CLIPLoader / VAELoader | Krea2 Turbo + identity edit LoRA + Qwen3-VL 4B + Qwen-Image VAE |
| 75:70 / 75:71 / 75:72 | Krea2EditGroundedEncode ×2 / Krea2EditModelPatch | 正/负条件与编辑模型补丁 |
| 75:73 | KSampler | 8 步 / CFG 1 / euler / simple |
| 75:83 | ComfySwitchNode | kt 输出选择（默认 False = MOSS 结果，True = Krea2 结果） |
| 9 / 77 | SaveImage | `nsfw-real/image-mt-3d` / `nsfw-real/image-kt-3d` |

## 使用方法

1. 导入 JSON，确认模型：MOSS Image、Qwen3.5 9B、Flux2 VAE、MOSS NSFW LoRA、Blender3D 渲染 LoRA、Krea2 Turbo、identity edit LoRA、Qwen3-VL 4B、Qwen-Image VAE
2. 节点 85 写真人写实提示词；节点 86 为负向（`@blender`）
3. 节点 76 上传真人参考图（用于换头/换脸）
4. 节点 78 选 head_swap / face_swap；节点 75:83 选最终 kt 输出（MOSS / Krea2）
5. Agent 对接：`SKILL.3dR.md`，提示词写节点 85

---

# 二次元转 3D 工具流 · aTo3D tag v1.0（nsfw-aTo3D-tag-v1.0.json）

> **独立工具流，不供本分支 `SKILL.*.md` 对接使用**。用途：自带二次元图生成部分——先按标签风格生成/重绘二次元底图，再转换为 3D 渲染图。

适配：第一段 **WAI Nsfw Illustrious 17（+ asanagi LoRA）** 出二次元底图；第二段 **Qwen-Image 2.1 Turbo** 转 3D。

## 流程（两段式，一次运行输出两张图）

1. **二次元底图（工作流自带生成）**：默认按提示词文生图（节点 19 可选上传参考图做图生图）→ KSampler（节点 5，28 步 / CFG 5.5 / euler_ancestral）→ 输出 `nsfw-anime/nsfw-img`
2. **3D 转换**：底图缩放至约 1MP → TextEncodeQwenImage21（节点 180，固定英文转换提示）→ Qwen-Image 2.1 Turbo KSampler（节点 182，8 步 / CFG 1 / euler / simple）→ 输出 `nsfw-anime/nsfw-img-3d`

## 节点结构（关键）

| 节点 | 类型 | 作用 |
|---|---|---|
| 1 / 13 | CheckpointLoaderSimple / LoraLoader | WAI Nsfw Illustrious 17 + asanagi LoRA（0.5 / 0.5） |
| 18 | PrimitiveString | 画风前缀 `asanagi style` |
| 17 | StringConcatenate | 第一段正面提示词拼接（string_b 为输入口） |
| 19~23 | LoadImage / VAEEncode / ImageBatchFilter / easy mathString / easy ifElse | 输入图检测（空图=文生图，有图=图生图） |
| 5 | KSampler | 28 步 / CFG 5.5 / euler_ancestral / normal |
| 7 | SaveImage | 二次元底图 `nsfw-aTo3D/2d-raw` |
| 177 / 178 / 179 | UNETLoader / CLIPLoader / VAELoader | Qwen-Image 2.1 Turbo + qwen3vl_8b + Qwen-Image 2.1 VAE |
| 180 | TextEncodeQwenImage21 | 固定 3D 转换提示（保持构图/姿势/特征不变，重渲染 3D 质感） |
| 182 | KSampler | 8 步 / CFG 1 / euler / simple |
| 184 | ImageCompare | 2D / 3D 对比预览 |
| 185 | SaveImage | 3D 输出 `nsfw-anime/nsfw-img-3d` |

## 使用方法

1. 导入 JSON，确认模型齐全：WAI Nsfw Illustrious 17、asanagi LoRA、Qwen-Image 2.1 Turbo、qwen3vl_8b、Qwen-Image 2.1 VAE；并安装 `comfyui-easy-use`
2. 第一段默认按提示词生成二次元底图；需要时在节点 19 上传参考图做图生图
3. 第一段提示词写入节点 **17 的 string_b**（人物/场景/动作标签），会自动拼接节点 18 的 `asanagi style`
4. 第二段转换提示固定在节点 180，一般无需修改
5. 运行后同时得到 `2d-raw` 与 `3d-tag` 两张图

## 注意

- **本文件不属于 skill 生图流程**：`SKILL.3dA.tag.md` / `SKILL.3dA.nl.md` 的规则只对应 3dA tag / 3dA nl
- 第一段负责生成/统一二次元底图，第二段负责忠实转 3D（转换提示强调保持构图与特征不变）
- 主模型与转换模型文件名需与本机 models 目录一致

---

# 二次元转 3D 工具流 · aTo3D nl v1.0（nsfw-aTo3D-nl-v1.0.json）

> **独立工具流，不供本分支 `SKILL.*.md` 对接使用**。用途：自带二次元图生成部分——先按自然语言风格生成/重绘二次元底图，再转换为 3D 渲染图。

适配：第一段 **NovaAnimeAM（+ Asanagi Anima LoRA）** 出二次元底图；第二段 **Qwen-Image 2.1 Turbo** 转 3D。

## 流程（两段式，一次运行输出两张图）

1. **二次元底图（工作流自带生成）**：默认按提示词文生图（节点 20 可选上传参考图做图生图）→ KSampler（节点 14，28 步 / CFG 4.5 / euler_ancestral）→ 输出 `nsfw-anime/nsfw-img`
2. **3D 转换**：底图缩放至约 1MP → TextEncodeQwenImage21（节点 31，固定英文转换提示）→ Qwen-Image 2.1 Turbo KSampler（节点 33，8 步 / CFG 1 / euler / simple）→ 输出 `nsfw-anime/nsfw-img-3d`

## 节点结构（关键）

| 节点 | 类型 | 作用 |
|---|---|---|
| 1 / 2 / 3 | UNETLoader / CLIPLoader / VAELoader | NovaAnimeAM + qwen_3_06b_base + Anima VAE |
| 4 / 5 / 6 / 7 | LoraLoader / PrimitiveBoolean / ComfySwitchNode ×2 | 可选 Asanagi Anima LoRA（默认关闭） |
| 8 | PrimitiveStringMultiline | **第一段正面提示词输入口** |
| 9 | PrimitiveStringMultiline | 第一段负面提示词 |
| 18 | PrimitiveStringMultiline | 画风后缀 `@asanagi` |
| 19 | StringConcatenate | 拼接正面提示词 |
| 20~24 | LoadImage / ImageBatchFilter / VAEEncode / easy mathString / easy ifElse | 输入图检测（空图=文生图，有图=图生图） |
| 14 | KSampler | 28 步 / CFG 4.5 / euler_ancestral / normal |
| 16 | SaveImage | 二次元底图 `nsfw-anime/nsfw-img` |
| 28 / 29 / 30 | UNETLoader / CLIPLoader / VAELoader | Qwen-Image 2.1 Turbo + qwen3vl_8b + Qwen-Image 2.1 VAE |
| 31 | TextEncodeQwenImage21 | 固定 3D 转换提示（保持构图/姿势/特征不变） |
| 33 | KSampler | 8 步 / CFG 1 / euler / simple |
| 35 | ImageCompare | 2D / 3D 对比预览 |
| 36 | SaveImage | 3D 输出 `nsfw-anime/nsfw-img-3d` |

## 使用方法

1. 导入 JSON，确认模型齐全：NovaAnimeAM、qwen_3_06b_base、Anima VAE、Qwen-Image 2.1 Turbo、qwen3vl_8b、Qwen-Image 2.1 VAE；需要时再装 LoRA
2. 第一段默认按提示词生成二次元底图；需要时在节点 20 上传参考图做图生图
3. 第一段提示词写入节点 **8 的 value**，自动拼接节点 18 的 `@asanagi`
4. 第二段转换提示固定在节点 31，一般无需修改
5. 运行后同时得到 `2d-raw` 与 `3d-nl` 两张图

## 注意

- **本文件不属于 skill 生图流程**：`SKILL.3dA.tag.md` / `SKILL.3dA.nl.md` 的规则只对应 3dA tag / 3dA nl
- 横向构图或不同画幅可改节点 11 的空 Latent（默认 1280×1024）
- 主模型与转换模型文件名需与本机 models 目录一致

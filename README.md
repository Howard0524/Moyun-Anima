# Moyun-Anima（水墨古风）

[![Release](https://img.shields.io/github/v/release/Howard0524/Moyun-Anima?color=success&label=release)](https://github.com/Howard0524/Moyun-Anima/releases/latest)
[![License](https://img.shields.io/badge/license-NonCommercial%20%2B%20Attribution-blue)](LICENSE)
[![Base](https://img.shields.io/badge/base-Anima%20DiT%202B-black)](https://huggingface.co/circlestone-labs/Anima)
[![Size](https://img.shields.io/badge/weights-175%20MB-informational)](https://github.com/Howard0524/Moyun-Anima/releases/download/v5.1/Moyun_Anima_v5.1.safetensors)

基于 **Anima-Base v1.0**（CircleStone Labs，DiT 2B）训练的水墨画风 LoRA。
学的是**画风**，不是角色 —— 换任何人物、任何题材都能套上这套「墨线 + 墨染 + 矿物色点彩 + 大面积留白」。

## 版本与触发词

| 版本 | 文件 | 触发词 | 状态 |
|---|---|---|---|
| v1 | `Moyun-Anima-v1.safetensors` | `jpmnotext` | 已发布 |
| v2 | `Moyun-Anima-v2.safetensors` | `moyun` | 已发布 |
| v3 | `Moyun-Anima-v3.safetensors` | `moyun` | 已发布（压制网点白点） |
| v5 | `Moyun_Anima_v5.safetensors` | `moyun` | 画风浓度与 v3 同级，文字关联弱化 |
| **v5.1** | **`Moyun_Anima_v5.1.safetensors`** | **`moyun`** | **推荐（风格定型版：新增人物质感层与权重硬规则）** |

触发词写死在权重里，换触发词必须重训。

## v5.1 更新了什么

**权重与 v5 完全相同**（同为 183605944 字节、SHA256 `ca25dbb7…397d1ac9`），版本号升级的原因是**风格定义固化了**。

### v5 阶段（权重侧）做了什么

只改了一件事：**caption 里删掉「画面该有文字」的 16 类标签**。训练图沿用 v3 那批压过网点的，rank 32 / alpha 16 / lr 2e-5 / 10 epoch 逐项对齐。所以画风浓度与 v3 一致，只是文字关联更弱。

| 项 | v3 | v5 |
|---|---|---|
| 训练图 | 261 页压网点 | 完全相同 |
| caption 平均标签数 | 26.8 | 26.2 |
| 内容词（hanfu / 建筑 / 道具） | 保留 | 全部保留 |
| rank / alpha / lr / epoch | 32 / 16 / 2e-5 / 10 | 完全相同 |
| 末轮 avr_loss | 0.117 | 0.117 |

中途试过的 v4（裁边 8% + 删 50 类内容词 + rank 16 + lr 减半 + 6 epoch）画风掉太多，已弃用未发布。

### v5.1 阶段（风格侧）定了什么

**一、人物质感层。** 没有它，场景是水墨淡彩、人物却走厚涂写实：皮肤带渐变高光、男性肌肉一条条画清楚。加了下面前缀，人物被压回「墨线勾轮廓 + 平涂色块」：

```
(ink outline:1.4), (clean lineart:1.35), (lineart:1.35),
(flat coloring:1.35), (flat color:1.3), (minimal shading:1.3),
(two tone shading:1.25), (cel shading:1.2), (comic style:1.2)
```

配套负向：`(realistic skin:1.5), (3d render:1.45), (photorealistic:1.45), (detailed musculature:1.4), (muscle definition:1.35), (realistic anatomy:1.3), (airbrushed:1.35), (gradient shading:1.35), (glossy skin:1.35), (subsurface scattering:1.3)`

**二、内容词权重上限 1.35。** 这是硬限。画风词最低 1.2、中位约 1.32，内容词一旦高过这个量级，人物立刻从「线稿平涂」滑向「厚涂写实」。

实测：把 `(dudou:1.7)`、`(anal plug:1.75)`、`(hoodie:1.65)` 写进提示词，人物会变成带渐变高光的厚涂人体，与场景的水墨淡彩完全脱节。钳到 1.35 后同一 seed 重跑，人物回到线稿平涂。

**三、二次采样 denoise 0.35。** 不是 0.45 —— 0.45 会把人物重新采成厚涂。

### v5.1 仍未解决的两项

| 问题 | 出现率 | 说明 |
|---|---|---|
| 题字 / 朱印 | 随机四张里三张 | 负向压到 1.7–1.8 仍漏，古风竖构图留白大时最明显。靠后处理擦除或裁边 |
| 手部畸形 | 四张里一张（高举手势） | 训练集手部样本少。避开高举手势可降低概率，根治要靠数据 |

## 下载

| 方式 | 操作 | 说明 |
|---|---|---|
| **直链（推荐）** | **[⬇ Moyun_Anima_v5.1.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v5.1/Moyun_Anima_v5.1.safetensors)** | 当前版本，风格定型 |
| v5 直链 | [Moyun_Anima_v5.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v5.1/Moyun_Anima_v5.1.safetensors) | 与 v5.1 同权重，旧版本号 |
| v3 直链 | [Moyun-Anima-v3.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v3/Moyun-Anima-v3.safetensors) | 画风浓度基准 |
| v2 直链 | [Moyun-Anima-v2.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v2/Moyun-Anima-v2.safetensors) | 未压网点 |
| v1 直链 | [Moyun-Anima-v1.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v1/Moyun-Anima-v1.safetensors) | 旧版，触发词 `jpmnotext` |
| git clone | `git clone https://github.com/Howard0524/Moyun-Anima.git` | v1/v2 在仓库内（LFS），v3/v5/v5.1 只走 Release |

下载后放进 `ComfyUI/models/loras/`。

**体积与校验**

| 版本 | 字节数 | SHA256 |
|---|---|---|
| **v5.1** | **183605944** | `ca25dbb787fe12531e2ef5b93fbfc6effb6067fe3c1d4d74dca3a575397d1ac9` |
| v5 | 183605944 | 同上（v5.1 与 v5 字节完全一致） |
| v3 | 183605944 | 见 v3 Release 页 |
| v2 | 183605936 | `f71417ece8d27765…` |
| v1 | 183605952 | `31029cee15916e3d…` |

### 用 git clone 的，必须先装 Git LFS

仓库里 v1/v2 走 Git LFS。**不装 Git LFS 直接 clone，拿到的只是 134 字节的指针文件**，ComfyUI 加载会报错。

```bash
winget install GitHub.GitLFS      # Windows
brew install git-lfs              # macOS
sudo apt install git-lfs          # Debian / Ubuntu

git lfs install
git clone https://github.com/Howard0524/Moyun-Anima.git
```

只有 134 字节就是没拉下来，进仓库目录跑 `git lfs pull`。v3/v5/v5.1 不在仓库内，从 Release 页直接下。

### 下载慢 / 打不开

GitHub 国内直连常常只有几十 KB/s，175 MB 要下很久。三选一：

- 挂代理后再点直链
- 给直链加加速前缀，例如 `https://ghproxy.net/` + 上面的 Release 直链
- 让能下的人下完直接传你，传坏了用上面的 SHA256 校验

---

## 基础风格骨架（v5.1 定型）

没有特殊要求时一律用这一套。前半段管画风与场景，后半段管人物质感，缺一段就会脱节。

```
moyun, 1girl, (artistic:1.35), (fine art:1.25), (elegant composition:1.3),
(negative space:1.45), (minimal composition:1.25), (expressive brush strokes:1.45),
(dry brush:1.3), (ink texture:1.3), (ink and color wash:1.45),
(limited palette:1.35), (subtle colors:1.3), (elegant pose:1.3),
(ink outline:1.4), (clean lineart:1.35), (lineart:1.35),
(flat coloring:1.35), (flat color:1.3), (minimal shading:1.3),
(two tone shading:1.25), (cel shading:1.2), (comic style:1.2),
<内容词，全部 1.2–1.35>, <姿态词>, upper body | full body
```

### 写法铁律

| 条 | 规则 |
|---|---|
| 长度 | 目标 100–180 字符，上限 250 |
| 画风词 | 占前 2/3，上面那串原样用，权重不许改 |
| **内容词权重上限** | **1.35**。需要强调时用同义词叠加，不加权重 |
| 内容词 | 全部 1.2–1.35；`hanfu` / `nude` 这类裸写不加权 |
| 构图词 | 结尾必须给 `upper body` 或 `full body` |
| 不许堆 | 禁叠 `ink wash painting:1.4` + `colored ink:1.35` + `mineral pigments:1.25` + `detailed face:1.3` + `artistic:1.3` + `elegant composition:1.3`（旧 art 前缀，画风会被稀释成平涂） |

### 白描平涂变体

线稿更硬、配色更少：

```
moyun, 1girl, (ink and color wash:1.45), (brush strokes:1.45), (flat coloring:1.25),
(lineart:1.25), (negative space:1.35), (simple background:1.25), <内容词>, upper body
```

表现：白纸/宣纸底、大面积留白、细墨线勾轮廓、枯笔飞白、色只作淡彩点染（红、青绿、金线），人物不铺满画面，背景基本不画。

### 明确排除

| 不要 | 原因 |
|---|---|
| 金碧重彩装饰画 | 盖掉笔触与留白，那是壁画材质语言 |
| 大片墨池 | `wet ink` / `ink bleeding` 造成，用 `dry brush` 替代 |
| 死鱼眼 | 不压 `half-closed eyes` 就是半睁无神 |
| 题款 / 朱印 / 招牌字 | 训练集遗留，负向组 + 后处理双重处理 |
| 人物白边 | LoRA 权重 > 0.9 且无白边负向时出现 |
| 细节词堆过量 | `intricate details:1.4` + `gold filigree` + `patterned silk` 齐上会崩成多脸拼贴 |

## 规格

| 项 | 值 |
|---|---|
| 文件 | `Moyun_Anima_v5.1.safetensors` |
| 底模 | `anima-base-v1.0.safetensors`（DiT）+ `qwen_3_06b_base`（TE）+ `qwen_image_vae`（VAE） |
| 触发词 | **`moyun`** |
| 网络 | LoRA rank **32** / alpha **16**（`networks.lora_anima`） |
| 张量数 | 840（覆盖 28 个 block 的 self/cross attn 的 q/k/v/out + mlp layer1/2） |
| 训练参数 | lr 2e-5 / AdamW8bit / sigmoid / discrete_flow_shift 1.0 / bf16 / unet-only / 10 epoch / seed 20261130 |
| 训练图 | 261 页（每页高频压制，保留 40%） |
| 体积 | 175 MB（183605944 字节） |
| 架构 | `anima-preview/lora`，键名 `lora_unet_blocks_*` —— **只认 Anima 基座**，挂 SDXL 会全键 not-loaded |

## 用法（ComfyUI）

```
UNETLoader(anima-base-v1.0) → LoraLoader(anima-turbo 1.0) → LoraLoader(Moyun_Anima_v5.1 0.85)
CLIPLoader(qwen_3_06b_base, type=stable_diffusion) → KSampler
VAELoader(qwen_image_vae)
```

**采样参数**：8 步 / CFG 1.5 / euler + simple（配 Anima Turbo LoRA）。
**LoRA 权重**：默认 **0.85**；到 0.9 画风更浓，但人物轮廓白边会明显一些。

### 采样路径：默认直出

**默认直出**（832×1216）—— 这是唯一默认，无条件走这条。**二次采样需要显式指令才用**（「用二次采样」「跑 hires」「要 1248 以上的大图」），没有指令时一律直出。

二次采样不是升级。同一 seed 对比实测：直出的笔触更粗、墨色更浓、留白更干净；二次采样会把粗笔触填实、给平涂加出渐变、在留白处长出杂点。

moyun 的风格是「粗笔触 + 大留白 + 纯色块」，这三样恰好都是第二遍 denoise 会削的，所以二次采样在这个画风上是减法。

需要它时（大画幅、补纹样细节）：第二遍 denoise 默认 **0.28**（不是 0.35，0.35 削笔触太明显）。

## 推荐提示词

### 基础（默认，照抄骨架）

骨架见上一节，内容词自己往后接，例如：

```
...（画风骨架）...
1girl, solo, hanfu, long black hair, hair bun, hair ornament,
standing, bamboo forest, mist, upper body
```

### 现代题材

```
...（画风骨架）...
1girl, solo, (white shirt:1.3), (pleated skirt:1.25),
standing, simple background, upper body
```

### 动态姿态

```
...（画风骨架）...
1girl, solo, hanfu, (dynamic pose:1.3), (flowing hair:1.25), dancing, full body
```

### 负向（建议全带上）

```
worst quality, low quality, lowres, blurry, bad anatomy, bad hands, extra digits,
fewer digits, 3d, realistic, photo,
(text:1.6), (chinese text:1.8), (calligraphy:1.7), (seal:1.7), (red seal:1.8),
(stamp:1.7), (signature:1.7), (kanji:1.6), (writing:1.6), (inscription:1.6),
(lettering:1.6), (vertical text:1.6), (brush writing:1.6), (watermark:1.6), (logo:1.5), scroll,
(screentone:1.6), (halftone:1.6), (dot pattern:1.5), (polka dot:1.4), speckle, stipple,
(paper grain:1.3), (dithering:1.4),
(ink splatter:1.5), (ink stain:1.5), (ink blot:1.4), black fluid, black liquid,
(speech bubble:1.6), (dialogue box:1.6), (comic panel:1.6), (panel border:1.6),
(frame border:1.5), (gutter:1.5),
(white outline:1.7), (white rim:1.6), (white stroke:1.6), (sticker border:1.5),
(white halo:1.5), (outline:1.3),
(signboard text:1.5), (shop sign text:1.5),
(multiple views:1.5), (split screen:1.45), (collage:1.45), (repeated face:1.45),
(multiple girls:1.3), (picture frame:1.4),
(half-closed eyes:1.4), (dead eyes:1.45), (blank stare:1.35), (empty eyes:1.35), (tareme:1.3),
(realistic skin:1.5), (3d render:1.45), (photorealistic:1.45), (detailed musculature:1.4),
(muscle definition:1.35), (realistic anatomy:1.3), (airbrushed:1.35), (gradient shading:1.35),
(glossy skin:1.35), (subsurface scattering:1.3)
```

六组：文字组、画质缺陷组（网点／黑墨／漫画页／白边／招牌字）、防拼贴组、死鱼眼组、**人物质感组**。
**留白是这套画风的主角，所以负向里不能有 `flat white background`** —— 那个词会把纸底压成灰底。

## 参数边界（实测）

| 项 | 安全区间 | 越界后果 |
|---|---|---|
| LoRA 权重 | **0.75–0.9** | ≥1.0 画面糊成墨块；≥0.9 人物轮廓白边明显 |
| `wet ink` / `ink bleeding` | **不加** | 一加就出大片墨池（地面、脚边） |
| `dry brush` | **1.2–1.3** | 更高会碎成斑点 |
| `intricate details` | **1.2–1.4** | 与 `gold filigree` + `patterned silk` 同时上 1.4 会崩成多脸拼贴 |
| `colored ink` + `ink and color wash` | **1.35–1.45** | 更高会盖掉墨线，退化成彩绘 |
| `tsurime` | **1.45–1.5** | 只对需要上挑眼型时用，非通用项 |

## 液体材质（成人向用途）

`pussy juice` 这类词单独写，训练集会把它画成墨 —— 因为训练图里液体只有墨色晕染一种语言。实测三组对照：

| 写法 | 结果 |
|---|---|
| 只写 `(pussy juice:1.4)` | 液体偏灰黑，接近墨 |
| `+ (clear fluid:1.4), (transparent liquid:1.35)` | **完全透明** |
| `+ (clear fluid:1.5), (transparent liquid:1.4), (liquid:1.3), (dripping:1.3)` | **完全透明，液量更多** |

必须同时写 `clear fluid` + `transparent liquid`，并保留负向里的 `black fluid / ink stain / ink blot`。

## 预览

以下全部用 v5 出图，纯文生图，未使用 ControlNet 或图生图。完整提示词见 [showcase/README.md](showcase/README.md)。

**动态 · 现代街道（奔跑俯冲）**

![动态现代](showcase/08_moyun_v5_dynamic_modern.png)

**动态 · 古建庭前（旋身舞袖）**

![动态古代](showcase/09_moyun_v5_dance_sleeves.png)

| 不知火舞 · 日式庭院 | 不知火舞 · 战斗架势 | 雪初音 · 民国校服抱书 |
|:---:|:---:|:---:|
| <img src="showcase/01_mai_japanese_garden.png" width="250"> | <img src="showcase/02_mai_fan_stance.png" width="250"> | <img src="showcase/04_miku_school_books.png" width="250"> |

| 水墨竹林握剑（v1） | 水墨竹林握剑（v2） |
|:---:|:---:|
| <img src="showcase/06_ink_sword_bamboo.png" width="250"> | <img src="showcase/07_moyun_v2_sample.png" width="250"> |

参数：8 步 / CFG 1.5 / euler + simple，`anima-turbo-lora-v0.2` @1.0 + 本 LoRA @0.90，832×1216（横图为 1216×832）。

## 已知限制

1. **文字残留未根除** —— v5 已把 caption 里的文字类标签删干净，负向也压到 1.5–1.8，但训练图本身就是带对话框与题款的漫画页，画面有大面积留白时仍有概率冒出竖排假字与朱印。彻底解决需要把训练图里的文字区域重新绘制，尚未做。
2. **液体材质需要显式引导** —— 见上「液体材质」一节，只写 `pussy juice` 会变墨。
3. 复杂动作（高踢腿、多人）人体结构不如 SDXL 稳 —— 需要更准解剖就用 SDXL 版自训练 LoRA。
4. 默认倾向成人向构图，非裸露用途请把 `nude / nipples / exposed breasts / nsfw` 加进负向。
5. 现代题材用竖版（832×1216）更稳；横版时纵深街道会把人物挤到一侧，另半张空掉。

## 许可

**非商业 + 署名**，全文见 [LICENSE](LICENSE)。

| | |
|---|---|
| ✅ 可以 | 免费下载使用、公开发布生成的图、修改、非商业场景再分发 |
| ❌ 不可以 | 商用（付费生成服务 / 商业素材库 / 付费整合包）、转售、去掉署名与许可 |

再分发请保留本仓库地址：<https://github.com/Howard0524/Moyun-Anima>

底模 Anima 的许可另行适用，两者需同时满足，见 [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima)。

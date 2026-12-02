# Moyun-Anima（水墨古风）

[![Release](https://img.shields.io/github/v/release/Howard0524/Moyun-Anima?color=success&label=release)](https://github.com/Howard0524/Moyun-Anima/releases/latest)
[![License](https://img.shields.io/badge/license-NonCommercial%20%2B%20Attribution-blue)](LICENSE)
[![Base](https://img.shields.io/badge/base-Anima%20DiT%202B-black)](https://huggingface.co/circlestone-labs/Anima)
[![Size](https://img.shields.io/badge/weights-175%20MB-informational)](https://github.com/Howard0524/Moyun-Anima/releases/download/v5/Moyun_Anima_v5.safetensors)

基于 **Anima-Base v1.0**（CircleStone Labs，DiT 2B）训练的水墨画风 LoRA。
学的是**画风**，不是角色 —— 换任何人物、任何题材都能套上这套「墨线 + 墨染 + 矿物色点彩 + 大面积留白」。

## 版本与触发词

| 版本 | 文件 | 触发词 | 状态 |
|---|---|---|---|
| v1 | `Moyun-Anima-v1.safetensors` | `jpmnotext` | 已发布 |
| v2 | `Moyun-Anima-v2.safetensors` | `moyun` | 已发布 |
| v3 | `Moyun-Anima-v3.safetensors` | `moyun` | 已发布（压制网点白点） |
| **v5** | **`Moyun_Anima_v5.safetensors`** | **`moyun`** | **推荐（画风浓度与 v3 同级，白边减少、文字关联弱化）** |

触发词写死在权重里，换触发词必须重训。

> **注意区分两个版本号**：上表是 **LoRA 权重版本**（换文件、要重训）。另有一个 **风格版本 v5.1**（见下文），它只是提示词与采样策略的打包，权重仍是 v5，**不需要重训**。

## v5 更新了什么

### 与 v3 的差异

v5 **没有**改训练图，也没有动超参 —— 图沿用 v3 那批压过网点的，rank 32 / alpha 16 / lr 2e-5 / 10 epoch 逐项对齐。唯一的改动在 **caption**：

| 项 | v3 | v5 |
|---|---|---|
| 训练图 | 261 页压网点 | **完全相同** |
| caption 平均标签数 | 26.8 | **26.2** |
| 删除的标签 | — | 只删文字类：`text / chinese text / speech bubble / comic / panel / border / frame / lettering / kanji / watermark / signature` 等 16 类 |
| 内容词（`hanfu` / `chinese clothes` / 建筑 / 道具） | 保留 | **全部保留** |
| rank / alpha / lr / epoch | 32 / 16 / 2e-5 / 10 | **完全相同** |
| 末轮 avr_loss | 0.117 | 0.117 |
| 训练耗时 | 1:09:21 | 1:11:24 |

为什么要这么改：caption 里那些「画面该有文字」的标签，会让触发词把「文字」也当成画风的一部分学到权重里。删掉这 16 类能减弱文字关联，同时不动内容词、不动超参，所以**画风浓度与 v3 保持一致**。

### v5 修掉的问题

| 问题 | 状态 |
|---|---|
| 背景规则小白点（漫画网点纸） | v3 已修，v5 保持 |
| 人物轮廓白色描边 | 减轻（配合权重 ≤0.9 + 白边负向组） |
| 画面文字（题款、朱印、招牌字） | **减弱但未根除**，仍需负向压制 + 后处理 |
| 液体被画成墨（`pussy juice` → 墨汁） | 未根治，靠正向 `clear fluid` + 负向 `black fluid` 压制，见下 |

### 一个被否决的方向（v4）

中途试过一版 v4：裁边 8% + caption 删掉 50 类内容词 + rank 降到 16 + lr 减半 + epoch 减到 6。
结果**画风浓度掉得太多**，与 v3 差距明显，已弃用，未发布。教训是：画风浓度来自训练配置本身，五个变量一起动就是伤画风。

## 画风六要素

这套 LoRA 的画风不是「古风」或「水墨」这种笼统说法，而是下面六条。少一条就会偏。

| 要素 | 表现 | 提示词 |
|---|---|---|
| 骨架 | 细墨线勾轮廓，边缘飞白枯笔 | `(brush strokes:1.45)` `(lineart:1.3)` `(dry brush:1.25)` `(ink texture:1.3)` |
| 明暗 | 靠墨染分层，不靠色块 | `(ink wash painting:1.4)` |
| 设色 | 矿物色点彩，鲜明但不铺满 | `(colored ink:1.35)` `(ink and color wash:1.4)` `(mineral pigments:1.25)` |
| 留白 | 大面积纸底，人物之外不填满 | `(negative space:1.25)` |
| 细节 | 纹样、掐丝、刺绣，**别堆过头** | `(intricate details:1.2~1.4)` `(gold filigree:1.25)` `(patterned silk:1.25)` |
| 五官 | 精细面部；丹凤眼按需 | `(detailed face:1.3)`；要上挑眼型时加 `(tsurime:1.45)` |

**明确排除**：金碧重彩装饰画（盖掉笔触与留白，那是壁画材质语言）、大片墨池（`wet ink` / `ink bleeding` 造成）、死鱼眼（不压 `half-closed eyes` 就是半睁无神）、题款朱印。

## 风格版本 v5.1（提示词层，不用重训）

`v5.1` 不是新的权重文件，而是**提示词 + 负向 + 采样策略**的版本号。权重仍是 `Moyun_Anima_v5.safetensors`，所以**不需要重新训练**——换参数就能拿到。

它解决一个具体问题：**场景是水墨淡彩，人物却滑向厚涂写实**（皮肤带渐变高光、男性肌肉一条条描清）。根因是画风词压不住内容词。

### 四项改动

| # | 改动 | 写法 |
|---|---|---|
| 1 | **人物质感层** | 前缀追加 `(ink outline:1.4), (clean lineart:1.35), (lineart:1.35), (flat coloring:1.35), (flat color:1.3), (minimal shading:1.3), (two tone shading:1.25), (cel shading:1.2), (comic style:1.2)` |
| 2 | **写实压制组** | 负向追加 `(realistic skin:1.5), (3d render:1.45), (photorealistic:1.45), (detailed musculature:1.4), (muscle definition:1.35), (realistic anatomy:1.3), (airbrushed:1.35), (gradient shading:1.35), (glossy skin:1.35), (subsurface scattering:1.3)` |
| 3 | **画风优先硬限** | 内容词权重 **≤ 1.35**。画风词最低 1.2、中位约 1.32，内容词一旦 ≥1.4 就压过画风主体区间，人物立刻变厚涂 |
| 4 | **彩色描边压制** | 负向追加 `(colored outline:1.45), (yellow outline:1.5)` |

### v5.1 完整前缀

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

### 强调元素时不加权重

要突出某个元素（服装、道具、体位）时，**用同义词叠加，不加权重**：

```
(anal plug:1.3), (jewel anal plug:1.3), (butt plug:1.3)   ← 对
(anal plug:1.75)                                          ← 错，会把人物拉成厚涂
```

### 二次采样

第一遍 832×1216 / steps 8 / denoise 1.0 → `LatentUpscaleBy` 1.5× → 第二遍 **denoise 0.35**。

0.45 会把人物重新采成厚涂，0.35 才守得住线稿平涂。

完整说明见 [STYLE-v5.1.md](STYLE-v5.1.md)。

## 下载

| 方式 | 操作 | 说明 |
|---|---|---|
| **直链（推荐）** | **[⬇ Moyun_Anima_v5.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v5/Moyun_Anima_v5.safetensors)** | 当前版本，触发词 `moyun` |
| v3 直链 | [Moyun-Anima-v3.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v3/Moyun-Anima-v3.safetensors) | 画风浓度基准 |
| v2 直链 | [Moyun-Anima-v2.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v2/Moyun-Anima-v2.safetensors) | 未压网点 |
| v1 直链 | [Moyun-Anima-v1.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v1/Moyun-Anima-v1.safetensors) | 旧版，触发词 `jpmnotext` |
| git clone | `git clone https://github.com/Howard0524/Moyun-Anima.git` | v1/v2 在仓库内（LFS），v3/v5 只走 Release |

下载后放进 `ComfyUI/models/loras/`。

**体积与校验**

| 版本 | 字节数 | SHA256 |
|---|---|---|
| v5 | **183605944** | `ca25dbb787fe12531e2ef5b93fbfc6effb6067fe3c1d4d74dca3a575397d1ac9` |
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

只有 134 字节就是没拉下来，进仓库目录跑 `git lfs pull`。v3 与 v5 不在仓库内，从 Release 页直接下。

### 下载慢 / 打不开

GitHub 国内直连常常只有几十 KB/s，175 MB 要下很久。三选一：

- 挂代理后再点直链
- 给直链加加速前缀，例如 `https://ghproxy.net/` + 上面的 Release 直链
- 让能下的人下完直接传你，传坏了用上面的 SHA256 校验

---

## 规格

| 项 | 值 |
|---|---|
| 文件 | `Moyun_Anima_v5.safetensors` |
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
UNETLoader(anima-base-v1.0) → LoraLoader(anima-turbo 1.0) → LoraLoader(Moyun_Anima_v5 0.85)
CLIPLoader(qwen_3_06b_base, type=stable_diffusion) → KSampler
VAELoader(qwen_image_vae)
```

**采样参数**：8 步 / CFG 1.5 / euler + simple（配 Anima Turbo LoRA）。
**LoRA 权重**：默认 **0.85**；到 0.9 画风更浓，但人物轮廓白边会明显一些。

## 推荐提示词

### 人像留白（最接近参考图的味道）

```
moyun, (detailed face:1.3), (brush strokes:1.45), (lineart:1.3), (ink texture:1.3),
(ink wash painting:1.4), (colored ink:1.4), (ink and color wash:1.45),
(mineral pigments:1.3), (negative space:1.45), (minimal composition:1.25),
(elegant pose:1.3), (artistic:1.35), (fine art:1.25),
1girl, solo, long black hair, hair bun, gold hairpin, hanfu, wide sleeves,
upper body
```

### 艺术感 / 鲜明设色（默认推荐）

```
moyun, (detailed face:1.3), (brush strokes:1.45), (lineart:1.3), (ink texture:1.3),
(ink wash painting:1.4), (colored ink:1.35), (ink and color wash:1.4),
(mineral pigments:1.25), (artistic:1.3), (elegant composition:1.3), (negative space:1.25),
1girl, solo, hanfu, wide sleeves, bamboo forest, mist, full body
```

### 动态姿态

```
moyun, (detailed face:1.3), (brush strokes:1.45), (lineart:1.3), (ink texture:1.3),
(ink wash painting:1.4), (colored ink:1.35), (ink and color wash:1.4),
(artistic:1.3), (dynamic pose:1.45), (action pose:1.4),
(flowing hair:1.35), (wind:1.3), (motion:1.3), (foreshortening:1.2),
1girl, solo, hanfu, wide sleeves, dancing, full body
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
(half-closed eyes:1.4), (dead eyes:1.45), (blank stare:1.35), (empty eyes:1.35), (tareme:1.3)
```

这套负向分五组：文字组、画质缺陷组（网点／黑墨／漫画页／白边／招牌字）、防拼贴组、死鱼眼组。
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

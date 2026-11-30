# MumuyInk-Anima-v1（水墨古风）

[![Release](https://img.shields.io/github/v/release/Howard0524/MumuyInk-Anima?color=success&label=release)](https://github.com/Howard0524/MumuyInk-Anima/releases/latest)
[![License](https://img.shields.io/badge/license-NonCommercial%20%2B%20Attribution-blue)](LICENSE)
[![Base](https://img.shields.io/badge/base-Anima%20DiT%202B-black)](https://huggingface.co/circlestone-labs/Anima)
[![Size](https://img.shields.io/badge/weights-175%20MB-informational)](https://github.com/Howard0524/MumuyInk-Anima/releases/download/v1/MumuyInk-Anima-v1.safetensors)

基于 **Anima-Base v1.0**（CircleStone Labs，DiT 2B）训练的古风水墨画风 LoRA。
学的是**画风**，不是角色 —— 换任何人物都能套上这套「写实人体 + 水墨笔触 + 低饱和古风」。

> 训练集 258 页本身含裸露页，**默认输出偏成人向，这就是它的用途**。本仓库放的 4 张预览图是 SFW 版，只用来展示画风，不代表模型只能出这些。

## 下载

| 方式 | 操作 | 说明 |
|---|---|---|
| **直链（推荐）** | **[⬇ MumuyInk-Anima-v1.safetensors（175 MB）](https://github.com/Howard0524/MumuyInk-Anima/releases/download/v1/MumuyInk-Anima-v1.safetensors)** | 点开即下，不用装任何工具 |
| git clone | `git clone https://github.com/Howard0524/MumuyInk-Anima.git` | 必须先装 Git LFS，见下 |

下载后放进 `ComfyUI/models/loras/`，文件大小必须是 **183605952 字节（175 MB）**。

### 用 git clone 的，必须先装 Git LFS

仓库里的大文件走 Git LFS。**不装 Git LFS 直接 clone，你拿到的只是一个 134 字节的指针文件**，ComfyUI 加载会报错或显示文件损坏。

```bash
# 1. 装 Git LFS（只需一次）
winget install GitHub.GitLFS      # Windows
brew install git-lfs              # macOS
sudo apt install git-lfs          # Debian / Ubuntu

# 2. 初始化后再克隆
git lfs install
git clone https://github.com/Howard0524/MumuyInk-Anima.git

# 3. 校验：必须正好 183605952 字节
ls -l MumuyInk-Anima-v1.safetensors
```

只有 134 字节就是 LFS 没拉下来，进仓库目录跑 `git lfs pull`。

SHA256：`31029cee15916e3db484f04ef7a76a129c7f60789cf3ea94cb7c79c55d6adece`

### 下载慢 / 打不开

GitHub 在国内直连常常只有几十 KB/s，175 MB 要下很久。三选一：

- 挂代理后再点直链
- 给直链加加速前缀，例如 `https://ghproxy.net/` + 上面的 Release 直链
- 让能下的人下完直接传你，传坏了用上面的 SHA256 校验

---

## 规格

| 项 | 值 |
|---|---|
| 文件 | `MumuyInk-Anima-v1.safetensors` |
| 底模 | `anima-base-v1.0.safetensors`（DiT）+ `qwen_3_06b_base`（TE）+ `qwen_image_vae`（VAE） |
| 触发词 | **`jpmnotext`** |
| 网络 | LoRA rank 32 / alpha 16（`networks.lora_anima`） |
| 训练数据 | 258 页古风彩墨漫画（每页裁边 8%，caption 剔除全部文字类标签） |
| 训练参数 | lr 2e-5 / AdamW8bit / sigmoid / discrete_flow_shift 1.0 / bf16 / unet-only / 8 epoch |
| 体积 | 175 MB |
| 显存 | 训练 6 GB / 推理 5 GB |

## 用法（ComfyUI）

```
UNETLoader(anima-base-v1.0) → LoraLoader(anima-turbo 1.0) → LoraLoader(MumuyInk-Anima-v1 0.9~1.05) → KSampler
CLIPLoader(qwen_3_06b_base, type=stable_diffusion)
VAELoader(qwen_image_vae)
```

**采样参数**：8 步 / CFG 1.5 / euler + simple（配 Anima Turbo LoRA）；不加 turbo 时 28–30 步 / CFG 4.5。

## 推荐提示词

### 基础（干净、无文字）

```
jpmnotext, 1girl, solo, long black hair, hair bun, gold hairpin,
hanfu, layered robe, wide sleeves, dark sash, holding sword,
bamboo forest, mist, ancient china,
front view, looking at viewer
```

### 加重水墨（推荐）

```
jpmnotext, 1girl, solo, long black hair, hair bun, gold hairpin,
hanfu, layered robe, wide sleeves, sash, holding sword,
bamboo forest, mist, ancient china,
front view, looking at viewer,
(monochrome:1.15), (anime coloring:1.35), ink wash, brush strokes, lineart, cel shading
```

### 负向

**A · 正常使用（默认，不压裸露）** —— 训练集里本来就有裸露页，这个 LoRA 就是往这个方向出图的：

```
worst quality, low quality, blurry, bad anatomy, bad hands, extra digits, fewer digits,
watermark, signature, text, (chinese text:1.6), (seal:1.5), (calligraphy:1.4)
```

**B · 复现本页预览图（SFW）** —— 下面那 4 张示例是按 SFW 抽的，要一模一样的效果就额外压这一组：

```
worst quality, low quality, blurry, bad anatomy, bad hands, extra digits, fewer digits,
watermark, signature, text, (chinese text:1.6), (seal:1.5), (calligraphy:1.4),
nsfw, nude, naked, nipples, areolae, topless, bottomless,
exposed breasts, exposed navel
```

> `nsfw, nude, …` 那一组**只用于让示例图不露**，不是这个 LoRA 的推荐负向。不加它才是正常玩法。

## 参数边界（实测）

| 项 | 安全区间 | 越界后果 |
|---|---|---|
| LoRA 权重 | **0.9–1.05** | ≥1.15 画面糊成墨块 |
| `(monochrome:x)` | **1.0–1.2** | ≥1.3 皮肤发灰、细节糊 |
| `ink wash` | **不加权重（1.0）** | ≥1.25 会把书法印章一起唤回来 |
| `ink splatter` | **≤1.1** | ≥1.2 墨点乱落在皮肤上 |

## 预览

**04 · 室内场景**（水墨感最强的一张）

![室内场景](preview/04_scene_set.png)

| 01 · 基础水墨全身 | 02 · 干净正面半身 | 03 · 重水墨 |
|:---:|:---:|:---:|
| <img src="preview/01_ink_gufeng.png" width="250"> | <img src="preview/02_clean_front.png" width="250"> | <img src="preview/03_ink_heavy.png" width="250"> |

`01` 全身基础构图 / `02` 干净正面半身（这张画风偏现代赛璐璐，不是纯水墨）/ `03` 重水墨（`monochrome:1.2` + `ink splatter`）/ `04` 室内场景。
全部为着装完整的出图，参数与 seed 见 [preview/PROMPTS.md](preview/PROMPTS.md)。

> **留意**：`01` 右下角、`03` 右上角各残留一块竖排书法字，是训练集页码文字被模型学进去的结果。负向压到 `(chinese text:1.6)` 仍会漏，出图时建议多抽几张或局部重绘。

## 已知限制

1. **文字 / 印章残留比预期顽固** —— 仓库这 4 张预览里 2 张（`01`、`03`）带竖排书法。负向 `(chinese text:1.6)` + `(seal:1.5)` 只能压低频率，画面有大面积留白时最容易漏出来。
2. 复杂动作（高踢腿、多人）时人体结构不如 SDXL 稳 —— 需要更准的解剖就用 `sdxl_jpmstyle`（同数据 SDXL 版）。
3. 需要场景锚点（`bamboo forest` / `paper screen` / `ancient china`）才能把古风味道拉满，只写 `couch` 会退回写实照片感。
4. **默认就往成人向走** —— 训练集 258 页里含裸露页，模型是照着学的。这是设计用途，不是缺陷；本页 4 张预览只是挑了着装完整的做画风展示。要 SFW 出图才用负向 B 那一组。

## 许可

**非商业 + 署名**，全文见 [LICENSE](LICENSE)。

| | |
|---|---|
| ✅ 可以 | 免费下载使用、公开发布生成的图、修改、非商业场景再分发 |
| ❌ 不可以 | 商用（付费生成服务 / 商业素材库 / 付费整合包）、转售、去掉署名与许可 |

再分发请保留本仓库地址：<https://github.com/Howard0524/MumuyInk-Anima>

底模 Anima 的许可另行适用，两者需同时满足，见 [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima)。

## 训练数据

258 页古风彩墨漫画（已裁边 8%、剔除文字类 caption 标签）。

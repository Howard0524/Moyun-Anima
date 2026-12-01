# Moyun-Anima（水墨古风）

[![Release](https://img.shields.io/github/v/release/Howard0524/Moyun-Anima?color=success&label=release)](https://github.com/Howard0524/Moyun-Anima/releases/latest)
[![License](https://img.shields.io/badge/license-NonCommercial%20%2B%20Attribution-blue)](LICENSE)
[![Base](https://img.shields.io/badge/base-Anima%20DiT%202B-black)](https://huggingface.co/circlestone-labs/Anima)
[![Size](https://img.shields.io/badge/weights-175%20MB-informational)](https://github.com/Howard0524/Moyun-Anima/releases/download/v1/Moyun-Anima-v1.safetensors)

基于 **Anima-Base v1.0**（CircleStone Labs，DiT 2B）训练的古风水墨画风 LoRA。
学的是**画风**，不是角色 —— 换任何人物都能套上这套「写实人体 + 水墨笔触 + 低饱和古风」。

## 版本与触发词

| 版本 | 文件 | 触发词 | 状态 |
|---|---|---|---|
| v1 | `Moyun-Anima-v1.safetensors` | `jpmnotext` | 已发布 |
| v2 | `Moyun-Anima-v2.safetensors` | `moyun` | 已发布 |
| v3 | `Moyun-Anima-v3.safetensors` | `moyun` | 已发布（推荐，压制网点白点） |

触发词写死在权重里，换触发词必须重训。v2 与 v1 同超参（rank 32 / alpha 16 / lr 2e-5 / 10 epoch / seed 20261130），只改触发词后复刻，训练末轮 avr_loss 0.124。
v3 在 v2 基础上重做了训练图：对每页做高频压制（原图拆低频与高频，重建时高频只保留 40%），压掉漫画网点纸与纸面颗粒 —— 那是背景出规则小白点的来源。超参与 v2 一致，末轮 avr_loss 0.117。**注意**：v3 不解决画面文字问题，书名号和对话框仍可能出现在画面边缘，出图时靠负向压制或后处理。

## 案例图

`showcase/` 下有七张全年龄案例图（不知火舞 3 张、雪初音 2 张、水墨竹林 2 张），
下方「预览」用的就是这批图，逐图完整提示词见 [`showcase/README.md`](showcase/README.md)。

## 下载

| 方式 | 操作 | 说明 |
|---|---|---|
| **直链（推荐）** | **[⬇ Moyun-Anima-v3.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v3/Moyun-Anima-v3.safetensors)** | 当前版本，触发词 `moyun`，压制网点白点 |
| v2 直链 | [Moyun-Anima-v2.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v2/Moyun-Anima-v2.safetensors) | 触发词 `moyun`，未压网点 |
| v1 直链 | [Moyun-Anima-v1.safetensors（175 MB）](https://github.com/Howard0524/Moyun-Anima/releases/download/v1/Moyun-Anima-v1.safetensors) | 旧版，触发词 `jpmnotext` |
| v3 权重 | 走 Release 分发（不进 Git 仓库，避免 LFS 大文件阻塞克隆） | 用上方的 v3 直链下载 |
| git clone | `git clone https://github.com/Howard0524/Moyun-Anima.git` | 必须先装 Git LFS，见下 |

下载后放进 `ComfyUI/models/loras/`。体积核对：v1 为 **183605952 字节**，v2 为 **183605936 字节**，v3 为 **183605944 字节**，均为 175 MB。

### 用 git clone 的，必须先装 Git LFS

仓库里的大文件走 Git LFS。**不装 Git LFS 直接 clone，你拿到的只是一个 134 字节的指针文件**，ComfyUI 加载会报错或显示文件损坏。

```bash
# 1. 装 Git LFS（只需一次）
winget install GitHub.GitLFS      # Windows
brew install git-lfs              # macOS
sudo apt install git-lfs          # Debian / Ubuntu

# 2. 初始化后再克隆
git lfs install
git clone https://github.com/Howard0524/Moyun-Anima.git

# 3. 校验：必须正好 183605952 字节
ls -l Moyun-Anima-v1.safetensors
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
| 文件 | `Moyun-Anima-v1/v2/v3.safetensors` |
| 底模 | `anima-base-v1.0.safetensors`（DiT）+ `qwen_3_06b_base`（TE）+ `qwen_image_vae`（VAE） |
| 触发词 | **`jpmnotext`**（v1）／**`moyun`**（v2） |
| 网络 | LoRA rank 32 / alpha 16（`networks.lora_anima`） |
| 训练参数 | lr 2e-5 / AdamW8bit / sigmoid / discrete_flow_shift 1.0 / bf16 / unet-only / 10 epoch |
| 体积 | 175 MB |
| 显存 | 训练 6 GB / 推理 5 GB |

## 用法（ComfyUI）

```
UNETLoader(anima-base-v1.0) → LoraLoader(anima-turbo 1.0) → LoraLoader(Moyun-Anima-v1 0.9~1.05) → KSampler
CLIPLoader(qwen_3_06b_base, type=stable_diffusion)
VAELoader(qwen_image_vae)
```

**采样参数**：8 步 / CFG 1.5 / euler + simple（配 Anima Turbo LoRA）；不加 turbo 时 28–30 步 / CFG 4.5。

## 推荐提示词

> 示例以 v2 的触发词 `moyun` 开头；用 v1 权重时换成 `jpmnotext`，其余不动。

### 基础（干净、无文字）

```
moyun, 1girl, solo, long black hair, hair bun, gold hairpin,
hanfu, layered robe, wide sleeves, dark sash, holding sword,
bamboo forest, mist, ancient china,
front view, looking at viewer
```

### 加重水墨（推荐）

```
moyun, 1girl, solo, long black hair, hair bun, gold hairpin,
hanfu, layered robe, wide sleeves, sash, holding sword,
bamboo forest, mist, ancient china,
front view, looking at viewer,
(monochrome:1.15), (anime coloring:1.35), ink wash, brush strokes, lineart, cel shading
```

### 负向（压制文字）

```
watermark, signature, text, (chinese text:1.6), (seal:1.5), (calligraphy:1.4)
```

画面留白处容易冒竖排书法与红印，不压会盖在人物边上。`(seal:1.5)` 压红印，`(calligraphy:1.4)` 压书法落款。

## 参数边界（实测）

| 项 | 安全区间 | 越界后果 |
|---|---|---|
| LoRA 权重 | **0.9–1.05** | ≥1.15 画面糊成墨块 |
| `(monochrome:x)` | **1.0–1.2** | ≥1.3 皮肤发灰、细节糊 |
| `ink wash` | **不加权重（1.0）** | ≥1.25 会把书法印章一起唤回来 |
| `ink splatter` | **≤1.1** | ≥1.2 墨点乱落在皮肤上 |

## 预览

以下全部用本 LoRA 出图，与发布版参数一致，**纯文生图**，未使用 ControlNet 或图生图。完整提示词见 [showcase/README.md](showcase/README.md)。

**不知火舞 · 日式庭院**（石板地、石灯笼、町屋瓦顶、障子门、枫树）

![不知火舞 · 日式庭院](showcase/01_mai_japanese_garden.png)

**不知火舞 · 战斗架势**

![不知火舞 · 战斗架势](showcase/02_mai_fan_stance.png)

| 不知火舞 · 三扇交错 | 雪初音 · 民国校服抱书 | 雪初音 · 云纹长裙 |
|:---:|:---:|:---:|
| <img src="showcase/03_mai_three_fans.png" width="250"> | <img src="showcase/04_miku_school_books.png" width="250"> | <img src="showcase/05_miku_school_books_alt.png" width="250"> |

| 水墨竹林握剑（v1，`jpmnotext`） | 水墨竹林握剑（v2，`moyun`） |
|:---:|:---:|
| <img src="showcase/06_ink_sword_bamboo.png" width="250"> | <img src="showcase/07_moyun_v2_sample.png" width="250"> |

参数：8 步 / CFG 1.5 / euler + simple，`anima-turbo-lora-v0.2` @1.0 + 本 LoRA @1.0，832×1216（横图为 1216×832）。

> 画面留白角有概率生成书法与朱印。上面的图为处理后的成品（像素级去笔或边缘补纸），原始出图可能带字。

## 已知限制

1. **文字 / 印章残留比预期顽固** —— 仓库这 4 张预览里 2 张（`01`、`03`）带竖排书法。负向 `(chinese text:1.6)` + `(seal:1.5)` 只能压低频率，画面有大面积留白时最容易漏出来。
2. 复杂动作（高踢腿、多人）时人体结构不如 SDXL 稳 —— 需要更准的解剖就用 `sdxl_jpmstyle`（同数据 SDXL 版）。
3. 需要场景锚点（`bamboo forest` / `paper screen` / `ancient china`）才能把古风味道拉满，只写 `couch` 会退回写实照片感。
4. 默认倾向成人向构图，非裸露用途请自行加强负向。

## 许可

**非商业 + 署名**，全文见 [LICENSE](LICENSE)。

| | |
|---|---|
| ✅ 可以 | 免费下载使用、公开发布生成的图、修改、非商业场景再分发 |
| ❌ 不可以 | 商用（付费生成服务 / 商业素材库 / 付费整合包）、转售、去掉署名与许可 |

再分发请保留本仓库地址：<https://github.com/Howard0524/Moyun-Anima>

底模 Anima 的许可另行适用，两者需同时满足，见 [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima)。


# MumuyInk-Anima-v1（水墨古风）

## 下载

**直接下载（推荐，不需要 Git LFS、不需要装任何工具）** —— 点这个链接，把文件放进 `ComfyUI/models/loras/`：

> ### 👉 [MumuyInk-Anima-v1.safetensors（175 MB）](https://github.com/Howard0524/MumuyInk-Anima/releases/download/v1/MumuyInk-Anima-v1.safetensors)

### 用 git 克隆的注意

仓库里的大文件走 Git LFS。**必须先装 Git LFS 再克隆**，否则你拿到的只是一个 134 字节的指针文件，模型加载会直接报错 / 显示下载失败。

```bash
# 1. 装 Git LFS（只需一次）
winget install GitHub.GitLFS      # Windows
brew install git-lfs              # macOS
sudo apt install git-lfs          # Debian / Ubuntu

# 2. 初始化后再克隆
git lfs install
git clone https://github.com/Howard0524/MumuyInk-Anima.git

# 3. 校验大小：必须正好 183605952 字节
ls -l MumuyInk-Anima-v1.safetensors
```

下载完文件大小必须是 **183605952 字节（175 MB）**。只有 134 字节就是 LFS 没拉下来，进仓库目录跑 `git lfs pull`。

SHA256 校验：`31029cee15916e3db484f04ef7a76a129c7f60789cf3ea94cb7c79c55d6adece`

---

基于 **Anima-Base v1.0**（CircleStone Labs，DiT 2B）训练的古风水墨画风 LoRA。
学的是**画风**，不是角色 —— 换任何人物都能套上这套「写实人体 + 水墨笔触 + 低饱和古风」。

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

### 负向（防文字 + 防裸露）

```
worst quality, low quality, blurry, bad anatomy, bad hands, extra digits, fewer digits,
watermark, signature, text, (chinese text:1.6), (seal:1.5), (calligraphy:1.4),
nsfw, nude, naked, nipples, areolae, topless, bottomless,
exposed breasts, exposed navel
```

训练集里含裸露页，**负向必须带 `nsfw, nude, nipples, topless, bottomless` 这一组**，
否则默认会往裸体构图漂。示例图与本文档全部使用着装完整的出图。

## 参数边界（实测）

| 项 | 安全区间 | 越界后果 |
|---|---|---|
| LoRA 权重 | **0.9–1.05** | ≥1.15 画面糊成墨块 |
| `(monochrome:x)` | **1.0–1.2** | ≥1.3 皮肤发灰、细节糊 |
| `ink wash` | **不加权重（1.0）** | ≥1.25 会把书法印章一起唤回来 |
| `ink splatter` | **≤1.1** | ≥1.2 墨点乱落在皮肤上 |

## 预览

| | |
|---|---|
| ![ink](preview/01_ink_gufeng.png) | ![clean](preview/02_clean_front.png) |
| ![heavy](preview/03_ink_heavy.png) | ![set](preview/04_scene_set.png) |

`01` 基础水墨全身 / `02` 干净正面半身 / `03` 重水墨（`monochrome:1.2` + `ink splatter`）/ `04` 室内场景组。
全部为着装完整的人物图，参数见上表，seed 见 [preview/PROMPTS.md](preview/PROMPTS.md)。

## 已知限制

1. **约 10% 概率残留小红印章** —— 训练集每页都有印章，负向加 `(seal:1.5)` 兜底
2. 复杂动作（高踢腿、多人）时人体结构不如 SDXL 稳 —— 需要更准的解剖就用 `sdxl_jpmstyle`（同数据 SDXL 版）
3. 需要场景锚点（`bamboo forest` / `paper screen` / `ancient china`）才能把古风味道拉满，只写 `couch` 会退回写实照片感
4. 训练集含裸露内容，**默认倾向成人向构图**，必须靠负向压制，见上节

## 训练数据与许可

- 训练图：258 页古风彩墨漫画（已裁边、去文字标签）
- 底模许可：见 [circlestone-labs/Anima](https://huggingface.co/circlestone-labs/Anima)
- 本 LoRA：仅限个人研究与非商业使用；再分发请注明来源与训练参数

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

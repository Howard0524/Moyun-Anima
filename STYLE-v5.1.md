# 风格版本 v5.1（2026-12-02）

## 这是什么

`v5.1` 是**提示词 + 负向 + 采样策略**的版本号，**不是 LoRA 权重版本**。

- LoRA 权重不动：仍是 `Moyun_Anima_v5.safetensors`（rank 32 / alpha 16 / 10 epoch / 261 图）
- v5.1 只改推理时喂给模型的东西，所以**不需要重新训练**——版本号定为 v5.1，不是 v6

调用：`--preset v5.1`（与 `base` 完全等价，用版本号更清楚）

## v5.1 相对 v5 的四项改动

### 1. 人物质感层（解决「场景是水墨、人物是厚涂」）

前缀末尾追加，位置在画风词之后、内容词之前：

```
(ink outline:1.4), (clean lineart:1.35), (lineart:1.35),
(flat coloring:1.35), (flat color:1.3), (minimal shading:1.3),
(two tone shading:1.25), (cel shading:1.2), (comic style:1.2)
```

作用：把人体从「皮肤渐变高光 + 肌肉明暗」压回「墨线勾轮廓 + 平涂色块」。

### 2. 写实压制组（进 `NEG_ARTIFACT`）

```
(realistic skin:1.5), (3d render:1.45), (photorealistic:1.45),
(detailed musculature:1.4), (muscle definition:1.35), (realistic anatomy:1.3),
(airbrushed:1.35), (gradient shading:1.35), (glossy skin:1.35), (subsurface scattering:1.3)
```

### 3. 画风优先的权重硬限

`MAX_CONTENT_W = 1.35`。任何内容词超过 1.35 会被脚本钳到 1.35，并打印 `[权重钳制]` 逐项列出。

依据：base 前缀画风词分布为最低 1.2（`cel shading` / `comic style`）、最高 1.45（`negative space` / `expressive brush strokes` / `ink and color wash`）、中位约 1.32。内容词一旦 ≥1.4 就压过画风主体区间，人物立刻滑向厚涂写实。

强调某元素时用同义词叠加，不加权重：
`(anal plug:1.3), (jewel anal plug:1.3), (butt plug:1.3)` 优于 `(anal plug:1.75)`。

### 4. 彩色描边压制

```
(colored outline:1.45), (yellow outline:1.5)
```

原有 `(white outline:1.7)` 只压白边；钳权后实测出现过黄色描边，补这两个词。

## 采样路径：默认直出

**默认直出**（`gen_moyun.py`，832×1216）—— 这是唯一默认，无条件走这条。

**二次采样（`gen_moyun_hires.py`）需要显式指令才用**（「用二次采样」「跑 hires」「要 1248 以上的大图」）。没有指令时一律直出。

二次采样不是升级。同一 seed 对比实测（2026-12-02）：

| | 直出 832×1216 | 二次采样 1248×1824（denoise2 0.35） |
|---|---|---|
| 笔触 | 粗、飞白明显、力量足 | 被填实，线条变细软 |
| 墨色 | 浓 | 被冲淡 |
| 平涂区 | 纯色块 | 出现细微渐变 |
| 大留白区 | 干净 | 长出杂点、题款 |
| 服装纹样/发丝 | 简练 | 密度更高 |

moyun 的风格就是「粗笔触 + 大留白 + 纯色块」，这三样恰好都是第二遍 denoise 会削的。所以二次采样在这个画风上**是减法**。

需要它时，按下面选 denoise2：

| 场景 | 参数 |
|---|---|
| 需要 1248×1824 及以上（壁纸、打印） | `--denoise2 0.28` |
| 纹样/发丝密度不够，要加细节 | `--denoise2 0.30–0.35` |

第二遍 denoise **默认 0.28**。脚本同时保存 `-pass1.png`（直出版），可与二次采样版对比择优。

## 什么情况才需要重训

- 训练集缺线稿平涂样本（画风词再怎么写也拉不回来）
- caption 删掉了内容词（v4 就是删了 50 类内容词 + 裁边，画风掉太多，不采用）
- 要改 rank / alpha / 学习率这类结构参数

提示词层的改动、负向的改动、权重钳制、二次采样参数，都不触发重训。

## 相关文件

| 文件 | 作用 |
|---|---|
| `.artifacts/comfy-anima/gen_moyun.py` | 单次采样，`--preset v5.1` |
| `.artifacts/comfy-anima/gen_moyun_hires.py` | 二次采样，`--preset v5.1`，`--denoise2` 默认 0.35 |
| `AGENTS.md` D-T5 | 风格定义与写法铁律 |

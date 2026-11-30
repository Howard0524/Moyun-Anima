# 案例图（全年龄）

用 Moyun-Anima-v1 出图，图生图与 ControlNet 未参与，全部为纯文生图 + 水墨 LoRA 叠加。

固定组合：底模 `anima-base-v1.0` + `anima-turbo-lora-v0.2` @1.0 + `Moyun-Anima-v1` @1.0，
8 步 / CFG 1.5 / euler + simple / 832×1216（横图为 1216×832）。

| 文件 | 内容 | 说明 |
|---|---|---|
| `01_mai_japanese_garden.png` | 不知火舞 · 日式庭院 | 石板地、石灯笼、町屋瓦顶、障子门、枫树；跃起挥扇 |
| `02_mai_fan_stance.png` | 不知火舞 · 战斗架势 | 单手折扇高举、另一手前推，红叶与远山 |
| `03_mai_three_fans.png` | 不知火舞 · 三扇交错 | 双手两扇 + 胸前夹一扇，屈膝腾空 |
| `04_miku_school_books.png` | 雪初音 · 民国校服抱书 | 淡蓝立领盘扣上衣 + 深蓝百褶裙，三书竖抱贴胸，wink |
| `05_miku_school_books_alt.png` | 雪初音 · 云纹长裙 | 云纹蓝裙 + 白衬裙边，三厚一薄夹两支笔 |
| `06_ink_sword_bamboo.png` | 水墨竹林握剑 | v1 基础画风验证图，汉服宽袖、红黑配色 |
| `07_moyun_v2_sample.png` | 水墨竹林握剑（v2） | v2 用 `moyun` 触发词的验证图，同 seed 与原 v1 风格一致 |

## 提示词（节选）

### 01 不知火舞 · 日式庭院

```
(mai shiranui:1.4), 1girl, (long black hair:1.2), (high ponytail:1.3), red ribbon,
(red and white ninja outfit:1.4), (holding folding fan:1.35), (fighting stance:1.4),
(dynamic pose:1.35), (mid-air jump:1.25), action, motion lines, (determined expression:1.2),
(japanese garden:1.4), (japanese courtyard:1.35), (stone lantern:1.3), wooden veranda,
(shoji screen:1.2), (maple tree:1.2), stone pavement, outdoor,
(ink wash painting:1.3), (brush strokes:1.3), (delicate brushwork:1.25),
(clean composition:1.2), (light ink wash:1.2), muted colors, full body
```

### 04 雪初音 · 民国校服抱书

```
(snow miku:1.4), hatsune miku, 1girl, (white hair:1.3), (twintails:1.4),
(snowflake hair ornament:1.35), (blue eyes:1.2),
(light blue chinese top:1.4), (mandarin collar:1.35), (blue piping:1.25),
(frog closures:1.3), (blue midi skirt:1.35), white socks, black cloth shoes,
(translucent fabric:1.3), (holding books:1.45), (hugging books to chest:1.35),
(playful:1.3), (cheerful smile:1.25), wink, (dynamic pose:1.4), (jumping:1.2),
motion lines, (hair flowing:1.2), (countryside:1.2), rice field, wooden fence,
distant hills, outdoor, (ink wash painting:1.3), (brush strokes:1.3),
(delicate brushwork:1.25), (clean composition:1.2), (light ink wash:1.2),
muted colors, full body
```

### 06 水墨竹林握剑

```
moyun, 1girl, solo, long black hair, hair bun, hanfu, wide sleeves,
holding sword, bamboo forest, mist, ink wash, brush strokes
```

## 负向（通用，防文字）

```
worst quality, low quality, lowres, blurry, bad anatomy, bad hands, extra digits,
fewer digits, watermark, signature, text, (chinese text:1.6), (seal:1.5), (calligraphy:1.4),
(vertical text:1.3), inscription, lettering, kanji, scroll, 3d, realistic, photo
```

## 关于画面边缘的题字

这套 LoRA 的训练集是带题跋的古画，即便负向压到 `(chinese text:1.6)`，仍有概率在留白角生成书法与朱印。
仓库内的图已用像素级擦除（只替换近黑低饱和笔画）或边缘补纸处理过，处理脚本不随包发布。

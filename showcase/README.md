# 案例图（全年龄）

用 Moyun-Anima v1 / v2 / **v5** 出图，图生图与 ControlNet 未参与，全部为纯文生图 + 水墨 LoRA 叠加。

固定组合：底模 `anima-base-v1.0` + `anima-turbo-lora-v0.2` @1.0 + 本 LoRA（v1/v2 @1.0，v5 @0.90），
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
| `08_moyun_v5_dynamic_modern.png` | 动态 · 现代街道 | v5 画风验证：奔跑俯冲透视、发丝成束、脚步墨点，衣装完整 |
| `09_moyun_v5_dance_sleeves.png` | 动态 · 古建庭前 | v5 画风验证：旋身舞袖、衣袖翻卷成环、墨线勾轮廓 |
| `10_v51_dynamic_dance.png` | 动态 · 舞姿（v5.1） | 人物质感层定型后：线稿平涂、裙摆墨染、无渐变高光 |
| `11_v51_hanfu_bamboo.png` | 汉服 · 竹林（v5.1） | 人物质感层定型后：墨线勾轮廓、灰绿淡彩、大面积留白 |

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

### 08 动态 · 现代街道（v5）

```
moyun, (detailed face:1.3), (brush strokes:1.45), (lineart:1.3), (ink texture:1.3),
(ink wash painting:1.4), (colored ink:1.35), (ink and color wash:1.4), (mineral pigments:1.25),
(artistic:1.3), (elegant composition:1.3),
(dynamic pose:1.45), (action pose:1.4), (flowing hair:1.35), (wind:1.25), (motion:1.3),
(foreshortening:1.2),
1girl, solo, (modern clothes:1.35), (white blouse:1.25), (pleated skirt:1.3),
(running:1.3), (city street:1.3), daytime, full body
```

### 09 动态 · 古建庭前（v5）

```
moyun, (detailed face:1.3), (brush strokes:1.45), (lineart:1.3), (ink texture:1.3),
(ink wash painting:1.4), (colored ink:1.35), (ink and color wash:1.4), (mineral pigments:1.25),
(artistic:1.3), (elegant composition:1.3),
(dynamic pose:1.45), (action pose:1.4), (flowing hair:1.35), (flowing sleeves:1.35),
(wind:1.3), (dancing:1.3),
1girl, solo, (hanfu:1.4), (wide sleeves:1.3),
(ancient chinese architecture:1.25), (garden:1.2), full body
```

### 10 动态 · 舞姿（v5.1）

```
moyun, 1girl, (artistic:1.35), (fine art:1.25), (elegant composition:1.3),
(negative space:1.45), (minimal composition:1.25), (expressive brush strokes:1.45),
(dry brush:1.3), (ink texture:1.3), (ink and color wash:1.45),
(limited palette:1.35), (subtle colors:1.3), (elegant pose:1.3),
(ink outline:1.4), (clean lineart:1.35), (lineart:1.35),
(flat coloring:1.35), (flat color:1.3), (minimal shading:1.3),
(two tone shading:1.25), (cel shading:1.2), (comic style:1.2),
1girl, solo, hanfu, (dynamic pose:1.3), (flowing hair:1.25), dancing, full body
```

### 11 汉服 · 竹林（v5.1）

```
moyun, 1girl, (artistic:1.35), (fine art:1.25), (elegant composition:1.3),
(negative space:1.45), (minimal composition:1.25), (expressive brush strokes:1.45),
(dry brush:1.3), (ink texture:1.3), (ink and color wash:1.45),
(limited palette:1.35), (subtle colors:1.3), (elegant pose:1.3),
(ink outline:1.4), (clean lineart:1.35), (lineart:1.35),
(flat coloring:1.35), (flat color:1.3), (minimal shading:1.3),
(two tone shading:1.25), (cel shading:1.2), (comic style:1.2),
1girl, solo, hanfu, long black hair, hair bun, hair ornament,
standing, bamboo forest, mist, upper body
```

## 负向（通用，防文字）

```
worst quality, low quality, lowres, blurry, bad anatomy, bad hands, extra digits,
fewer digits, 3d, realistic, photo,
(text:1.6), (chinese text:1.8), (calligraphy:1.7), (seal:1.7), (red seal:1.8), (stamp:1.7),
(signature:1.7), (kanji:1.6), (writing:1.6), (inscription:1.6), (lettering:1.6),
(vertical text:1.6), (brush writing:1.6), (watermark:1.6), (logo:1.5), scroll,
(screentone:1.6), (halftone:1.6), (dot pattern:1.5), (polka dot:1.4), speckle, stipple,
(paper grain:1.3), (dithering:1.4),
(ink splatter:1.5), (ink stain:1.5), (ink blot:1.4), black fluid, black liquid,
(speech bubble:1.6), (dialogue box:1.6), (comic panel:1.6), (panel border:1.6),
(frame border:1.5), (gutter:1.5),
(white outline:1.7), (white rim:1.6), (white stroke:1.6), (sticker border:1.5),
(white halo:1.5), (outline:1.3), (signboard text:1.5), (shop sign text:1.5),
(multiple views:1.5), (split screen:1.45), (collage:1.45), (repeated face:1.45),
(multiple girls:1.3), (picture frame:1.4),
(half-closed eyes:1.4), (dead eyes:1.45), (blank stare:1.35), (empty eyes:1.35), (tareme:1.3)
```

08/09 两张出图时额外加了 SFW 组：`(nude:1.5), (nipples:1.5), (exposed breasts:1.5), (nsfw:1.4), (cleavage:1.2)`。

## 关于画面边缘的题字

即便负向压到 `(chinese text:1.8)`，仍有概率在画面留白角生成书法与朱印。v5 已把 caption 里的文字类标签删净，频率比 v3 低，但没根除。
仓库内的图已用像素级擦除（只替换近黑低饱和笔画）或边缘补纸处理过，处理脚本不随包发布。

# 预览图参数

出图脚本：`.artifacts/comfy-anima/sfw_preview.py`（本地工具，不随仓库分发）
工作流：`anima-base-v1.0` + `anima-turbo-lora-v0.2`(1.0) + `anima_jpmnotext`(1.0)

**统一参数**：steps 8 / CFG 1.5 / euler + simple / denoise 1.0 / batch 1

**统一负向**

```
worst quality, low quality, blurry, bad anatomy, bad hands, extra digits, fewer digits,
watermark, signature, text, (chinese text:1.6), (seal:1.5), (calligraphy:1.4),
nsfw, nude, naked, nipples, areolae, topless, bottomless,
exposed breasts, exposed navel, spread legs
```

---

## 01_ink_gufeng.png — 832×1216 · seed 202611301

```
jpmnotext, 1girl, solo, long black hair, hair bun, gold hairpin,
hanfu, layered robe, wide sleeves, dark sash, holding sword,
bamboo forest, mist, ancient china, full body, front view, looking at viewer,
(monochrome:1.1), (anime coloring:1.3), ink wash, brush strokes, lineart, cel shading
```

## 02_clean_front.png — 832×1216 · seed 202611302

```
jpmnotext, 1girl, solo, long black hair, hair bun, hanfu, high collar,
wide sleeves, indigo silk robe, standing, bamboo forest, soft light, ancient china,
upper body, front view, looking at viewer, clean lineart, cel shading
```

## 03_ink_heavy.png — 832×1216 · seed 202611303

```
jpmnotext, 1girl, solo, long black hair, hair bun, gold hairpin,
hanfu, layered robe, wide sleeves, sash, holding sword,
bamboo forest, mist, ancient china, full body, front view, looking at viewer,
(monochrome:1.2), (anime coloring:1.35), ink wash, heavy brush strokes,
ink splatter, lineart, cel shading
```

## 04_scene_set.png — 1216×832 · seed 202611304

```
jpmnotext, 1girl, solo, long black hair, hanfu, seated, paper screen,
teacup, low table, bamboo forest, ancient china, wide shot, side view,
(monochrome:1.1), (anime coloring:1.3), ink wash, brush strokes, lineart, cel shading
```

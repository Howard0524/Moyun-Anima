#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
像素级擦除书法题字 —— 只抹掉指定区域里「近黑且低饱和」的笔画像素，其余保留。

比整块补纸好在：竹枝、墨点在指区域内不会被一起削掉。
判定：亮度 < lum_max 且 饱和度 < sat_max 且 与纸色差 > diff_min。

用法：
  python erase_ink_text.py in.png out.png --box 650,15,832,590 [--lum 105] [--sat 26]
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def paper_color(arr):
    flat = arr.reshape(-1, 3)
    lum = flat.mean(axis=1)
    return np.median(flat[lum >= np.percentile(lum, 85)], axis=0)


def erase(path, out, box, lum_max=105, sat_max=26, diff_min=45):
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im).astype(np.float32)
    x0, y0, x1, y1 = box
    reg = arr[y0:y1, x0:x1]

    paper = paper_color(arr)
    lum = reg.mean(axis=2)
    sat = reg.max(axis=2) - reg.min(axis=2)
    dist = np.abs(reg - paper).mean(axis=2)

    ink = (lum < lum_max) & (sat < sat_max) & (dist > diff_min)
    ratio = ink.mean()

    # 把笔画像素换成纸色（带轻微噪声），并做一次小半径模糊让边缘不硬
    rng = np.random.default_rng(11)
    noise = np.clip(paper[None, None, :] + rng.normal(0, 2.4, reg.shape), 0, 255).astype(np.float32)
    out_reg = reg.copy()
    out_reg[ink] = noise[ink]

    img_out = Image.fromarray(out_reg.astype(np.uint8))
    soft = img_out.filter(ImageFilter.GaussianBlur(1.2))
    mask = Image.fromarray((ink * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.6))
    merged = Image.composite(soft, img_out, mask)
    arr[y0:y1, x0:x1] = np.asarray(merged).astype(np.float32)

    Image.fromarray(arr.astype(np.uint8)).save(out)
    print(f"{Path(path).name} -> {Path(out).name}　box={box}　擦除笔画 {ratio:.2%}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output", nargs="?", default=None)
    ap.add_argument("--box", required=True, help="x0,y0,x1,y1")
    ap.add_argument("--lum", type=float, default=105)
    ap.add_argument("--sat", type=float, default=26)
    a = ap.parse_args()
    o = a.output or str(Path(a.input).with_name(Path(a.input).stem + "-clean.png"))
    erase(a.input, o, tuple(int(v) for v in a.box.split(",")), a.lum, a.sat)

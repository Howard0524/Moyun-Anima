#!/usr/bin/env python
# -*- coding: utf-8 -*-
"""
擦朱印 —— 只替换指定区域里「高饱和红」的像素，墨笔、纸面、留白全部保留。

比整块补纸好：印章常压在墨迹与地板上，整块覆盖会削出白洞。

用法：
  python erase_red_seal.py in.png out.png --box 0,1060,100,1190
"""
import argparse
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter


def erase(path, out, box, rmin=100, delta=40):
    im = Image.open(path).convert("RGB")
    arr = np.asarray(im).astype(np.float32)
    h, w = arr.shape[:2]
    x0, y0, x1, y1 = box
    reg = arr[y0:y1, x0:x1]

    r, g, b = reg[:, :, 0], reg[:, :, 1], reg[:, :, 2]
    red = (r > rmin) & (r - g > delta) & (r - b > delta)
    ratio = red.mean()

    # 纸色取该区域里非红像素的中位数（避免用整图纸色造成色差）
    keep = reg[~red]
    paper = np.median(keep.reshape(-1, 3), axis=0) if keep.size else np.array([242, 238, 230])

    rng = np.random.default_rng(5)
    noise = np.clip(paper[None, None, :] + rng.normal(0, 3.0, reg.shape), 0, 255).astype(np.float32)
    out_reg = reg.copy()
    out_reg[red] = noise[red]

    base = Image.fromarray(out_reg.astype(np.uint8))
    arr[y0:y1, x0:x1] = np.asarray(base).astype(np.float32)
    Image.fromarray(arr.astype(np.uint8)).save(out)
    print(f"{Path(path).name} -> {Path(out).name}　box={box}　红像素 {ratio:.2%}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("input")
    ap.add_argument("output", nargs="?", default=None)
    ap.add_argument("--box", required=True, help="x0,y0,x1,y1")
    ap.add_argument("--rmin", type=float, default=100)
    ap.add_argument("--delta", type=float, default=40)
    a = ap.parse_args()
    o = a.output or str(Path(a.input).with_name(Path(a.input).stem + "-clean.png"))
    erase(a.input, o, tuple(int(v) for v in a.box.split(",")), a.rmin, a.delta)

#!/usr/bin/env python3
"""用周边中值色填充指定矩形（羽化边缘），用来抹掉对话气泡/文字块。"""
import argparse, random
from PIL import Image

def ring_median(px, W, H, box, pad=16):
    x0, y0, x1, y1 = box
    samples = []
    for x in range(max(0, x0 - pad), min(W, x1 + pad)):
        for y in (max(0, y0 - pad), min(H - 1, y1 + pad - 1)):
            samples.append(px[x, y])
    for y in range(max(0, y0 - pad), min(H, y1 + pad)):
        for x in (max(0, x0 - pad), min(W - 1, x1 + pad - 1)):
            samples.append(px[x, y])
    rs = sorted(s[0] for s in samples)
    gs = sorted(s[1] for s in samples)
    bs = sorted(s[2] for s in samples)
    n = len(rs) // 2
    return rs[n], gs[n], bs[n]

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--box", action="append", required=True,
                    help="x0,y0,x1,y1（可多次）")
    ap.add_argument("--feather", type=int, default=10)
    ap.add_argument("--noise", type=int, default=3)
    a = ap.parse_args()

    img = Image.open(a.src).convert("RGB")
    px = img.load()
    W, H = img.size

    for spec in a.box:
        x0, y0, x1, y1 = [int(v) for v in spec.split(",")]
        x0, y0 = max(0, x0), max(0, y0)
        x1, y1 = min(W, x1), min(H, y1)
        med = ring_median(px, W, H, (x0, y0, x1, y1))
        f = max(1, a.feather)
        for y in range(y0, y1):
            for x in range(x0, x1):
                d = min(x - x0, x1 - 1 - x, y - y0, y1 - 1 - y)
                # 内部完全替换；距边缘 f 像素内与原件线性混合
                w = 1.0 if d >= f else d / f
                p = px[x, y]
                n = random.randint(-a.noise, a.noise)
                px[x, y] = tuple(
                    max(0, min(255, int(med[i] * w + p[i] * (1 - w)) + n))
                    for i in range(3)
                )
        print(f"box {x0},{y0},{x1},{y1} -> fill {med}")

    img.save(a.dst)
    print("saved", a.dst)

if __name__ == "__main__":
    main()

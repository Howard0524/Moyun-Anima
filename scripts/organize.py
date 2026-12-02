# -*- coding: utf-8 -*-
"""
按主题把 outputs 下的成品图归档到子文件夹，记录 md 归到 _records/，
遮罩与诊断图归到 _tools/。可重复运行（幂等）。
"""
import re
import shutil
from collections import defaultdict
from pathlib import Path

OUT = Path(r"D:\瑟瑟\.artifacts\comfy-anima\outputs")

# 前缀规则：文件夹名 -> 匹配的前缀（按顺序匹配，先匹配先归）
RULES = [
    ("01-樋口圆香", ["madoka-", "school-"]),
    ("02-瑶-王者荣耀", ["yao-", "yao2-", "yao3-", "yao4-"]),
    ("03-远坂凛-Fate", ["rin-", "rin2-"]),
    ("04-祢豆子-鬼灭", ["nezuko-"]),
    ("05-初音未来", ["miku-"]),
    ("06-宝青坊主-白蛇", ["baofang-", "baofang2-", "baofang3-"]),
    ("07-芙兰朵露-箱刑", ["box-"]),
    ("08-猫猫-药屋少女", ["maomao-"]),
    ("09-原创-门派群像", ["sect-", "group-"]),
    ("10-原创-温泉群像", ["onsen-"]),
    ("11-原创-病娇", ["yandere-", "yandere2-"]),
    ("12-原创-古风调教露出", ["gu-lewd-"]),
    ("13-原创-壁尻", ["wallass-"]),
    ("14-原创-全裸跪坐", ["nude-sit-"]),
    ("15-原创-maixiaowen", ["maixw-", "mai"]),
    ("16-水墨风景", ["land-"]),
    ("17-敦煌飞天", ["dunhuang-", "feitian-"]),
    ("21-迪迦-奥特曼", ["tiga-"]),
    ("25-古今背景", ["gu-01-", "gu-02-", "mo-01-", "mo-02-"]),
    ("22-原创-古风床事", ["gu-bed-"]),
    ("23-原创-现代少女", ["modern-girl-"]),
    ("23-原创-肚兜", ["dudou-"]),
    ("24-亚丝娜-刀剑神域", ["asuna-"]),
    ("21-骨骼控制", ["lllite-pose-", "control-mannequin-", "pose3d-", "rig-"]),
    ("19-白色材质", ["white-mat-", "white-bg-", "white-smooth-", "white-flatfail-",
                    "white-inkhanfu-", "wedding-"]),
    ("20-现代水墨", ["modern-ink-", "modern-figure-"]),
    ("18-风格实验", ["cel-", "moyunstyle-", "v5pale-", "art-", "set-", "nsfw-",
                    "modern-", "ancient-", "v2-", "v3-", "control-", "jk-", "beach-"]),
    ("_tools/failures", ["fail-"]),
    ("99-早期未分类", ["out_", "20261130-", "mumuy-", "moyun-", "scene-"]),
]

IMG_EXT = {".png", ".jpg", ".jpeg", ".webp"}


def target_for(name: str):
    low = name.lower()
    for folder, prefixes in RULES:
        for p in prefixes:
            if low.startswith(p.lower()):
                return folder
    return "99-早期未分类"


def main():
    # 根目录 + 已归档子目录里的图片都重新归位（幂等，可反复运行）
    imgs = []
    for p in OUT.rglob("*"):
        if not p.is_file() or p.suffix.lower() not in IMG_EXT:
            continue
        if p.parent.name in ("_tools", "_records", "_raws"):
            continue
        imgs.append(p)

    mds = [p for p in OUT.iterdir() if p.is_file() and p.suffix.lower() == ".md"
           and not p.name.startswith("00-")]

    stats = defaultdict(int)
    for p in imgs:
        if p.name.lower().startswith(("mask-", "diag-")):
            dest_dir = OUT / "_tools"
        else:
            dest_dir = OUT / target_for(p.name)
        dest_dir.mkdir(exist_ok=True)
        dest = dest_dir / p.name
        if p.parent != dest_dir:
            shutil.move(str(p), str(dest))
        stats[dest_dir.name] += 1

    rec_dir = OUT / "_records"
    rec_dir.mkdir(exist_ok=True)
    for p in mds:
        shutil.move(str(p), str(rec_dir / p.name))

    # 生成索引
    lines = ["# 出图归档索引", "",
             f"目录：`{OUT}`　（由 organize.py 自动生成，可重复运行）", "",
             "| 文件夹 | 图片数 |", "|---|---|"]
    for d in sorted([x for x in OUT.iterdir() if x.is_dir()]):
        n = len([f for f in d.iterdir() if f.is_file() and f.suffix.lower() in IMG_EXT])
        if n:
            lines.append(f"| {d.name} | {n} |")
    lines += ["", f"记录文档：{len(mds)} 篇，在 `_records/`", ""]

    for d in sorted([x for x in OUT.iterdir() if x.is_dir()]):
        files = sorted([f.name for f in d.iterdir() if f.is_file() and f.suffix.lower() in IMG_EXT])
        if not files:
            continue
        lines.append(f"## {d.name}（{len(files)}）")
        lines.append("")
        for f in files:
            lines.append(f"- {f}")
        lines.append("")

    (OUT / "00-索引.md").write_text("\n".join(lines), encoding="utf-8")

    for k, v in sorted(stats.items()):
        print(f"{k}: {v}")
    print(f"记录 {len(mds)} 篇 -> _records/")
    print(f"索引 -> {OUT / '00-索引.md'}")


if __name__ == "__main__":
    main()

# -*- coding: utf-8 -*-
"""
Moyun-Anima-v1（自训练水墨古风 LoRA）通用出图脚本。
工作流：anima-base-v1.0 + anima-turbo-lora-v0.2(1.0) + Moyun-Anima-v1(<w>)
用法：
  python gen_mumuy.py --prompt "..." [--seed 123] [--w 832 --h 1216] [--lora-w 1.0] [--out name.png]
"""
import argparse
import json
import re
import shutil
import time
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8188"
LORA = "Moyun_Anima_v5.safetensors"   # D-T4：取最新 epoch（触发词 moyun）
COMFY_OUTPUT = Path(r"D:\瑟瑟\ComfyUI\output")
DEFAULT_OUT_DIR = Path(r"D:\瑟瑟\.artifacts\comfy-anima\outputs")

# 白色材质专项组（2026-12-02 实测发现）
# 训练集里白色衣物的明暗是用网点画出来的，所以「白色实体材质 → 网点纹理」被学进权重。
# 纯白背景不受影响（背景高频 0.20~0.85），只有材质区会出网纹（2.0~5.0）。
# 婚纱、白床单、白丝绸、白袜、雪景这类场景加这组，实测材质区高频降 38%。
NEG_FABRIC = (
    "(mesh texture:1.5), (woven texture:1.5), (fabric grain:1.4), "
    "(dot shading:1.6), (halftone shading:1.6), (cross-hatching:1.3)"
)

# ── 风格预设 ───────────────────────────────────────────
# 每个预设 = 正向前缀 + 需要从负向里摘掉的词 + 建议权重
PRESETS = {    # ── 基础风格（2026-12-02 定型，默认）───────────────
    # 实测：短提示词 + 画风词占前 2/3 + 内容词全低权重，才留得住水墨。
    # 旧的 art 前缀（ink wash 1.4 + colored ink + mineral pigments + artistic
    # + elegant composition 全上）会把画风稀释成平涂写实，已降级为备选。
    "base": {
        "prefix": (
            "moyun, 1girl, (artistic:1.35), (fine art:1.25), (elegant composition:1.3), "
            "(negative space:1.45), (minimal composition:1.25), (expressive brush strokes:1.45), "
            "(dry brush:1.3), (ink texture:1.3), (ink and color wash:1.45), "
            "(limited palette:1.35), (subtle colors:1.3), (elegant pose:1.3), "
            # 人物质感：线稿 + 平涂（2026-12-02 用户定型，解决人物偏厚涂写实）
            "(ink outline:1.4), (clean lineart:1.35), (lineart:1.35), "
            "(flat coloring:1.35), (flat color:1.3), (minimal shading:1.3), "
            "(two tone shading:1.25), (cel shading:1.2), (comic style:1.2)"
        ),
        "neg_drop": ["(flat white background:1.3)"],
        "lora_w": 0.85,
        "note": "v6 基础风格：淡彩写意 / 白纸留白 / 细墨线 / 人物线稿平涂（默认）",
    },
    # ── 白描平涂（00164/00168 那批）────────────────────
    "line": {
        "prefix": (
            "moyun, 1girl, (ink and color wash:1.45), (brush strokes:1.45), "
            "(flat coloring:1.25), (lineart:1.25), (negative space:1.35), (simple background:1.25)"
        ),
        "neg_drop": ["(flat white background:1.3)"],
        "lora_w": 0.85,
        "note": "白描平涂：线稿更硬、配色更少",
    },
    "art": {
        # 艺术感：留白 + 粗墨线 + 鲜明矿物色点彩（2026-12-02 定型）
        # 不用 limited palette / subtle colors —— 会把设色压成灰调
        "prefix": (
            "(detailed face:1.3), (brush strokes:1.45), (lineart:1.3), (ink texture:1.3), "
            "(ink wash painting:1.4), (colored ink:1.35), (ink and color wash:1.4), "
            "(mineral pigments:1.25), (artistic:1.3), (elegant composition:1.3), "
            "(negative space:1.25)"
        ),
        # 留白是主角，这词会把纸底压成灰底，必须摘掉
        "neg_drop": ["(flat white background:1.3)"],
        "lora_w": 0.9,
        "note": "艺术感 / 留白 / 鲜明矿物色（默认）",
    },
    "fig": {
        # 人像为主、背景简单：参考图那种「一幅画」的留白
        "prefix": (
            "(detailed face:1.3), (brush strokes:1.45), (lineart:1.3), (ink texture:1.3), "
            "(ink wash painting:1.4), (colored ink:1.4), (ink and color wash:1.45), "
            "(mineral pigments:1.3), (negative space:1.45), (minimal composition:1.25), "
            "(elegant pose:1.3), (artistic:1.35), (fine art:1.25)"
        ),
        "neg_drop": ["(flat white background:1.3)"],
        "lora_w": 0.9,
        "note": "人像留白：大面积纸白 + 一笔设色",
    },
    "dynamic": {
        # 动态姿态：奔跑、旋转、飞舞
        "prefix": (
            "(detailed face:1.3), (brush strokes:1.45), (lineart:1.3), (ink texture:1.3), "
            "(ink wash painting:1.4), (colored ink:1.35), (ink and color wash:1.4), "
            "(artistic:1.3), (dynamic pose:1.45), (action pose:1.4), "
            "(flowing hair:1.35), (wind:1.3), (motion:1.3), (foreshortening:1.2)"
        ),
        "neg_drop": [],
        "lora_w": 0.9,
        "note": "动态姿态：奔跑 / 旋身 / 衣袖翻飞",
    },
    "white": {
        # 白色材质专项：婚纱、白床单、白丝绸、雪景
        # 骨架与 art 预设完全一致（不许用 flat shading / clean white surface —— 会把画面推成厚涂），
        # 只额外加「布料平滑」一个正向词，负向加 NEG_FABRIC 压掉材质网纹记忆
        "prefix": (
            "(detailed face:1.3), (brush strokes:1.45), (lineart:1.3), (ink texture:1.3), "
            "(ink wash painting:1.4), (colored ink:1.35), (ink and color wash:1.4), "
            "(mineral pigments:1.25), (artistic:1.3), (elegant composition:1.3), "
            "(negative space:1.25), (dry brush:1.2), (soft shading:1.2), (smooth fabric:1.35)"
        ),
        "neg_drop": ["(flat white background:1.3)"],
        "neg_add": NEG_FABRIC,
        "lora_w": 0.9,
        "note": "白色材质：婚纱 / 白床单 / 白丝绸（守水墨骨架，只压材质网纹）",
    },
    "ink": {
        # 重水墨：墨量足，但不用 wet ink / ink bleeding（会出大墨池）
        "prefix": (
            "(heavy ink wash:1.4), (ink wash painting:1.4), (brush strokes:1.45), "
            "(dry brush:1.25), (ink texture:1.3), (muted colors:1.2)"
        ),
        "neg_drop": [],
        "lora_w": 0.85,
        "note": "重水墨，无墨池",
    },
    "color": {
        # 彩色水墨设色
        "prefix": (
            "(ink and color wash:1.5), (colored:1.25), (watercolor:1.4), "
            "(muted colors:1.3), (brush strokes:1.4), (soft edges:1.25)"
        ),
        "neg_drop": [],
        "lora_w": 0.85,
        "note": "彩色水墨设色",
    },
}

# ── 风格版本（2026-12-02）───────────────────────────────
# STYLE_VERSION 只标识「提示词 + 负向 + 采样策略」这一层，与 LoRA 权重文件无关。
# LoRA 仍是 Moyun_Anima_v5.safetensors（要换权重才需要重训）。
STYLE_VERSION = "v6"

# 显式别名：--preset v6 与 base 完全等价，用版本号跑更清楚
PRESETS["v6"] = PRESETS["base"]


# ── 质量词 ──────────────────────────────────────────────
NEG_QUALITY = (
    "worst quality, low quality, lowres, blurry, bad anatomy, bad hands, extra digits, "
    "fewer digits, 3d, realistic, photo"
)

# ── 文字压制组（D-T4 规则 9：画面不许出现任何文字）────────
NEG_TEXT = (
    "(text:1.6), (chinese text:1.8), (calligraphy:1.7), (seal:1.7), (red seal:1.8), "
    "(stamp:1.7), (signature:1.7), (kanji:1.6), (writing:1.6), (inscription:1.6), "
    "(lettering:1.6), (vertical text:1.6), (brush writing:1.6), (watermark:1.6), (logo:1.5), scroll"
)

# ── 画质缺陷组（用户 2026-12-01 反馈的白点与墨汁问题）──────
# 训练图是漫画扫描页，带网点纸（screentone）与纸面颗粒，LoRA 学进了背景纹理，
# 生成时会在留白处铺规则小白点；黑色墨点/墨迹是训练集里唯一的“液体语言”，
# 写 pussy juice 会被画成墨。这两组把两类缺陷都压掉。
NEG_ARTIFACT = (
    # 网点与颗粒（训练集漫画扫描页带入）
    "(screentone:1.6), (halftone:1.6), (dot pattern:1.5), (polka dot:1.4), speckle, stipple, "
    "(paper grain:1.3), (dithering:1.4), "
    # 黑墨液体（液体被画成墨）
    "(ink splatter:1.5), (ink stain:1.5), (ink blot:1.4), black fluid, black liquid, "
    "(flat white background:1.3), "
    # 漫画页元素：对话框、分格线、旁白条
    "(speech bubble:1.6), (dialogue box:1.6), (comic panel:1.5), (panel border:1.5), "
    "(frame border:1.4), (gutter:1.4), "
    # 人物白边：训练图的人物轮廓描边被学进画风
    "(white outline:1.7), (white rim:1.6), (white stroke:1.6), (sticker border:1.5), "
    "(white halo:1.5), (outline:1.3), (colored outline:1.45), (yellow outline:1.5), "
    # 招牌上的文字
    "(signboard text:1.5), (shop sign text:1.5), "
    # 多脸拼贴：细节词堆多时会崩成漫画分格 + 重复人脸（2026-12-02 实测）
    "(multiple views:1.5), (split screen:1.45), (collage:1.45), (repeated face:1.45), "
    "(multiple girls:1.3), (picture frame:1.4), "
    "(giant face in background:1.5), (oversized head:1.45), (floating head:1.5), "
    "(cover art layout:1.4), (silhouette in background:1.3), "
    # 死鱼眼：不压就是半睁无神（2026-12-02 用户反馈）
    "(half-closed eyes:1.4), (dead eyes:1.45), (blank stare:1.35), (empty eyes:1.35), (tareme:1.3), "
    # 人物质感偏厚涂写实（2026-12-02 用户反馈：人物画风偏了）
    "(realistic skin:1.5), (3d render:1.45), (photorealistic:1.45), "
    "(detailed musculature:1.4), (muscle definition:1.35), (realistic anatomy:1.3), "
    "(airbrushed:1.35), (gradient shading:1.35), (glossy skin:1.35), (subsurface scattering:1.3)"
)

# SFW 组：--sfw 时追加，用于全年龄对照
NEG_SFW = "(nude:1.5), (nipples:1.5), (exposed breasts:1.5), (nsfw:1.4), (cleavage:1.2)"


# 默认 SFW（不压裸露）
NEG = f"{NEG_QUALITY}, {NEG_TEXT}, {NEG_ARTIFACT}, nsfw, nude, naked, nipples, areolae, topless, bottomless, exposed breasts, exposed navel, spread legs"

# --nsfw：去掉裸露屏蔽，其余压制全保留
NEG_UNFILTERED = f"{NEG_QUALITY}, {NEG_TEXT}, {NEG_ARTIFACT}"

# ── 画风优先：内容词权重上限（2026-12-02 用户定型）────────
# 内容词一旦超过画风词的量级，人物立刻从「线稿平涂」滑向「厚涂写实」。
# base 前缀里画风词最低 1.2、中位约 1.32，所以内容词上限压在 1.35，
# 需要强调时用同义词叠加，不加权重。
MAX_CONTENT_W = 1.35


def clamp_content(text: str, limit: float = MAX_CONTENT_W):
    """把内容里超过 limit 的 (词:权重) 钳到 limit，返回 (新串, 改动列表)。"""
    changes = []

    def repl(m):
        name, w = m.group(1), float(m.group(2))
        if w > limit:
            changes.append(f"({name}:{w}) -> ({name}:{limit})")
            return f"({name}:{limit})"
        return m.group(0)

    out = re.sub(r"\(([^()]+?):\s*([0-9]+(?:\.[0-9]+)?)\)", repl, text)
    return out, changes


def post(path, data):
    req = urllib.request.Request(
        BASE + path, data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read())


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=60) as r:
        return json.loads(r.read())


def build_wf(prompt, neg, w, h, seed, lora_w, steps, cfg, sampler, scheduler, lora=LORA,
             init_image=None, denoise=1.0, turbo_w=1.0):
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-base-v1.0.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "4": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["2", 0],
              "lora_name": "anima-turbo-lora-v0.2.safetensors", "strength_model": turbo_w, "strength_clip": turbo_w}},
        "5": {"class_type": "LoraLoader", "inputs": {"model": ["4", 0], "clip": ["4", 1],
              "lora_name": lora, "strength_model": lora_w, "strength_clip": lora_w}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["5", 1]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["5", 1]}},
        "8": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        # 图生图：底图 → VAEEncode → 当 latent；denoise < 1 保留原图结构（姿态/构图不跑偏）
        "20": {"class_type": "LoadImage", "inputs": {"image": init_image or ""}},
        "21": {"class_type": "VAEEncode", "inputs": {"pixels": ["20", 0], "vae": ["3", 0]}},
        "9": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": steps, "cfg": cfg,
              "sampler_name": sampler, "scheduler": scheduler, "denoise": denoise,
              "model": ["5", 0], "positive": ["6", 0], "negative": ["7", 0],
              "latent_image": ["21", 0] if init_image else ["8", 0]}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["3", 0]}},
        "11": {"class_type": "SaveImage", "inputs": {"filename_prefix": "mumuy/out", "images": ["10", 0]}},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--neg", default=None, help="不给则用默认（--nsfw 时用不限尺度版）")
    ap.add_argument("--neg-extra", default=None, help="在最终负向末尾追加词组")
    ap.add_argument("--init-image", default=None, help="底图文件名（ComfyUI/input 下），给了就走图生图")
    ap.add_argument("--denoise", type=float, default=None, help="图生图重绘强度，0.3~0.5 保姿态；不给默认 0.45")
    ap.add_argument("--preset", default="v6", choices=list(PRESETS), help="风格预设（默认 base）")
    ap.add_argument("--nsfw", action="store_true", help="去掉裸露屏蔽词，保留去字与质量词")
    ap.add_argument("--sfw", action="store_true", help="全年龄：负向额外压裸露")
    ap.add_argument("--lora", default=LORA, help="自训练 LoRA 文件名")
    ap.add_argument("--seed", type=int, default=20261130)
    ap.add_argument("--w", type=int, default=832)
    ap.add_argument("--h", type=int, default=1216)
    ap.add_argument("--lora-w", type=float, default=0.85, help="默认 0.85；0.9 更浓但需白边负向在组内")
    ap.add_argument("--steps", type=int, default=8)
    ap.add_argument("--cfg", type=float, default=1.5)
    ap.add_argument("--sampler", default="euler")
    ap.add_argument("--scheduler", default="simple")
    ap.add_argument("--turbo-w", type=float, default=1.0)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    preset = PRESETS.get(a.preset or "base")
    # 画风优先：内容词权重不得超过 MAX_CONTENT_W，超了就钳到上限
    body, clamped = clamp_content(a.prompt, MAX_CONTENT_W)
    if clamped:
        print(f"[权重钳制] {len(clamped)} 项内容词超过上限 {MAX_CONTENT_W}，已降权（画风优先）：")
        for c in clamped[:12]:
            print("    " + c)
    prompt = f"{preset['prefix']}, {body}" if preset else body
    print(f"[style {STYLE_VERSION}] preset={a.preset}  lora={a.lora}@{a.lora_w}  {a.w}x{a.h}")
    if preset and preset["lora_w"] and a.lora_w == 0.75:
        a.lora_w = preset["lora_w"]

    neg = a.neg if a.neg else (NEG_UNFILTERED if a.nsfw else NEG)
    if a.neg_extra:
        neg = f"{neg}, {a.neg_extra}"
    if a.sfw:
        neg = f"{neg}, {NEG_SFW}"
    if preset and preset.get("neg_add"):
        neg = f"{neg}, {preset['neg_add']}"
    if preset:
        for word in preset["neg_drop"]:
            neg = neg.replace(f", {word}", "").replace(word + ", ", "").replace(word, "")
    a.prompt = prompt
    denoise = 1.0
    if a.init_image:
        denoise = a.denoise if a.denoise is not None else 0.45
    wf = build_wf(a.prompt, neg, a.w, a.h, a.seed, a.lora_w, a.steps, a.cfg,
                  a.sampler, a.scheduler, a.lora, a.init_image, denoise, a.turbo_w)
    t0 = time.time()
    pid = post("/prompt", {"prompt": wf, "client_id": "moyun-gen"})["prompt_id"]
    for _ in range(900):
        time.sleep(1)
        h = get(f"/history/{pid}")
        if pid in h:
            e = h[pid]
            if e["status"]["status_str"] != "success":
                for m in e["status"].get("messages", []):
                    if m[0] == "execution_error":
                        raise SystemExit("ERROR: " + str(m[1].get("exception_message")))
            imgs = [im for out in e["outputs"].values() for im in out.get("images", [])]
            src = COMFY_OUTPUT / (imgs[0].get("subfolder") or "") / imgs[0]["filename"]
            dst = Path(a.out) if a.out else DEFAULT_OUT_DIR / imgs[0]["filename"]
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            print(f"OK {dst}  {dst.stat().st_size/1024:.0f} KB  {time.time()-t0:.1f}s  seed={a.seed}")

            # 记录落盘（D-T2）
            from datetime import datetime
            slug = "".join(ch if ch.isalnum() else "-" for ch in a.prompt[:40]).strip("-")
            rec_dir = Path(a.out).parent if a.out else DEFAULT_OUT_DIR
            rec_dir.mkdir(parents=True, exist_ok=True)
            rec = rec_dir / f"{datetime.now():%Y%m%d-%H%M%S}-{slug}.md"
            rec.write_text(
                f"**正向（最终版）**\n```\n{a.prompt}\n```\n\n"
                f"**负向（实际送出）**\n```\n{neg}\n```\n\n"
                f"**参数**：{a.w}×{a.h} · steps {a.steps} · CFG {a.cfg} · {a.sampler} / {a.scheduler}"
                f" · denoise {denoise} · seed {a.seed} · LoRA {a.lora} @ {a.lora_w}\n"
                + (f" · 底图 {a.init_image}\n" if a.init_image else "")
                + f"**输出**：{dst}\n"
                + f"**偏离**：负向含画质缺陷压制组（screentone／halftone／dot pattern／ink splatter／black fluid），"
                + f"用于压制训练集带入的网点白点与墨汁化液体\n",
                encoding="utf-8",
            )
            print(f"记录 {rec}")
            return
    raise SystemExit("timeout")


if __name__ == "__main__":
    main()

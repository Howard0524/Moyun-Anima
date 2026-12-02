# -*- coding: utf-8 -*-
"""
moyun 二次采样版：832×1216 → LatentUpscaleBy 1.5× → 第二遍 KSampler → 1248×1824

【什么时候用这个脚本】
默认推荐走 gen_moyun.py 直出（832×1216）。同一 seed 对比实测：直出的笔触更粗、
墨色更浓、留白更干净；二次采样会把粗笔触填实、给平涂加出渐变、在空白处长杂点。

只在下面两种情况用本脚本：
  · 需要 1248×1824 及以上的画幅（壁纸、打印）
  · 服装纹样/发丝密度不够，需要加细节

第二遍 denoise 默认 0.28（不是 0.35）。0.35 削笔触太明显。

用法：
  python gen_moyun_hires.py --nsfw --prompt "..." --scale 1.5
"""
import argparse, json, re, shutil, time, urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8188"
COMFY_OUTPUT = Path(r"D:\瑟瑟\ComfyUI\output")
COMFY_INPUT = Path(r"D:\瑟瑟\ComfyUI\input")
DEFAULT_OUT_DIR = Path(r"D:\瑟瑟\.artifacts\comfy-anima\outputs")

PRESETS = {
    "base": ("moyun, 1girl, (artistic:1.35), (fine art:1.25), (elegant composition:1.3), "
             "(negative space:1.45), (minimal composition:1.25), (expressive brush strokes:1.45), "
             "(dry brush:1.3), (ink texture:1.3), (ink and color wash:1.45), "
             "(limited palette:1.35), (subtle colors:1.3), (elegant pose:1.3), "
             "(ink outline:1.4), (clean lineart:1.35), (lineart:1.35), "
             "(flat coloring:1.35), (flat color:1.3), (minimal shading:1.3), "
             "(two tone shading:1.25), (cel shading:1.2), (comic style:1.2)"),
    "art": ("moyun, 1girl, (detailed face:1.3), (brush strokes:1.45), (lineart:1.3), "
            "(ink texture:1.3), (ink wash painting:1.4), (colored ink:1.35), "
            "(ink and color wash:1.4), (mineral pigments:1.25), (artistic:1.3), "
            "(elegant composition:1.3), (negative space:1.25)"),
}

NEG_QUALITY = ("worst quality, low quality, lowres, blurry, bad anatomy, bad hands, extra digits, "
               "fewer digits, 3d, realistic, photo")

# 风格版本：只标识「提示词 + 负向 + 采样策略」，与 LoRA 权重文件无关
STYLE_VERSION = "v5.1"
PRESETS["v5.1"] = PRESETS["base"]

NEG_TEXT = ("(text:1.6), (chinese text:1.8), (calligraphy:1.7), (seal:1.7), (red seal:1.8), "
            "(stamp:1.7), (signature:1.7), (kanji:1.6), (writing:1.6), (inscription:1.6), "
            "(lettering:1.6), (vertical text:1.6), (brush writing:1.6), (watermark:1.6), (logo:1.5), scroll")
NEG_ARTIFACT = ("(screentone:1.6), (halftone:1.6), (dot pattern:1.5), (polka dot:1.4), speckle, stipple, "
                "(paper grain:1.3), (dithering:1.4), (ink splatter:1.5), (ink stain:1.5), (ink blot:1.4), "
                "black fluid, black liquid, (speech bubble:1.6), (dialogue box:1.6), (comic panel:1.5), "
                "(panel border:1.5), (frame border:1.4), (gutter:1.4), (white outline:1.7), (white rim:1.6), "
                "(white stroke:1.6), (sticker border:1.5), (white halo:1.5), (outline:1.3), "
                "(colored outline:1.45), (yellow outline:1.5), "
                "(signboard text:1.5), (shop sign text:1.5), (multiple views:1.5), (split screen:1.45), "
                "(collage:1.45), (repeated face:1.45), (multiple girls:1.3), (picture frame:1.4), "
                "(half-closed eyes:1.4), (dead eyes:1.45), (blank stare:1.35), (empty eyes:1.35), (tareme:1.3), "
                "(realistic skin:1.5), (3d render:1.45), (photorealistic:1.45), "
                "(detailed musculature:1.4), (muscle definition:1.35), (realistic anatomy:1.3), "
                "(airbrushed:1.35), (gradient shading:1.35), (glossy skin:1.35), (subsurface scattering:1.3)")
NEG_UNFILTERED = f"{NEG_QUALITY}, {NEG_TEXT}, {NEG_ARTIFACT}"

# 画风优先：内容词权重上限（与 gen_moyun.py 保持一致）
MAX_CONTENT_W = 1.35


def clamp_content(text: str, limit: float = MAX_CONTENT_W):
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
    req = urllib.request.Request(BASE + path, data=json.dumps(data).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=60) as r:
        return json.loads(r.read())


def build(prompt, neg, w, h, seed, lora, lora_w, steps, cfg, sampler, scheduler,
          scale, steps2, denoise2):
    # 第二遍用同样的步数/CFG，但 denoise 降低以细化细节、放大分辨率
    return {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": "anima-base-v1.0.safetensors", "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": "qwen_3_06b_base.safetensors", "type": "stable_diffusion"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": "qwen_image_vae.safetensors"}},
        "4": {"class_type": "LoraLoader", "inputs": {"model": ["1", 0], "clip": ["2", 0],
              "lora_name": "anima-turbo-lora-v0.2.safetensors", "strength_model": 1.0, "strength_clip": 1.0}},
        "5": {"class_type": "LoraLoader", "inputs": {"model": ["4", 0], "clip": ["4", 1],
              "lora_name": lora, "strength_model": lora_w, "strength_clip": lora_w}},
        "6": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["5", 1]}},
        "7": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["5", 1]}},
        "8": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "9": {"class_type": "KSampler", "inputs": {"seed": seed, "steps": steps, "cfg": cfg,
              "sampler_name": sampler, "scheduler": scheduler, "denoise": 1.0,
              "model": ["5", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["8", 0]}},
        # 放大 latent
        "12": {"class_type": "LatentUpscaleBy", "inputs": {"samples": ["9", 0], "upscale_method": "nearest-exact", "scale_by": scale}},
        # 第二遍采样
        "13": {"class_type": "KSampler", "inputs": {"seed": seed + 1, "steps": steps2, "cfg": cfg,
               "sampler_name": sampler, "scheduler": scheduler, "denoise": denoise2,
               "model": ["5", 0], "positive": ["6", 0], "negative": ["7", 0], "latent_image": ["12", 0]}},
        "10": {"class_type": "VAEDecode", "inputs": {"samples": ["13", 0], "vae": ["3", 0]}},
        "11": {"class_type": "SaveImage", "inputs": {"filename_prefix": "moyun_hires_p2", "images": ["10", 0]}},
        # 第一遍（未二次采样）也解码保存，用于对比
        "14": {"class_type": "VAEDecode", "inputs": {"samples": ["9", 0], "vae": ["3", 0]}},
        "15": {"class_type": "SaveImage", "inputs": {"filename_prefix": "moyun_hires_p1", "images": ["14", 0]}},
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--neg", default=None)
    ap.add_argument("--neg-extra", default=None)
    ap.add_argument("--preset", default="v5.1", choices=list(PRESETS))
    ap.add_argument("--nsfw", action="store_true")
    ap.add_argument("--lora", default="Moyun_Anima_v5.safetensors")
    ap.add_argument("--lora-w", type=float, default=0.85)
    ap.add_argument("--seed", type=int, default=20261202)
    ap.add_argument("--w", type=int, default=832)
    ap.add_argument("--h", type=int, default=1216)
    ap.add_argument("--steps", type=int, default=8)
    ap.add_argument("--steps2", type=int, default=8)
    ap.add_argument("--cfg", type=float, default=1.5)
    ap.add_argument("--sampler", default="euler")
    ap.add_argument("--scheduler", default="simple")
    ap.add_argument("--scale", type=float, default=1.5)
    # 二次采样是「要大图时才用」的可选路径，不是默认更好。
    # 实测：moyun 的风格 = 粗笔触 + 大留白 + 纯色块，denoise 0.35 会把笔触填实、
    # 平涂加出渐变、留白里长杂点。0.28 只做轻度细化，损失小得多。
    ap.add_argument("--denoise2", type=float, default=0.28,
                    help="第二遍 denoise（默认 0.28）。0.35+ 会削笔触；直线画风推荐直接用 gen_moyun.py")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    body, clamped = clamp_content(a.prompt, MAX_CONTENT_W)
    if clamped:
        print(f"[权重钳制] {len(clamped)} 项内容词超过上限 {MAX_CONTENT_W}，已降权（画风优先）：")
        for c in clamped[:12]:
            print("    " + c)
    print(f"[style {STYLE_VERSION}] preset={a.preset}  lora={a.lora}@{a.lora_w}  "
          f"{a.w}x{a.h} -> x{a.scale}  denoise2={a.denoise2}")
    prompt = f"{PRESETS[a.preset]}, {body}"
    neg = a.neg if a.neg else NEG_UNFILTERED
    if a.neg_extra:
        neg = f"{neg}, {a.neg_extra}"
        print(f"[neg-extra] 追加: {a.neg_extra}")

    wf = build(prompt, neg, a.w, a.h, a.seed, a.lora, a.lora_w, a.steps, a.cfg,
               a.sampler, a.scheduler, a.scale, a.steps2, a.denoise2)

    t0 = time.time()
    pid = post("/prompt", {"prompt": wf, "client_id": "moyun-hires"})["prompt_id"]
    while True:
        h = get(f"/history/{pid}")
        if pid in h:
            break
        time.sleep(0.4)
    hist = h[pid]
    if hist.get("status", {}).get("status_str") == "error":
        print("ERROR", json.dumps(hist["status"], ensure_ascii=False)[:800])
        return
    imgs2 = hist["outputs"]["11"]["images"]
    src2 = COMFY_OUTPUT / imgs2[0]["subfolder"] / imgs2[0]["filename"]
    imgs1 = hist["outputs"]["15"]["images"]
    src1 = COMFY_OUTPUT / imgs1[0]["subfolder"] / imgs1[0]["filename"]

    out2 = Path(a.out) if a.out else DEFAULT_OUT_DIR / src2.name
    out2.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src2, out2)
    out1 = out2.with_name(out2.stem + "-pass1" + out2.suffix)
    shutil.copy2(src1, out1)

    dt = time.time() - t0
    print(f"OK pass2 -> {out2}  {out2.stat().st_size//1024} KB  {dt:.1f}s  "
          f"scale={a.scale}  denoise2={a.denoise2}  {int(a.w*a.scale)}x{int(a.h*a.scale)}")
    print(f"   pass1 -> {out1}  {out1.stat().st_size//1024} KB  {a.w}x{a.h}  seed={a.seed}")


if __name__ == "__main__":
    main()

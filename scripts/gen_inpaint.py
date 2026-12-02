# -*- coding: utf-8 -*-
"""
Anima 局部重绘（inpaint）：抹字 / 补背景。
链路同 gen_moyun_mix.py，但用 VAEEncode + SetLatentNoiseMask，
只重绘 mask 白区，其余保持原图。

用法：
  python gen_inpaint.py --image outputs/x.png --mask outputs/x-mask.png ^
    --prompt "plain grey wall, white mist, empty background" --nsfw ^
    --lora Moyun_Anima_v2.safetensors --lora-w 1.0 ^
    --steps 8 --cfg 1.5 --denoise 1.0 --seed 1 --out outputs/x-clean.png
"""
import argparse
import json
import shutil
import time
import urllib.request
from pathlib import Path

BASE = "http://127.0.0.1:8188"
UNET = "anima-base-v1.0.safetensors"
CLIP = "qwen_3_06b_base.safetensors"
VAE = "qwen_image_vae.safetensors"
TURBO = "anima-turbo-lora-v0.2.safetensors"
COMFY_INPUT = Path(r"D:\瑟瑟\ComfyUI\input")
COMFY_OUTPUT = Path(r"D:\瑟瑟\ComfyUI\output")
DEFAULT_OUT_DIR = Path(r"D:\瑟瑟\.artifacts\comfy-anima\outputs")

NEG_STD = (
    "worst quality, low quality, lowres, bad anatomy, bad hands, extra digits, "
    "fewer digits, watermark, signature, username, text, jpeg artifacts, blurry, "
    "displeasing, very displeasing, chromatic aberration, scan, artistic error, "
    "film grain, 3d, realistic"
)


def post(path, data):
    req = urllib.request.Request(
        BASE + path, data=json.dumps(data).encode(),
        headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return json.loads(r.read())


def get(path):
    with urllib.request.urlopen(BASE + path, timeout=120) as r:
        return json.loads(r.read())


def build(prompt, neg, image_name, mask_name, seed, l1, l1w, l2, l2w,
          steps, cfg, denoise, sampler, scheduler, grow):
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": CLIP, "type": "stable_diffusion"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
        "4": {"class_type": "LoraLoader", "inputs": {
            "model": ["1", 0], "clip": ["2", 0], "lora_name": TURBO,
            "strength_model": 1.0, "strength_clip": 1.0}},
        "20": {"class_type": "LoadImage", "inputs": {"image": image_name}},
        "21": {"class_type": "LoadImage", "inputs": {"image": mask_name}},
        "22": {"class_type": "ImageToMask", "inputs": {"image": ["21", 0], "channel": "red"}},
    }
    model, clip = ["4", 0], ["4", 1]
    if l1:
        wf["10"] = {"class_type": "LoraLoader", "inputs": {
            "model": model, "clip": clip, "lora_name": l1,
            "strength_model": l1w, "strength_clip": l1w}}
        model, clip = ["10", 0], ["10", 1]
    if l2:
        wf["11"] = {"class_type": "LoraLoader", "inputs": {
            "model": model, "clip": clip, "lora_name": l2,
            "strength_model": l2w, "strength_clip": l2w}}
        model, clip = ["11", 0], ["11", 1]

    wf["5"] = {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": clip}}
    wf["6"] = {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": clip}}
    wf["23"] = {"class_type": "VAEEncode", "inputs": {"pixels": ["20", 0], "vae": ["3", 0]}}
    wf["24"] = {"class_type": "SetLatentNoiseMask", "inputs": {
        "samples": ["23", 0], "mask": ["22", 0]}}
    wf["8"] = {"class_type": "KSampler", "inputs": {
        "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": sampler,
        "scheduler": scheduler, "denoise": denoise, "model": model,
        "positive": ["5", 0], "negative": ["6", 0], "latent_image": ["24", 0]}}
    wf["9"] = {"class_type": "VAEDecode", "inputs": {"samples": ["8", 0], "vae": ["3", 0]}}
    wf["12"] = {"class_type": "SaveImage", "inputs": {"filename_prefix": "inpaint/out", "images": ["9", 0]}}
    return wf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--image", required=True)
    ap.add_argument("--mask", required=True)
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--neg-extra", default="")
    ap.add_argument("--lora", default="Moyun_Anima_v2.safetensors")
    ap.add_argument("--lora-w", type=float, default=1.0)
    ap.add_argument("--lora2", default=None)
    ap.add_argument("--lora2-w", type=float, default=0.5)
    ap.add_argument("--seed", type=int, default=20261201)
    ap.add_argument("--steps", type=int, default=8)
    ap.add_argument("--cfg", type=float, default=1.5)
    ap.add_argument("--denoise", type=float, default=1.0)
    ap.add_argument("--sampler", default="euler")
    ap.add_argument("--scheduler", default="simple")
    ap.add_argument("--grow", type=int, default=6)
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    # "none" = 明确不挂该 LoRA（用于纯基座重绘，避免 LoRA 继续生成文字）
    if a.lora and a.lora.lower() == "none":
        a.lora = None
    if a.lora2 and a.lora2.lower() == "none":
        a.lora2 = None

    COMFY_INPUT.mkdir(parents=True, exist_ok=True)
    src_img = Path(a.image)
    src_mask = Path(a.mask)
    in_img = COMFY_INPUT / src_img.name
    in_mask = COMFY_INPUT / src_mask.name
    shutil.copy2(src_img, in_img)
    shutil.copy2(src_mask, in_mask)

    neg = NEG_STD
    if a.neg_extra:
        neg = f"{neg}, {a.neg_extra.strip().rstrip(',')}"

    wf = build(a.prompt, neg, in_img.name, in_mask.name, a.seed,
               a.lora, a.lora_w, a.lora2, a.lora2_w,
               a.steps, a.cfg, a.denoise, a.sampler, a.scheduler, a.grow)

    t0 = time.time()
    pid = post("/prompt", {"prompt": wf, "client_id": "inpaint"})["prompt_id"]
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
            return
    raise SystemExit("timeout")


if __name__ == "__main__":
    main()

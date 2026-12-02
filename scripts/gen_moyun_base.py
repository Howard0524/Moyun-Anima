# -*- coding: utf-8 -*-
"""
anima-base 直连出图（不带 turbo 蒸馏 LoRA，可跑标准 28 步 / CFG 6.5）。

用途：自训练 Anima LoRA（Moyun_Anima_v2 等）在 D-T1 固定采样参数下的出图。
与 gen_moyun.py 的区别：链里不含 anima-turbo-lora-v0.2，因此 8 步 / CFG1.5 不适用，
改用 D-T1 的 steps 28 / CFG 6.5 / dpmpp_2m / karras。

用法：
  python gen_moyun_base.py --prompt "moyun, 1girl, ..." --nsfw ^
    --lora Moyun_Anima_v2-000009.safetensors --lora-w 0.85 --seed 123 --w 832 --h 1216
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
COMFY_OUTPUT = Path(r"D:\瑟瑟\ComfyUI\output")
DEFAULT_OUT_DIR = Path(r"D:\瑟瑟\.artifacts\comfy-anima\outputs")

# D-T1 标准负向（一字不改）
NEG_STD = (
    "worst quality, low quality, lowres, bad anatomy, bad hands, extra digits, "
    "fewer digits, watermark, signature, username, text, jpeg artifacts, blurry, "
    "displeasing, very displeasing, chromatic aberration, scan, artistic error, "
    "film grain, 3d, realistic"
)
# 自训练水墨 LoRA 对题字/印章敏感：在标准负向之上追加压制词（只追加，不删词）
NEG_NSFW = NEG_STD + (
    ", (chinese text:1.6), (seal:1.5), (calligraphy:1.4), (vertical text:1.3), "
    "inscription, lettering, kanji, scroll"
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


def build_wf(prompt, neg, w, h, seed, lora, lora_w, steps, cfg, sampler, scheduler):
    wf = {
        "1": {"class_type": "UNETLoader", "inputs": {"unet_name": UNET, "weight_dtype": "default"}},
        "2": {"class_type": "CLIPLoader", "inputs": {"clip_name": CLIP, "type": "stable_diffusion"}},
        "3": {"class_type": "VAELoader", "inputs": {"vae_name": VAE}},
        "4": {"class_type": "CLIPTextEncode", "inputs": {"text": prompt, "clip": ["2", 0]}},
        "5": {"class_type": "CLIPTextEncode", "inputs": {"text": neg, "clip": ["2", 0]}},
        "6": {"class_type": "EmptyLatentImage", "inputs": {"width": w, "height": h, "batch_size": 1}},
        "7": {"class_type": "KSampler", "inputs": {
            "seed": seed, "steps": steps, "cfg": cfg, "sampler_name": sampler,
            "scheduler": scheduler, "denoise": 1.0,
            "model": ["1", 0], "positive": ["4", 0], "negative": ["5", 0],
            "latent_image": ["6", 0]}},
        "8": {"class_type": "VAEDecode", "inputs": {"samples": ["7", 0], "vae": ["3", 0]}},
        "9": {"class_type": "SaveImage", "inputs": {"filename_prefix": "moyunbase/out", "images": ["8", 0]}},
    }
    if lora:
        wf["10"] = {"class_type": "LoraLoader", "inputs": {
            "model": ["1", 0], "clip": ["2", 0], "lora_name": lora,
            "strength_model": lora_w, "strength_clip": lora_w}}
        wf["4"]["inputs"]["clip"] = ["10", 1]
        wf["5"]["inputs"]["clip"] = ["10", 1]
        wf["7"]["inputs"]["model"] = ["10", 0]
    return wf


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--prompt", required=True)
    ap.add_argument("--nsfw", action="store_true", help="负向追加去字压制（不删标准词）")
    ap.add_argument("--neg", default=None, help="完全自定义负向（覆盖 --nsfw）")
    ap.add_argument("--lora", default=None)
    ap.add_argument("--lora-w", type=float, default=0.85)
    ap.add_argument("--seed", type=int, default=20261130)
    ap.add_argument("--w", type=int, default=832)
    ap.add_argument("--h", type=int, default=1216)
    ap.add_argument("--steps", type=int, default=28)
    ap.add_argument("--cfg", type=float, default=6.5)
    ap.add_argument("--sampler", default="dpmpp_2m")
    ap.add_argument("--scheduler", default="karras")
    ap.add_argument("--out", default=None)
    a = ap.parse_args()

    neg = a.neg if a.neg else (NEG_NSFW if a.nsfw else NEG_STD)
    wf = build_wf(a.prompt, neg, a.w, a.h, a.seed, a.lora, a.lora_w,
                  a.steps, a.cfg, a.sampler, a.scheduler)
    t0 = time.time()
    pid = post("/prompt", {"prompt": wf, "client_id": "moyun-base"})["prompt_id"]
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

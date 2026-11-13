#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""slide-master 质感路线：整页底图生成器。

调用 Agnes 免费生图通道（agnes-image-2.5-flash），生成整页视觉底图。
- 支持单张与批量（批量自动限流退避）
- 底图提示词按 visual-gen.md 结构组装
- 输出 PNG + 回执 JSON（含 sha256、提示词、通道、耗时）

用法：
  python gen_background.py --spec bg_spec.json --out output/backgrounds
  python gen_background.py --prompt "..." --size 1920x1080 --out output/bg.png
"""
from __future__ import annotations

import argparse
import os
import hashlib
import json
import time
import urllib.request
from pathlib import Path

ENDPOINT = "https://apihub.agnes-ai.cn/v1/images/generations"
MODEL = "agnes-image-2.5-flash"
ENV_PATH = os.environ.get("SLIDE_MASTER_ENV_FILE", "")


def load_env(fp: str) -> dict:
    env = {}
    try:
        with open(fp, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line and not line.startswith("#") and "=" in line:
                    k, v = line.split("=", 1)
                    env[k.strip()] = v.strip().strip('"').strip("'")
    except FileNotFoundError:
        pass
    return env


def build_prompt(spec: dict) -> str:
    """按 visual-gen.md 结构组装底图提示词。"""
    parts = []
    parts.append(f"{spec.get('aspect', '16:9')} presentation slide background")
    if spec.get("size"):
        parts.append(spec["size"].replace("x", "x"))
    if spec.get("style_direction"):
        parts.append(spec["style_direction"])
    if spec.get("palette"):
        parts.append("color scheme: " + spec["palette"])
    if spec.get("composition"):
        parts.append(spec["composition"])
    if spec.get("material_light"):
        parts.append(spec["material_light"])
    parts.append("NO text NO letters NO words NO numbers")
    parts.append(spec.get("quality", "high-end editorial quality, premium corporate design"))
    return ", ".join(parts)


def gen_one(prompt: str, size: str, key: str, out_png: Path, retries: int = 4) -> dict:
    payload = json.dumps({"model": MODEL, "prompt": prompt, "size": size, "n": 1}).encode()
    headers = {"Authorization": "Bearer " + key, "Content-Type": "application/json"}
    rec = {"prompt": prompt, "size": size, "model": MODEL, "status": "fail"}
    for attempt in range(retries):
        req = urllib.request.Request(ENDPOINT, data=payload, headers=headers, method="POST")
        t0 = time.time()
        try:
            with urllib.request.urlopen(req, timeout=180) as r:
                body = json.loads(r.read().decode())
            url = (body.get("data") or [{}])[0].get("url")
            if not url:
                raise RuntimeError("no url in response")
            out_png.parent.mkdir(parents=True, exist_ok=True)
            urllib.request.urlretrieve(url, out_png)
            rec.update({
                "status": "pass",
                "file": out_png.name,
                "sha256": hashlib.sha256(out_png.read_bytes()).hexdigest(),
                "bytes": out_png.stat().st_size,
                "elapsed_s": round(time.time() - t0, 1),
                "source_url": url,
                "attempts": attempt + 1,
            })
            return rec
        except Exception as e:
            code = getattr(e, "code", "")
            rec["last_error"] = f"{type(e).__name__} {code}"
            time.sleep(8 + attempt * 8)
    return rec


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--spec", help="批量规格 JSON（含 backgrounds 数组）")
    ap.add_argument("--prompt", help="单张提示词")
    ap.add_argument("--size", default="1920x1080")
    ap.add_argument("--out", required=True, help="输出目录或文件")
    args = ap.parse_args()

    key = os.environ.get("APHUB_AGNES_API_KEY", "") or (load_env(ENV_PATH).get("APHUB_AGNES_API_KEY", "") if ENV_PATH else "")
    if not key:
        raise SystemExit("Set APHUB_AGNES_API_KEY, or explicitly set SLIDE_MASTER_ENV_FILE to your own env file")

    out = Path(args.out)
    receipt = {"channel": "agnes", "model": MODEL, "items": []}

    if args.spec:
        spec = json.loads(Path(args.spec).read_text(encoding="utf-8"))
        for item in spec.get("backgrounds", []):
            prompt = build_prompt(item)
            png = out / (item["id"] + ".png")
            rec = gen_one(prompt, item.get("size", args.size), key, png)
            rec["id"] = item["id"]
            receipt["items"].append(rec)
            print(f"{item['id']}: {rec['status']} {rec.get('elapsed_s','')}s")
            time.sleep(5)  # 限流退避
    elif args.prompt:
        png = out if out.suffix == ".png" else (out / "background.png")
        rec = gen_one(args.prompt, args.size, key, png)
        receipt["items"].append(rec)
        print(f"single: {rec['status']} {rec.get('elapsed_s','')}s")
    else:
        raise SystemExit("need --spec or --prompt")

    receipt["ok"] = sum(1 for i in receipt["items"] if i["status"] == "pass")
    receipt["total"] = len(receipt["items"])
    rp = (out / "gen-receipt.json") if out.suffix != ".png" else out.with_suffix(".receipt.json")
    rp.parent.mkdir(parents=True, exist_ok=True)
    rp.write_text(json.dumps(receipt, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"receipt: {rp}  ({receipt['ok']}/{receipt['total']} ok)")


if __name__ == "__main__":
    main()

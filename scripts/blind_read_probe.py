#!/usr/bin/env python3
"""Create an anonymous PNG-only review pack and keep the candidate map private."""
from __future__ import annotations

import argparse
import hashlib
import json
import random
import struct
from pathlib import Path
from typing import Any

PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"
STRIP_CHUNKS = {b"tEXt", b"zTXt", b"iTXt", b"eXIf"}


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def strip_png_metadata(data: bytes) -> bytes:
    if not data.startswith(PNG_SIGNATURE):
        raise ValueError("Only PNG renders are accepted")
    output = bytearray(PNG_SIGNATURE)
    offset = len(PNG_SIGNATURE)
    saw_iend = False
    while offset < len(data):
        if offset + 12 > len(data):
            raise ValueError("Truncated PNG chunk")
        length = struct.unpack_from(">I", data, offset)[0]
        chunk_type = data[offset + 4:offset + 8]
        end = offset + 12 + length
        if end > len(data):
            raise ValueError("PNG chunk length exceeds file size")
        chunk = data[offset:end]
        if chunk_type not in STRIP_CHUNKS:
            output.extend(chunk)
        if chunk_type == b"IEND":
            saw_iend = True
            if end != len(data):
                raise ValueError("Unexpected data after PNG IEND")
            break
        offset = end
    if not saw_iend:
        raise ValueError("PNG IEND chunk is missing")
    return bytes(output)


def prepare(manifest: dict[str, Any], outdir: Path, seed: int) -> dict[str, Any]:
    items = manifest.get("items")
    if not isinstance(items, list) or len(items) < 2:
        raise ValueError("manifest.items must contain at least two candidates")
    if outdir.exists():
        raise FileExistsError(f"Refusing to overwrite existing output directory: {outdir}")

    candidates = []
    seen = set()
    for item in items:
        if not isinstance(item, dict):
            raise ValueError("Each item must be an object")
        candidate_id = item.get("candidate_id")
        image_path = Path(item.get("image", ""))
        if not isinstance(candidate_id, str) or not candidate_id or candidate_id in seen:
            raise ValueError(f"Missing or duplicate candidate_id: {candidate_id!r}")
        seen.add(candidate_id)
        raw = image_path.read_bytes()
        clean = strip_png_metadata(raw)
        candidates.append((candidate_id, clean))

    random.Random(seed).shuffle(candidates)
    outdir.mkdir(parents=True)
    review_dir = outdir / "review"
    private_dir = outdir / "private"
    review_dir.mkdir()
    private_dir.mkdir()

    public_items = []
    private_map = []
    for index, (candidate_id, clean) in enumerate(candidates):
        label = chr(ord("A") + index) if index < 26 else f"X{index + 1:02d}"
        filename = f"candidate-{label}.png"
        (review_dir / filename).write_bytes(clean)
        digest = sha256_bytes(clean)
        public_items.append({"label": label, "image": filename, "sha256": digest})
        private_map.append({"label": label, "candidate_id": candidate_id, "sha256": digest})

    brief = manifest.get("task_brief", "Review the anonymous slides against the stated task.")
    (review_dir / "reviewer-instructions.md").write_text(
        "# Blind review\n\n"
        + str(brief).strip()
        + "\n\nReview every candidate image at full size. Do not guess the author or tool. "
          "Record first-read understanding before giving scores. Follow the independent blind-read protocol.\n",
        encoding="utf-8"
    )
    (review_dir / "candidates.json").write_text(
        json.dumps({"items": public_items}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    (private_dir / "blind-key.json").write_text(
        json.dumps({"seed": seed, "mapping": private_map}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8"
    )
    return {
        "status": "pass",
        "candidate_count": len(candidates),
        "review_directory": str(review_dir),
        "private_key": str(private_dir / "blind-key.json"),
        "seed": seed
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--outdir", required=True, type=Path)
    parser.add_argument("--seed", required=True, type=int)
    args = parser.parse_args()
    try:
        manifest = json.loads(args.manifest.read_text(encoding="utf-8-sig"))
        result = prepare(manifest, args.outdir, args.seed)
    except Exception as exc:
        result = {"status": "fail", "error": f"{type(exc).__name__}: {exc}"}
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result["status"] == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())

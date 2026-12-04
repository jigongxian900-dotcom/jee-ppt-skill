"""Verify that an existing PNG revision changes pixels only in its intended region."""
import argparse
import hashlib
import io
import json
from pathlib import Path

from PIL import Image, ImageChops


def load_png(path):
    data = path.read_bytes()
    with Image.open(io.BytesIO(data)) as image:
        if image.format != "PNG" or getattr(image, "n_frames", 1) != 1:
            raise ValueError("Use single-frame PNG files at the original canvas size")
        return image.convert("RGBA"), hashlib.sha256(data).hexdigest()


def verify(before, after, region):
    original, original_hash = load_png(before)
    revision, revision_hash = load_png(after)
    if original.size != revision.size:
        raise ValueError("Original and revision must have the same canvas size")
    x, y, width, height = region
    right, bottom = x + width, y + height
    if x < 0 or y < 0 or width <= 0 or height <= 0 or right > original.width or bottom > original.height:
        raise ValueError("Revision region is outside the canvas")
    differences = ImageChops.difference(original, revision).split()
    changed_boxes = [box for channel in differences if (box := channel.getbbox())]
    changed = None
    if changed_boxes:
        changed = (
            min(box[0] for box in changed_boxes), min(box[1] for box in changed_boxes),
            max(box[2] for box in changed_boxes), max(box[3] for box in changed_boxes),
        )
    report = {"before_sha256": original_hash, "after_sha256": revision_hash,
              "allowed_xywh": region, "changed_box": changed}
    if changed is None:
        return {"status": "fail", **report, "reason": "No pixels changed"}
    left, top, far_right, far_bottom = changed
    if left < x or top < y or far_right > right or far_bottom > bottom:
        return {"status": "fail", **report, "reason": "Pixels changed outside the selected region"}
    return {"status": "pass", **report}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("before", type=Path)
    parser.add_argument("after", type=Path)
    parser.add_argument("--region", type=int, nargs=4, required=True, metavar=("X", "Y", "WIDTH", "HEIGHT"))
    args = parser.parse_args()
    try:
        report = verify(args.before, args.after, args.region)
    except (OSError, ValueError) as error:
        report = {"status": "fail", "reason": str(error)}
    print(json.dumps(report, ensure_ascii=False))
    return 0 if report["status"] == "pass" else 2


if __name__ == "__main__":
    raise SystemExit(main())

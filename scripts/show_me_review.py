"""Package a small, self-contained visual review from rendered PowerPoint pages."""

import argparse
import base64
import hashlib
import json
from mimetypes import guess_type
from pathlib import Path

TEMPLATE = Path(__file__).resolve().parents[1] / "assets/show-me-review.html"


def image_uri(path):
    mime, _ = guess_type(path)
    if mime not in {"image/png", "image/jpeg", "image/webp"}:
        raise ValueError(f"Review image must be PNG, JPG, or WebP: {path}")
    return f"data:{mime};base64," + base64.b64encode(path.read_bytes()).decode("ascii")


def add_image(page, field, path):
    uri = image_uri(path)
    page[field] = uri
    page[field + "Hash"] = hashlib.sha256(base64.b64decode(uri.split(",", 1)[1])).hexdigest()


def build(manifest, output):
    src = json.loads(manifest.read_text(encoding="utf-8-sig"))
    pages = []
    page_numbers = set()
    page_ids = set()
    for item in src["pages"]:
        number = item["page"]
        if not isinstance(number, int) or number < 1 or number in page_numbers:
            raise ValueError(f"Invalid or duplicate reference page: {number}")
        page_numbers.add(number)
        slide_id = item.get("id", f"page-{number}")
        if not isinstance(slide_id, str) or not slide_id or slide_id in page_ids:
            raise ValueError(f"Invalid or duplicate slide ID: {slide_id}")
        page_ids.add(slide_id)
        page = {"page": number, "id": slide_id, "title": item["title"]}
        add_image(page, "render", manifest.parent / item["render"])
        if item.get("original"):
            add_image(page, "original", manifest.parent / item["original"])
        if item.get("draft"):
            add_image(page, "draft", manifest.parent / item["draft"])
        if item.get("comparison"):
            page["comparison"] = item["comparison"]
        pages.append(page)
    if not pages:
        raise ValueError("Add at least one rendered page")
    project_id = src.get("project_id")
    if project_id is not None and (not isinstance(project_id, str) or not project_id.strip()):
        raise ValueError("project_id must be a nonempty string")
    data = json.dumps({"title": src["title"], "pages": pages}, ensure_ascii=False)
    project_id = project_id or hashlib.sha256(data.encode("utf-8")).hexdigest()[:16]
    data = json.dumps({"title": src["title"], "projectId": project_id, "pages": pages,
                       "startCompare": src.get("start_in_comparison", False) is True},
                      ensure_ascii=False).replace("<", "\\u003c")
    html = TEMPLATE.read_text(encoding="utf-8")
    html = html.replace("%%REVIEW_DATA%%", data)
    output.parent.mkdir(exist_ok=True, parents=True)
    output.write_text(html, encoding="utf-8")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    build(args.manifest, args.output)

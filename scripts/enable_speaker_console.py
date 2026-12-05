"""Bundle a local two-window speaker console with an authored offline deck."""
from base64 import b64encode
from hashlib import sha256
import argparse
import json
from pathlib import Path
import re


ASSET = Path(__file__).resolve().parents[1] / "assets/speaker-console.js"
FORMATS = {".png":"image/png", ".jpg":"image/jpeg", ".jpeg":"image/jpeg", ".webp":"image/webp"}


def pacing(slides):
    segments = []
    start = None
    for i, slide in enumerate([*slides, {"motion": True}], 1):
        if not slide.get("motion") and start is None:
            start = i
        if slide.get("motion") and start is not None:
            if i - start >= 12:
                segments.append({"first":start, "last":i-1, "pages":i-start,
                                 "level":"review" if i-start<20 else "priority_review"})
            start = None
    return segments


def attach_console(raw, config):
    if "window.slideMasterPresenter" not in raw or "data-sm-console-actions" not in raw:
        raise ValueError("The offline deck must provide window.slideMasterPresenter and data-sm-console-actions")
    if re.search(r'\bid\s*=\s*["\']sm-console-config["\']', raw):
        raise ValueError("Use the editable stage before the speaker console was added")
    if not re.search(r"</body\s*>", raw, re.IGNORECASE):
        raise ValueError("Missing body closing tag")
    payload = json.dumps(config, ensure_ascii=False).replace("<", "\\u003c")
    snippet = '<script type="application/json" id="sm-console-config">'+payload+"</script><script>"+ASSET.read_text(encoding="utf-8")+"</script>"
    return re.sub(r"</body\s*>", lambda _m: snippet+"</body>", raw, count=1, flags=re.IGNORECASE)


def build(html, manifest, output, report=None):
    if output.resolve() == html.resolve():
        raise ValueError("Use a new output file")
    raw = html.read_text(encoding="utf-8")
    config = json.loads(manifest.read_text(encoding="utf-8-sig"))
    items = config.get("slides", [])
    if not isinstance(config.get("title"),str) or not config["title"].strip() or not items:
        raise ValueError("Set a console title and ordered slide list")
    if len({item["id"] for item in items})!=len(items):
        raise ValueError("Slide IDs must be unique")
    supported = config.get("audience_languages", [])
    if not isinstance(supported,list) or any(lang not in {"zh","en"} for lang in supported) or len(set(supported))!=len(supported):
        raise ValueError("audience_languages may contain zh and en")
    result = {"slides":len(items),"static_runs":pacing(items)}
    base = manifest.parent.resolve()
    for slide in items:
        if not isinstance(slide.get("title"),str) or not isinstance(slide.get("notes"),dict) or set(slide["notes"])!={"zh","en"}:
            raise ValueError("Every slide needs a title and zh/en notes")
        if not all(isinstance(value,str) for value in slide["notes"].values()):
            raise ValueError("Speaker notes must be text")
        if "preview" not in slide:
            continue
        image = (base / slide["preview"]).resolve(strict=True)
        image.relative_to(base)
        mime = FORMATS.get(image.suffix.lower())
        if mime is None:
            raise ValueError("Slide previews must be PNG, JPEG or WebP")
        slide["preview"] = f"data:{mime};base64," + b64encode(image.read_bytes()).decode("ascii")
    identity = raw + json.dumps(config,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    config["bundle_id"] = sha256(identity.encode("utf-8")).hexdigest()[:16]
    final = attach_console(raw, config)
    output.parent.mkdir(parents=True,exist_ok=True)
    output.write_text(final,encoding="utf-8")
    if report:
        report.write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding="utf-8")
    return result


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("html",type=Path)
    parser.add_argument("manifest",type=Path)
    parser.add_argument("--out",type=Path,required=True)
    parser.add_argument("--report",type=Path)
    args=parser.parse_args()
    print(json.dumps(build(args.html,args.manifest,args.out,args.report),ensure_ascii=False))

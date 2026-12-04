"""Compile and validate a prepared SlideMuse page using its installed backend."""

import argparse
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys


def rebuild(slidemuse, page, output, python=None):
    entry = (Path(slidemuse) / "slidemuse.py").resolve(strict=True)
    work = Path(page).resolve(strict=True)
    output = Path(output).resolve()
    manifest = work / "manifest.json"
    request = work / "page_request.json"
    if not manifest.is_file() or not request.is_file():
        raise ValueError("Pass a prepared SlideMuse page with its completed manifest.json.")
    if output.exists():
        raise FileExistsError(f"Keep the current delivery and choose a new output: {output}")
    candidates = (entry.parent / ".venv/Scripts/python.exe", entry.parent / ".venv/bin/python")
    runtime = python or next((item for item in candidates if item.is_file()), sys.executable)
    command = [str(runtime), str(entry), "rebuild", "--offline", "page"]
    subprocess.run([*command, "build", str(work)], check=True)
    validation = subprocess.run([*command, "validate", str(work)], check=True, capture_output=True)
    report = json.loads(validation.stdout.decode("utf-8-sig"))
    if report.get("passed") is not True:
        raise ValueError(f"SlideMuse validation did not pass: {work}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with (work / "page.pptx").open("rb") as source, output.open("xb") as target:
        shutil.copyfileobj(source, target)
    return {
        "pptx": str(output),
        "sha256": hashlib.sha256(output.read_bytes()).hexdigest(),
        "native_tables": report.get("native_tables"),
        "editable_text_shapes": report.get("editable_text_shapes"),
        "office_render": "not_run",
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--slidemuse", type=Path, required=True, help="Installed SlideMuse skill directory.")
    parser.add_argument("--page", type=Path, required=True, help="Prepared page directory, not the run root.")
    parser.add_argument("--output", type=Path, required=True, help="New PPTX path.")
    parser.add_argument("--python", type=Path, help="Optional interpreter with SlideMuse dependencies.")
    args = parser.parse_args()
    try:
        result = rebuild(args.slidemuse, args.page, args.output, args.python)
    except subprocess.CalledProcessError as error:
        parser.exit(error.returncode, (error.stderr or str(error).encode()).decode(errors="replace") + "\n")
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()

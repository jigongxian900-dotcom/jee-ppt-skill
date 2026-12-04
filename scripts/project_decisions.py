"""Read the current user decisions for one production stage of a slide project."""

import argparse
import json
from pathlib import Path


STAGES = ("brief", "content", "design", "build", "review", "handoff")
STATUSES = ("confirmed", "proposed", "withdrawn")


def recall(project, stage, page=None):
    records = project.get("decisions", [])
    if not isinstance(records, list):
        raise ValueError("decisions must be an array")

    latest = {}
    for index, record in enumerate(records, 1):
        if not isinstance(record, dict):
            raise ValueError(f"Decision {index} must be an object")
        for key in ("id", "text", "source"):
            if not isinstance(record.get(key), str) or not record[key].strip():
                raise ValueError(f"Decision {index} needs a nonempty {key}")
        status = record.get("status")
        if status not in STATUSES:
            raise ValueError(f"Decision {index} needs a valid status")
        stages = record.get("stages", list(STAGES))
        if not isinstance(stages, list) or not stages or any(item not in STAGES for item in stages):
            raise ValueError(f"Decision {index} needs valid stages")
        scope = record.get("page")
        if scope is not None and (not isinstance(scope, str) or not scope.strip()):
            raise ValueError(f"Decision {index} needs a valid page")
        if status != "proposed":
            latest[record["id"], scope] = {**record, "stages": stages}

    result = {}
    scopes = (None, page) if page else (None,)
    for requested_scope in scopes:
        for (decision_id, scope), record in latest.items():
            if scope == requested_scope and record["status"] == "confirmed" and stage in record["stages"]:
                result[decision_id] = record
    return {"stage": stage, "page": page, "decisions": list(result.values())}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path)
    parser.add_argument("--stage", choices=STAGES, required=True)
    parser.add_argument("--page", help="Stable page ID")
    args = parser.parse_args()
    try:
        project = json.loads(args.project.read_text(encoding="utf-8-sig"))
        if not isinstance(project, dict):
            raise ValueError("Project file must contain a JSON object")
        result = recall(project, args.stage, args.page)
    except (OSError, ValueError) as error:
        parser.error(str(error))
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()

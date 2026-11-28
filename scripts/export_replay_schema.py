"""Generate the browser contract bundle from explicitly public Python records."""

import argparse
import json
from pathlib import Path

from pydantic.json_schema import models_json_schema

from cut_in_control.replay_contracts import PUBLIC_RECORDS


ROOT = Path(__file__).resolve().parents[1]
DESTINATION = ROOT / "apps/web/src/contracts/replay-v1.schema.json"


def export() -> str:
    refs, schema = models_json_schema(
        [(model, "validation") for model in PUBLIC_RECORDS.values()]
    )
    document = {
        "$schema": "https://json-schema.org/draft/2020-12/schema",
        "$id": "urn:cut-in:replay:v1",
        "title": "ReplayRecords",
        "type": "object",
        "additionalProperties": False,
        "required": list(PUBLIC_RECORDS),
        "properties": {
            name: refs[(model, "validation")] for name, model in PUBLIC_RECORDS.items()
        },
        **schema,
    }
    return json.dumps(document, indent=2, ensure_ascii=False, sort_keys=True) + "\n"


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    contents = export()
    if args.check:
        if DESTINATION.read_text() != contents:
            raise SystemExit(f"Generated schema is stale: {DESTINATION.relative_to(ROOT)}")
    else:
        DESTINATION.write_text(contents)

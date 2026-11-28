"""Export the contract as JSON Schema: `just schema` -> contracts/schema/*.json."""

from __future__ import annotations

import json
from pathlib import Path

from warmgift_contracts.schema import EXPORTED_MODELS

SCHEMA_DIR = Path(__file__).resolve().parent.parent / "schema"


def render() -> dict[str, str]:
    """Return {filename: json text} for every exported model."""
    return {
        f"{name}.json": json.dumps(model.model_json_schema(), indent=2, sort_keys=True) + "\n"
        for name, model in EXPORTED_MODELS.items()
    }


def main() -> None:
    SCHEMA_DIR.mkdir(exist_ok=True)
    for filename, text in render().items():
        (SCHEMA_DIR / filename).write_text(text)
        print(f"wrote {SCHEMA_DIR / filename}")


if __name__ == "__main__":
    main()

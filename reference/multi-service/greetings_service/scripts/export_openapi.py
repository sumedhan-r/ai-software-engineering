"""Write the OpenAPI contract the frontend is built against.

The backend is the source of truth: change a router or schema, run this, commit both.
tests/contract/test_openapi.py fails while the committed file is out of date.

    # from reference/multi-service/greetings_service/
    python scripts/export_openapi.py
"""

import json
from pathlib import Path
from typing import Any

import yaml

from app.main import app

CONTRACT = Path(__file__).resolve().parents[2] / "contract" / "greetings_service.openapi.yaml"


def current_contract() -> dict[str, Any]:
    """The contract as the running app would serve it at /openapi.json, as plain JSON types."""
    contract: dict[str, Any] = json.loads(json.dumps(app.openapi()))
    return contract


def main() -> None:
    CONTRACT.write_text(yaml.safe_dump(current_contract(), sort_keys=False, allow_unicode=True))
    print(f"Wrote {CONTRACT}")


if __name__ == "__main__":
    main()

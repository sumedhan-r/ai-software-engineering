"""The committed contract must match what the app serves, or the frontend is typed against a stale API."""

import json
from pathlib import Path

import yaml

from app.main import app

CONTRACT = Path(__file__).resolve().parents[3] / "contract" / "greetings_service.openapi.yaml"


def test_committed_contract_matches_app() -> None:
    committed = yaml.safe_load(CONTRACT.read_text())
    current = json.loads(json.dumps(app.openapi()))
    assert committed == current, "Contract is stale: run python scripts/export_openapi.py and commit the result"

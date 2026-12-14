"""Setup works without FastAPI, and @instrument records spans once telemetry is set up."""

import sys
from pathlib import Path

import pytest
from opentelemetry import trace

from shared.telemetry import instrument, load_config, setup_telemetry, shutdown_telemetry

SETTINGS = """
telemetry:
  service_name: test-service
  exporters:
    - provider: console
      console: {}
"""


@pytest.fixture
def settings_file(tmp_path: Path) -> Path:
    path = tmp_path / "settings.yaml"
    path.write_text(SETTINGS)
    return path


def test_load_config_reads_service_settings(settings_file: Path) -> None:
    config = load_config(settings_file)
    assert config.service_name == "test-service"
    assert [e.provider for e in config.get_enabled_exporters()] == ["console"]


def test_load_config_requires_existing_file(tmp_path: Path) -> None:
    with pytest.raises(FileNotFoundError):
        load_config(tmp_path / "missing.yaml")


async def test_setup_without_fastapi_and_instrument(settings_file: Path) -> None:
    publisher = await setup_telemetry(load_config(settings_file))
    try:
        assert publisher.get_exporter_count() == 1
        assert "fastapi" not in sys.modules
        assert "shared.telemetry.exporters.azure_monitor" not in sys.modules

        @instrument(span_name="work")
        def work() -> str:
            assert trace.get_current_span().is_recording()
            return "done"

        assert work() == "done"
    finally:
        await shutdown_telemetry()

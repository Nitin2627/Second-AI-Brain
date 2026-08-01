import json
from pathlib import Path
from unittest.mock import patch

import pytest
from typer.testing import CliRunner

from src.capture.capture import app
from src.capture.detectors import CaptureError, detect_input
from src.capture.storage import store_capture
from src import config


def test_detect_text_note():
    capture_input = detect_input(text="My test note.")
    assert capture_input.type == "note"
    assert capture_input.content == "My test note."


def test_detect_url_invalid():
    with pytest.raises(CaptureError):
        detect_input(url="ftp://example.com")


@patch("src.capture.detectors.requests.get")
def test_detect_url(mock_get):
    class DummyResponse:
        status_code = 200
        text = "<html><head><title>Test</title></head><body>Hello</body></html>"

        def raise_for_status(self):
            pass

    mock_get.return_value = DummyResponse()
    capture_input = detect_input(url="https://example.com")
    assert capture_input.type == "link"
    assert "Test" in capture_input.content


def test_detect_file(tmp_path):
    file_path = tmp_path / "note.txt"
    file_path.write_text("Hello file capture.", encoding="utf-8")
    capture_input = detect_input(file_path=file_path)
    assert capture_input.type == "file"
    assert "Hello file capture." in capture_input.content
    assert capture_input.raw_bytes == b"Hello file capture."


def test_store_capture_creates_files(tmp_path, monkeypatch):
    monkeypatch.setattr(config, "RAW_DIR", tmp_path)
    capture_input = detect_input(text="My note to store.")
    result = store_capture(capture_input)
    assert result.raw_path.exists()
    assert result.meta_path.exists()
    meta = json.loads(result.meta_path.read_text(encoding="utf-8"))
    assert meta["type"] == "note"
    assert meta["processed"] is False


def test_cli_main_text_note():
    runner = CliRunner()
    result = runner.invoke(app, ["Hello from CLI"])
    assert result.exit_code == 0
    assert "Captured note" in result.output

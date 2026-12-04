"""Command-line smoke tests."""

import json

import pytest

from dft_studio.cli import main


def test_cli_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc:
        main(["--version"])
    assert exc.value.code == 0
    assert "dft-studio 0.1.0" in capsys.readouterr().out


def test_spectral_demo_is_labelled_synthetic(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["demo-spectral-leakage"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["evidence"].startswith("S1")
    assert "does not extend observation time" in payload["note"]

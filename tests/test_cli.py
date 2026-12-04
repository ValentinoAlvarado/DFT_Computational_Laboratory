"""Tests for the initial command-line interface."""

import pytest

from dft_studio.cli import main


def test_cli_returns_success_without_arguments() -> None:
    assert main([]) == 0


def test_cli_reports_version(capsys: pytest.CaptureFixture[str]) -> None:
    with pytest.raises(SystemExit) as exc_info:
        main(["--version"])

    assert exc_info.value.code == 0
    assert "dft-studio 0.1.0" in capsys.readouterr().out

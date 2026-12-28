"""CLI tests: most run in-process for coverage, one spawns the real entry point."""

from __future__ import annotations

import json
import subprocess
import sys

import pytest

from raqam.cli import main


def test_amount_in_words(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["1234.75", "--currency", "EGP"]) == 0
    out = capsys.readouterr().out
    assert "ألف ومئتان" in out
    assert "قرشًا" in out


def test_json_output(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["12", "--currency", "SAR", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["currency"] == "SAR"
    assert payload["major"] == 12
    assert "ريالًا" in payload["text"]


def test_a_dinar_currency_defaults_to_three_decimals(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["12.345", "--currency", "KWD", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert payload["minor"] == 345


def test_no_minor_and_no_wrap(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["250.75", "--no-minor", "--no-wrap"]) == 0
    assert capsys.readouterr().out.strip() == "مئتان وواحد وخمسون جنيهًا"


def test_currencies_list(capsys: pytest.CaptureFixture[str]) -> None:
    assert main(["currencies"]) == 0
    assert "EGP" in capsys.readouterr().out
    assert main(["currencies", "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert {"code": "EGP", "name": "الجنيه المصري"} in payload


def test_a_file_of_amounts(tmp_path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "amounts.txt"
    path.write_text("1\n2\n3\n", encoding="utf-8")
    assert main(["--file", str(path)]) == 0
    assert capsys.readouterr().out.count("لا غير") == 3


def test_a_file_of_amounts_as_json(tmp_path, capsys: pytest.CaptureFixture[str]) -> None:
    path = tmp_path / "amounts.txt"
    path.write_text("1\n2\n", encoding="utf-8")
    assert main(["--file", str(path), "--json"]) == 0
    payload = json.loads(capsys.readouterr().out)
    assert len(payload) == 2


def test_usage_errors(capsys: pytest.CaptureFixture[str]) -> None:
    assert main([]) == 2
    assert "needs an amount" in capsys.readouterr().err
    assert main(["abc"]) == 2
    assert "not a number" in capsys.readouterr().err
    assert main(["1", "--currency", "XYZ"]) == 2
    assert "unknown currency" in capsys.readouterr().err
    assert main(["words"]) == 2
    assert "words needs" in capsys.readouterr().err


def test_the_real_entry_point_runs() -> None:
    """One subprocess test: proves `python -m raqam.cli` works as installed."""
    result = subprocess.run(
        [sys.executable, "-m", "raqam.cli", "2000", "-c", "EGP"],
        capture_output=True,
        text=True,
        env={"PYTHONPATH": "src", "PATH": "/usr/bin:/bin"},
    )
    assert result.returncode == 0
    assert result.stdout.strip() == "فقط ألفا جنيه لا غير"

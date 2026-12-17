"""Test config.py."""

from typing import Any

import click
import pytest

from bump_minimum_dependencies.config import (
    ConfigError,
    settable_options,
    settings_from_table,
)
from bump_minimum_dependencies.main import main


def _settings(table: dict[str, Any]) -> dict[str, Any]:
    ctx = click.Context(main)
    return settings_from_table(
        table, command=main, ctx=ctx, pyproject_file="pyproject.toml"
    )


def test_settable_options() -> None:
    """Test that only options passed to main() can be set, except a few."""
    names = set(settable_options(main, click.Context(main)))
    assert {"drop-months", "skip-package", "require-wheels", "verbosity"} <= names
    for name in ("pyproject-file", "dry-run", "today", "no-config", "help", "version"):
        assert name not in names


def test_settings_from_table() -> None:
    """Test that keys become parameter names and values are kept."""
    table = {
        "drop-months": 36,
        "cooldown-months": 30.5,
        "require-wheels": True,
        "skip-package": ["numpy", "scipy"],
        "wheel-platform": ["macos-arm64"],
        "verbosity": "INFO",
    }
    assert _settings(table) == {
        "drop_months": 36,
        "cooldown_months": 30.5,
        "require_wheels": True,
        "skip_package": ["numpy", "scipy"],
        "wheel_platform": ["macos-arm64"],
        "verbosity": "INFO",
    }


def test_empty_table() -> None:  # ruff:ignore[D103]
    assert _settings({}) == {}


@pytest.mark.parametrize(
    ("table", "message"),
    [
        (
            {"drop-mnths": 3},
            "Unknown setting 'drop-mnths'. Did you mean 'drop-months'?",
        ),
        ({"frobnicate": 3}, "Unknown setting 'frobnicate'."),
        ({"dry-run": True}, "'dry-run' can only be given on the command line."),
        ({"pyproject-file": "a.toml"}, "'pyproject-file' can only be given"),
        ({"today": "2026-01-01"}, "Unknown setting 'today'."),
        ({"require-wheels": "true"}, "'require-wheels' must be true or false."),
        ({"skip-package": "numpy"}, "'skip-package' must be an array of strings."),
        ({"skip-package": [1]}, "'skip-package' must be an array of strings."),
        ({"drop-months": True}, "'drop-months' must be a number or a string."),
        ({"drop-months": [1]}, "'drop-months' must be a number or a string."),
        ({"drop-months": -1}, "'drop-months':"),
        ({"wheel-platform": ["amiga"]}, "'wheel-platform':"),
        ({"verbosity": "LOUD"}, "'verbosity':"),
    ],
)
def test_invalid_settings(table: dict[str, Any], message: str) -> None:
    """Test that invalid keys and values are rejected with a clear message."""
    with pytest.raises(ConfigError) as excinfo:
        _settings(table)
    assert str(excinfo.value).startswith(
        "[tool.bump-minimum-dependencies] in pyproject.toml: "
    )
    assert message in str(excinfo.value)

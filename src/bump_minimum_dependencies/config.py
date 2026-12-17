"""Read settings from the ``[tool.bump-minimum-dependencies]`` table."""

__all__ = [
    "NOT_SETTABLE",
    "TOOL_TABLE",
    "ConfigError",
    "settable_options",
    "settings_from_table",
]

import difflib
from collections.abc import Mapping
from pathlib import Path
from typing import Any

import click

TOOL_TABLE = "bump-minimum-dependencies"

NOT_SETTABLE = frozenset({"pyproject-file", "dry-run"})
"""Options that the table cannot set, besides hidden ones and ``--help``."""


class ConfigError(ValueError):
    """An error in the ``[tool.bump-minimum-dependencies]`` table."""

    def __init__(self, pyproject_file: Path | str, message: str) -> None:
        super().__init__(f"[tool.{TOOL_TABLE}] in {pyproject_file}: {message}")


def _key(option: click.Option) -> str:
    """Get the name of an option without its leading dashes, like ``drop-months``."""
    long_names = [opt for opt in option.opts if opt.startswith("--")]
    return (long_names or option.opts)[0].lstrip("-")


def settable_options(
    command: click.Command, ctx: click.Context
) -> dict[str, click.Option]:
    """
    Get the options of a command that the table can set.

    Parameters
    ----------
    command : `click.Command`
        The command whose options are read.

    ctx : `click.Context`
        The context of the command.

    Returns
    -------
    dict of str to `click.Option`
        The options, by their long name without dashes. Hidden options,
        options that don't pass a value to the command (such as
        ``--help``, ``--version`` and ``--no-config``), and those in
        `NOT_SETTABLE` are left out.
    """
    return {
        _key(param): param
        for param in command.get_params(ctx)
        if isinstance(param, click.Option)
        and param.expose_value
        and not param.hidden
        and _key(param) not in NOT_SETTABLE
    }


def _unknown_key_message(key: str, options: Mapping[str, click.Option]) -> str:
    if key in NOT_SETTABLE:
        return f"{key!r} can only be given on the command line."
    message = f"Unknown setting {key!r}."
    if matches := difflib.get_close_matches(key, options, n=1):
        message += f" Did you mean {matches[0]!r}?"
    return message


def _check_type(key: str, value: object, option: click.Option) -> str | None:
    """Return why ``value`` has the wrong TOML type for ``option``, if it does."""
    if option.is_flag:
        if not isinstance(value, bool):
            return f"{key!r} must be true or false."
    elif option.multiple:
        if not isinstance(value, list) or not all(isinstance(v, str) for v in value):
            return f"{key!r} must be an array of strings."
    elif isinstance(value, bool) or not isinstance(value, int | float | str):
        return f"{key!r} must be a number or a string."
    return None


def settings_from_table(
    table: Mapping[str, Any],
    *,
    command: click.Command,
    ctx: click.Context,
    pyproject_file: Path | str,
) -> dict[str, Any]:
    """
    Convert the ``[tool.bump-minimum-dependencies]`` table into defaults
    for the command line options.

    Parameters
    ----------
    table : mapping
        The table, as read from ``pyproject.toml``.

    command : `click.Command`
        The command whose options the table sets.

    ctx : `click.Context`
        The context of the command.

    pyproject_file : path-like
        The file the table was read from, for error messages.

    Returns
    -------
    dict of str to object
        The values, keyed by parameter name, for use as
        `click.Context.default_map`.

    Raises
    ------
    ConfigError
        If a key is not an option that the table can set, or its value
        has the wrong type or is not valid for the option.
    """
    options = settable_options(command, ctx)
    settings: dict[str, Any] = {}
    for key, value in table.items():
        option = options.get(key)
        if option is None or option.name is None:
            raise ConfigError(pyproject_file, _unknown_key_message(key, options))
        if problem := _check_type(key, value, option):
            raise ConfigError(pyproject_file, problem)
        try:
            option.type_cast_value(ctx, value)
        except click.BadParameter as exc:
            raise ConfigError(pyproject_file, f"{key!r}: {exc.message}") from exc
        settings[option.name] = value
    return settings

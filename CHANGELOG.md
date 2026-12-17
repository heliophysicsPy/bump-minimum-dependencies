# Changelog

This file lists the major changes to `bump-minimum-dependencies` in each release, most recent first.

## v0.6.0 (unreleased)

### Breaking changes

- Rename `--skip-core` to `--no-core`.
- Take `--verbosity` levels in lower case only (such as `--verbosity=info`), and remove the `NOTSET` level.
- Exit with status 1 when an update or `uv lock` fails.

### New features

- Add a `[tool.bump-minimum-dependencies]` table in `pyproject.toml` for configuring settings, including separate drop and cooldown periods for dependency groups and extras. Use `--no-config` to ignore it.
- Update `uv.lock` after bumping requirements if it was already up to date. Use `--no-lock` to turn this off.
- Add `--bump-markers` to also update requirements with environment markers.
- Add `--require-wheels` to only choose minimum versions that have wheels for the lowest supported version of Python. Use `--wheel-platform` to choose the platforms to check, and `--free-threaded` to also check for free-threaded wheels.
- Print a summary table of updated and skipped requirements.

### Other changes

- Leave out releases that do not support the lowest version of Python allowed by `project.requires-python`.
- Skip packages that have an entry in `[tool.uv.sources]`.

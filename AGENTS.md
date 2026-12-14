# AGENTS.md

Compact, repo-specific notes for agents working on **textual-system-monitor** (`tsm`), a Textual TUI system monitor.

## Project layout

- `src/` layout, package `src/textual_system_monitor/`. CLI entry point is `textual_system_monitor:main` (`__init__.py`), which runs `Monitor` from `app.py`.
- `app.py` defines `Monitor.SCREENS` (name -> screen class) and app-wide bindings; screens navigate with `app.switch_screen('name')`.
- `screens/` = full-screen views, `panes/` = reusable widgets used by screens/stats, `styles/*.tcss` = CSS (each screen sets its own `CSS_PATH`), `utilities.py` = data collection, formatting, and theme palettes, `gpu_linux.py` = Linux GPU backend.
- Platform code is guarded by `sys.platform`: WMI on Windows, `pynvml`/DRM/lspci on Linux. Windows is the primary target; keep the guards intact.

## Architecture notes

- Panes and screens share one update pattern: a `reactive` data field, a `set_interval(...)` timer that refreshes it, a `@guard_watcher`-decorated `watch_*` method that updates widgets, and `on_unmount` stopping the timer. `guard_watcher` (`utilities.py`) swallows `NoMatches` when a timer fires during teardown - keep watchers wrapped.
- Reuse the interval constants in `utilities.py` instead of hardcoding seconds: `COMMON_INTERVAL = 0.2`, `UNCOMMON_INTERVAL = 3`, `RARE_INTERVAL = 10`, `NET_INTERVAL = 1`.
- Data flow: `utilities.py` collects and formats data, panes/screens own the timers, screens compose panes, and `Monitor.CONTEXT` holds app-wide settings (currently only `kb_size`).

## Tech stack

- Python `>=3.12` (3.14 pinned), `src/` layout, packaged with Hatchling; console script `tsm`.
- Textual `8.2.3` (pinned) for the TUI, styled with Textual CSS (`.tcss`).
- `psutil` for system metrics; `wmi` on Windows; `nvidia-ml-py`/`pynvml` on Linux, with an `lspci`/DRM/xrandr fallback via `subprocess`.
- `uv` for environment, dependency, and lockfile management.
- Pytest + `pytest-asyncio` + `pytest-cov` for tests; Ruff for linting and formatting; `textual-dev` for the dev console.
- Just as the preferred command runner (Makefile as fallback); GitHub Actions CI, publishing to PyPI on `v*` tags.

## Commands (uv-backed; prefer Just over Make)

Just is the preferred command runner; the Makefile has equivalent targets.

- Run: `just run` -> `uv run textual run textual_system_monitor.app:Monitor`. Dev mode: `just run -d` (or `--dev`), with `just console` in another terminal for the Textual console.
- Test everything: `just test` or `uv run pytest --asyncio-mode=auto tests`.
- Test a subset: `just test -o keys` (valid: `clicks`, `keys`, `buttons`, `color`, `bytes`, `misc`, `gpu`; `color` maps to `tests/test_percent_color.py`).
- Single file/test: `uv run pytest --asyncio-mode=auto tests/test_keys.py::test_keys_main`.
- Lint: `just lint` (`uv run ruff check`); autofix `just lint -f`; format `just format` (`uv run ruff format`).
- Coverage: `just cov` (`uv run pytest --asyncio-mode=auto tests --cov=. --cov-branch`).
- List commands: `just` or `just --list`; per-command usage: `just --usage <COMMAND>`.
- No typechecker is configured; verification is Ruff + Pytest only.

Makefile targets that differ from the Just equivalents (use these only if Just is unavailable):

- `make run-dev` = `just run -d`
- `make install-dev` = `just install -d`
- `make lint-fix` = `just lint -f`
- `make show-src` / `make show-tests` = `just show src` / `just show tests`
- `make test-keys` (any `make test-<name>`) = `just test -o keys`
- `make help` = `just --list`

## Testing notes

- `--asyncio-mode=auto` is required: tests are plain `async def` without markers and `pytest.ini` does not set the mode.
- UI tests use `app.run_test()` with Textual's `Pilot`. `tests/conftest.py::wait_for_screen` polls until the target screen is both active and composed (tracked via a unique widget id per screen) - use it instead of bare `pilot.pause()` when navigating.
- Known flakiness: `NoMatches: No nodes match...` failures are a rendering race condition; rerun before treating them as regressions.
- GPU tests mock `get_gpu_data` / `sys.platform`, so they need no real GPU or display.
- Tests are intentionally `async def` even when they contain no `await` (e.g. `tests/test_percent_color.py`); this is why asyncio auto mode matters.

## Conventions and gotchas

- CI (`.github/workflows/system-monitor.yml`) runs `uv run ruff check`, then `uv run pytest --asyncio-mode=auto tests`, on the `.python-version` interpreter.
- `pyproject.toml` holds the version; bump with `just bump major|minor|patch`, tag with `just tag vX.Y.Z` (tag push triggers PyPI publish). Make equivalents: `make bump level=...`, `make tag git_tag=...`.
- `Monitor.CONTEXT["kb_size"]` is the app-wide 1000/1024 byte base, toggled at runtime with `/`.
- Functions use Sphinx-style docstrings (`:param:` / `:return:`), even though Ruff's docstring rules are not enabled.
- There is no `__main__.py`; run via `tsm`, `just run`, or `textual run ...` - `python -m textual_system_monitor` does not work.
- `CONTRIBUTING.md` covers the dev/PR workflow; `EXAMPLES.md` walks through each screen.

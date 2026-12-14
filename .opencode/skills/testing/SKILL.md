---
name: testing
description: Run, write, and debug tests for textual-system-monitor. Use when running pytest, adding tests, fixing flaky UI tests, answering any question about tests, or checking coverage.
---

# Testing textual-system-monitor

## Commands

- Whole suite: `just test` (or `uv run pytest --asyncio-mode=auto tests`)
- One area: `just test -o keys` -> `tests/test_keys.py`; `just test -o color` ->
  `tests/test_percent_color.py`. Valid areas: clicks, keys, buttons, color, bytes, misc, gpu.
- One test: `uv run pytest --asyncio-mode=auto tests/test_keys.py::test_keys_main`
- Coverage: `just cov` (slow; branch coverage)

Always keep `--asyncio-mode=auto`. `pytest.ini` does not set it, and most tests
are `async def` without markers.

## House style

- UI tests instantiate `Monitor()` and drive it:
  `async with app.run_test() as pilot: ...`.
- Navigate with `await pilot.press(key)` or `await pilot.click(selector)`, then
  always `await wait_for_screen(app, ScreenType, pilot)` from `tests/conftest.py`.
  It polls until the screen is active *and* composed; a bare `pilot.pause()` is not enough.
- `wait_for_screen` keys off `SCREEN_WIDGET_IDS` in `conftest.py`. A new screen needs
  an entry there or navigation waits will time out.
- After a click that changes state (buttons, toggles), `await pilot.pause(0.2)` before asserting.
- Prefer `query_one(..., expect_type=Widget)` over untyped lookups.
- Pure unit tests may be synchronous (see the GPU helper tests in `tests/test_gpu.py`);
  UI and app-level tests are async.

## Mocking

Patch at the use site, not the definition:
- `patch("textual_system_monitor.panes.gpu.get_gpu_data", return_value=[...])`
- `patch("textual_system_monitor.screens.gpu_screen.get_gpu_data", ...)`
- `patch("sys.platform", "win32")` to exercise Windows branches

No real GPU, display, or network is needed.

## When a test fails

1. Rerun the single test first.
2. `NoMatches: No nodes match...` is a known rendering race in this app -- rerun
   before treating it as a regression.
3. If a screen test hangs, check that the widget's timer is stopped in `on_unmount`.
4. Run the full suite before declaring the change done.

## Adding a test

- Start from `references/ui-test-template.md` for navigation, widget-state, and mocked-data test skeletons.
- Put it in the matching `tests/test_<area>.py`; mirror the existing async style
  and Sphinx-style docstrings.
- If you want a `just test -o <area>` shortcut, the file must be `tests/test_<area>.py`
  (the Makefile shortcut additionally requires the area in its hardcoded list).

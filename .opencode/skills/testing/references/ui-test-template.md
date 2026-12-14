# UI test template

Copy a section into `tests/test_<area>.py`. Keep tests `async def`, give each one a
docstring, and import `wait_for_screen` from `tests/conftest.py`.

## Navigation test (key or click)

```python
from typing import Any

from textual.pilot import Pilot
from textual.screen import Screen

from textual_system_monitor.app import Monitor
from textual_system_monitor.screens.cpu_screen import CPU_Screen
from textual_system_monitor.screens.main_screen import MainScreen

from .conftest import wait_for_screen


async def _press_to_screen(
    pilot: Pilot[Any],
    app: Monitor,
    screen_type: type[Screen[None]],
    key: str,
) -> None:
    """Press a key to navigate to a screen and wait for it to fully compose."""
    await pilot.press(key)
    await wait_for_screen(app, screen_type, pilot)


async def test_cpu_screen_via_key() -> None:
    """Pressing 'c' opens the CPU Screen, and pressing it again returns to Main."""
    app = Monitor()

    async with app.run_test() as pilot:
        await wait_for_screen(app, MainScreen, pilot)

        await _press_to_screen(pilot, app, CPU_Screen, "c")
        assert type(app.screen) is CPU_Screen

        await _press_to_screen(pilot, app, MainScreen, "c")
        assert type(app.screen) is MainScreen
```

For a click-driven variant, swap the helper for:

```python
async def _click_to_screen(pilot, app, screen_type, selector: str) -> None:
    await pilot.click(selector)
    await wait_for_screen(app, screen_type, pilot)
```

## Widget state test (buttons, toggles)

```python
from textual.widgets import Button

from textual_system_monitor.app import Monitor
from textual_system_monitor.screens.processes_screen import ProcessesScreen

PAUSE_DELAY = 0.2


async def test_pause_button_toggles() -> None:
    """Pause button flips screen state and its own label/variant."""
    app = Monitor()

    async with app.run_test() as pilot:
        await pilot.press("p")
        screen = app.screen
        assert type(screen) is ProcessesScreen

        button = screen.query_one("#process-pause-button", expect_type=Button)

        await pilot.click(button)
        await pilot.pause(PAUSE_DELAY)

        assert screen.paused
        assert button.label == "Resume"
        assert button.variant == "error"
```

## Data test with external/platform data mocked

```python
from unittest.mock import patch

from textual_system_monitor.app import Monitor
from textual_system_monitor.panes.gpu import GPU_Usage


async def test_gpu_pane_with_mocked_data() -> None:
    """GPU pane renders the data returned by get_gpu_data."""
    with patch(
        "textual_system_monitor.panes.gpu.get_gpu_data",
        return_value=[
            {
                "gpu": "MY GPU",
                "driver_version": "1",
                "resolution": "1920 x 1080",
                "adapter_ram": "1.0 GB",
                "availability": "Available",
                "refresh": "60",
                "status": "OK",
            },
        ],
    ):
        app = Monitor()
        app.CONTEXT["kb_size"] = 1000

        async with app.run_test():
            pane = app.screen.query_one(GPU_Usage)
            pane.update_gpu_data()
            assert pane.gpu_data[0]["gpu"] == "MY GPU"
```

Patch `sys.platform` the same way (`patch("sys.platform", "win32")`) to exercise
Windows-only branches.

## Checklist

- [ ] `async def test_...` with a docstring
- [ ] `Monitor()` + `async with app.run_test() as pilot:`
- [ ] `wait_for_screen(...)` after every navigation, not bare `pilot.pause()`
- [ ] `pilot.pause(0.2)` after clicks that mutate state
- [ ] `query_one(..., expect_type=...)` instead of untyped lookups
- [ ] patch at the use site (`...panes.gpu.get_gpu_data`, `sys.platform`)
- [ ] new screen added to `SCREEN_WIDGET_IDS` in `conftest.py`
- [ ] run `uv run pytest --asyncio-mode=auto tests/test_<area>.py`, then the full suite

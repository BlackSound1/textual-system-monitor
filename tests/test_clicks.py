from typing import Any

from textual.pilot import Pilot
from textual.screen import Screen

from textual_system_monitor.app import Monitor
from textual_system_monitor.screens.cpu_screen import CPU_Screen
from textual_system_monitor.screens.drive_screen import DriveScreen
from textual_system_monitor.screens.gpu_screen import GPU_Screen
from textual_system_monitor.screens.main_screen import MainScreen
from textual_system_monitor.screens.mem_screen import MemoryScreen
from textual_system_monitor.screens.network_screen import NetworkScreen
from textual_system_monitor.screens.processes_screen import ProcessesScreen

from .conftest import wait_for_screen


async def _click_to_screen(
    pilot: Pilot[Any],
    app: Monitor,
    screen_type: type[Screen[None]],
    screen_selector: str,
) -> None:
    """Click a pane to navigate to a screen and wait for it to fully compose."""
    await pilot.click(screen_selector)
    await wait_for_screen(app, screen_type, pilot)


async def _press_to_screen(
    pilot: Pilot[Any],
    app: Monitor,
    screen_type: type[Screen[None]],
    screen_key: str,
) -> None:
    """Press a key to navigate to a screen and wait for it to fully compose."""
    await pilot.press(screen_key)
    await wait_for_screen(app, screen_type, pilot)


async def test_clicks() -> None:
    """
    From the Main Screen, click on each pane to go to its Screen. Then,
    hit the corresponding key to go back to the Main Screen
    """

    SCREENS: list[tuple[str, type[Screen[None]], str]] = [
        ("#processes", ProcessesScreen, "p"),
        ("#drives", DriveScreen, "d"),
        ("#mem", MemoryScreen, "m"),
        ("#cpu", CPU_Screen, "c"),
        ("#network", NetworkScreen, "n"),
        ("#gpu", GPU_Screen, "v"),
    ]

    app = Monitor()

    async with app.run_test() as pilot:
        # Make sure we are on the main screen to begin
        await wait_for_screen(app, MainScreen, pilot)

        # Iterate over each screen
        for screen_selector, screen_type, screen_key in SCREENS:
            # Click on the screen and assert that we are on the correct screen
            await _click_to_screen(pilot, app, screen_type, screen_selector)
            assert type(app.screen) is screen_type

            # Press the key to go back to the main screen and assert that we are on the main screen
            await _press_to_screen(pilot, app, MainScreen, screen_key)
            assert type(app.screen) is MainScreen

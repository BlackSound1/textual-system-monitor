from typing import Any

from textual.pilot import Pilot
from textual.screen import Screen

from textual_system_monitor.app import Monitor
from textual_system_monitor.screens.cpu_screen import CPU_Screen
from textual_system_monitor.screens.drive_screen import DriveScreen
from textual_system_monitor.screens.gpu_screen import GPU_Screen
from textual_system_monitor.screens.guide_screen import GuideScreen
from textual_system_monitor.screens.main_screen import MainScreen
from textual_system_monitor.screens.mem_screen import MemoryScreen
from textual_system_monitor.screens.network_screen import NetworkScreen
from textual_system_monitor.screens.processes_screen import ProcessesScreen

from .conftest import wait_for_screen

type ScreenListType = list[tuple[type[Screen[None]], str]]


async def _transition_to_screen(pilot: Pilot[Any], app: Monitor, screen_class: type[Screen[None]], key: str) -> None:
    """Press a key to navigate to a screen and wait for it to fully compose."""
    await pilot.press(key)
    await wait_for_screen(app, screen_class, pilot)


async def test_keys_main() -> None:
    """
    Starting from the Main Screen, go to each Screen in turn and try to
    return to the Main Screen from the other Screen
    """

    SCREENS: ScreenListType = [
        (ProcessesScreen, "p"),
        (DriveScreen, "d"),
        (MemoryScreen, "m"),
        (CPU_Screen, "c"),
        (NetworkScreen, "n"),
        (GPU_Screen, "v"),
        (GuideScreen, "g"),
    ]

    app = Monitor()

    async with app.run_test() as pilot:
        # Make sure we are on the main screen to begin
        await wait_for_screen(app, MainScreen, pilot)

        # Go through each screen in the SCREENS list
        for screen_class, key in SCREENS:
            # Make sure we start each iteration from the main screen
            await wait_for_screen(app, MainScreen, pilot)

            # Press the key and assert that we are on the correct screen
            await _transition_to_screen(pilot, app, screen_class, key)
            assert type(app.screen) is screen_class

            # Go back to the main screen and assert that we are back there
            await _transition_to_screen(pilot, app, MainScreen, key)
            assert type(app.screen) is MainScreen


async def test_keys_relative() -> None:
    """
    Starting from the Main Screen, test that we can go to each Screen in order
    """

    # Define the screens and their corresponding keys and titles
    SCREENS: ScreenListType = [
        (ProcessesScreen, "p"),
        (DriveScreen, "d"),
        (MemoryScreen, "m"),
        (CPU_Screen, "c"),
        (NetworkScreen, "n"),
        (GPU_Screen, "v"),
        (MainScreen, "v"),
    ]

    app = Monitor()

    async with app.run_test() as pilot:
        # Make sure we are on the main screen to begin
        await wait_for_screen(app, MainScreen, pilot)

        # Go through each screen in the SCREENS list
        for screen_class, key in SCREENS:
            await _transition_to_screen(pilot, app, screen_class, key)
            assert type(app.screen) is screen_class


async def test_keys_relative_reverse() -> None:
    """
    Starting from the Main Screen, test that we can go to each Screen in order but in reverse
    """

    # Define the screens and their corresponding keys
    SCREENS: ScreenListType = [
        (GPU_Screen, "v"),
        (NetworkScreen, "n"),
        (CPU_Screen, "c"),
        (MemoryScreen, "m"),
        (DriveScreen, "d"),
        (ProcessesScreen, "p"),
        (MainScreen, "p"),
    ]

    app = Monitor()

    async with app.run_test() as pilot:
        # Make sure we are on the main screen to begin
        await wait_for_screen(app, MainScreen, pilot)

        # Iterate through the screens and their corresponding keys
        for screen_class, key in SCREENS:
            await _transition_to_screen(pilot, app, screen_class, key)
            assert type(app.screen) is screen_class

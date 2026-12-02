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
        # Iterate over each screen
        for screen_class, screen_type, screen_key in SCREENS:
            # Click on the screen and assert that we are on the correct screen
            await pilot.click(screen_class)
            await wait_for_screen(app, screen_type, pilot)

            # Press the key to go back to the main screen and assert that we are on the main screen
            await pilot.press(screen_key)
            await wait_for_screen(app, MainScreen, pilot)

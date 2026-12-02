from typing import Any

from textual.css.query import NoMatches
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

# Unique widget id on each screen, used to confirm the screen is fully composed
SCREEN_WIDGET_IDS: dict[type[Screen[None]], str] = {
    ProcessesScreen: "process-pause-button",
    DriveScreen: "drive-screen-table",
    MemoryScreen: "total-static-label",
    CPU_Screen: "cpu-screen-static",
    NetworkScreen: "network-screen-table",
    GPU_Screen: "gpu-screen-table",
    GuideScreen: "description",
    MainScreen: "processes",
}


async def wait_for_screen(app: Monitor, expected: type[Screen[None]], pilot: Pilot[Any], max_pauses: int = 50) -> None:
    """Poll until app.screen is of the expected type AND fully composed.

    Always performs at least one pilot.pause() so that any pending key or click
    event is processed before checking the screen type. After the expected
    screen type is detected, waits for a known widget on that screen to become
    queryable, which guarantees composition is complete.
    """
    await pilot.pause()
    widget_id = SCREEN_WIDGET_IDS.get(expected)
    for _ in range(max_pauses):
        if type(app.screen) is expected:
            if widget_id is not None:
                try:
                    app.screen.query_one(f"#{widget_id}")
                    # Widget found: screen is composed. Settle for several pauses
                    # to let any pending async work (timers, watchers) complete.
                    for _ in range(20):
                        await pilot.pause()
                    return
                except NoMatches:
                    pass
            else:
                for _ in range(20):
                    await pilot.pause()
                return
        await pilot.pause()
    raise AssertionError(f"Expected screen {expected.__name__}, got {type(app.screen).__name__}")

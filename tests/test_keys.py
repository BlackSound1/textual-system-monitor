from textual.css.query import NoMatches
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

type ScreenListType = list[tuple[type[Screen[None]], str]]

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


async def wait_for_screen(
    app: Monitor, expected: type[Screen[None]], pilot, max_pauses: int = 50
) -> None:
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
    raise AssertionError(
        f"Expected screen {expected.__name__}, got {type(app.screen).__name__}"
    )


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
            await pilot.press(key)
            await wait_for_screen(app, screen_class, pilot)

            # Go back to the main screen and assert that we are back there
            await pilot.press(key)
            await wait_for_screen(app, MainScreen, pilot)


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
            # Press the key and assert that we are on the correct screen
            await pilot.press(key)
            await wait_for_screen(app, screen_class, pilot)
            # Brief pause to let any pending async work settle before the next key press
            await pilot.pause()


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
            # Press the key and assert that we are on the correct screen
            await pilot.press(key)
            await wait_for_screen(app, screen_class, pilot)
            # Brief pause to let any pending async work settle before the next key press
            await pilot.pause()

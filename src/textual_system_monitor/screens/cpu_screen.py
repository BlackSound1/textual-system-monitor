from typing import ClassVar, cast

from textual import getters
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container, VerticalScroll
from textual.reactive import reactive
from textual.screen import Screen
from textual.timer import Timer
from textual.widgets import DataTable, Footer, Header, Static

from textual_system_monitor.utilities import (
    COMMON_INTERVAL,
    get_color_formatted_string,
    get_cpu_data,
    get_palette,
    guard_watcher,
)


class CPU_Screen(Screen[None]):
    BORDER_TITLE = f"CPU Usage - Updated every {COMMON_INTERVAL}s"
    CSS_PATH = "../styles/cpu_css.tcss"
    BINDINGS: ClassVar = [
        Binding(key="q", action="app.quit", description="Quit"),
        Binding(key="p", action='app.switch_screen("processes")', description="Processes"),
        Binding(key="c", action='app.switch_screen("main")', description="Main Screen"),
        Binding(key="n", action='app.switch_screen("network")', description="Network"),
        Binding(key="d", action='app.switch_screen("drive")', description="Drives"),
        Binding(key="m", action='app.switch_screen("mem")', description="Memory"),
        Binding(key="v", action='app.switch_screen("gpu")', description="GPU"),
        Binding(key="/", action="", description=""),
    ]

    update_timer: Timer

    cpu_data = reactive(get_cpu_data())

    static = getters.query_one("#cpu-screen-static", expect_type=Static)
    table = getters.query_one("#cpu-screen-table", expect_type=DataTable)
    container = getters.query_one("#cpu-screen-container", expect_type=Container)

    def update_cpu_data(self) -> None:
        """
        Update CPU data
        """
        self.cpu_data = get_cpu_data()

    @guard_watcher
    def watch_cpu_data(self, cpu_data: dict[str, int | float | list[float] | None]) -> None:
        """
        Watch CPU data and update the CPU Screen with the new information

        :param cpu_data: A dictionary containing updated CPU data with keys 'cores', 'overall', and 'individual'.
        """
        palette = get_palette(self.app.theme)

        # Get the updated overall data
        cores = cpu_data["cores"]
        overall = cpu_data["overall"]
        indiv_list = cast(list[float], cpu_data["individual"])  # To please static analyzer
        individual = [get_color_formatted_string(palette, core) for core in indiv_list]

        # Update the Static Widget
        static_content = f"Cores: {cores}\n\nOverall: {get_color_formatted_string(palette, cast(float, overall))} %\n\n"
        self.static.update(static_content)

        # Clear the table and add the columns
        self.table.clear(columns=True)
        self.table.add_columns("Core", "Percentage (%)")

        # Update the table
        self.table.add_rows([(core_num + 1, core_pct) for core_num, core_pct in enumerate(individual)])

    def compose(self) -> ComposeResult:
        """
        Create the structure of the CPU Screen

        :return: The ComposeResult featuring the CPU Screen structure
        """
        yield Header(show_clock=True)
        with Container(id="cpu-screen-container"):
            with VerticalScroll():
                yield Static(id="cpu-screen-static")
            with VerticalScroll():
                yield DataTable(id="cpu-screen-table", show_cursor=False, zebra_stripes=True)
        yield Footer()

    def on_mount(self) -> None:
        """
        Perform initial setup for the CPU Screen
        """
        self.update_timer = self.set_interval(COMMON_INTERVAL, self.update_cpu_data)
        self.container.border_title = self.BORDER_TITLE
        self.container.styles.border = ("round", get_palette(self.app.theme)["blue"])

        def _on_theme_change() -> None:
            """
            Update the border color based on the theme
            """
            self.container.styles.border = ("round", get_palette(self.app.theme)["blue"])

        self.watch(self.app, "theme", _on_theme_change, init=False)

    def on_unmount(self) -> None:
        """
        Kill the timer on unmount to avoid timer-related threading issues
        """
        if self.update_timer:
            self.update_timer.stop()

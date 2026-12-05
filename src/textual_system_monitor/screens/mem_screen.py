from typing import ClassVar, cast

from textual import getters
from textual.app import ComposeResult
from textual.binding import Binding
from textual.containers import Container
from textual.reactive import reactive
from textual.screen import Screen
from textual.timer import Timer
from textual.widgets import Digits, Footer, Header, Label

from textual_system_monitor.utilities import (
    COMMON_INTERVAL,
    bytes_to_human,
    compute_percentage_color,
    get_mem_data,
    get_palette,
    guard_watcher,
)


class MemoryScreen(Screen[None]):
    BORDER_TITLE = f"Memory - Updated every {COMMON_INTERVAL}s"
    CSS_PATH = "../styles/mem_css.tcss"
    BINDINGS: ClassVar = [
        Binding(key="q", action="app.quit", description="Quit"),
        Binding(key="p", action="app.switch_screen('processes')", description="Processes"),
        Binding(key="c", action="app.switch_screen('cpu')", description="CPU"),
        Binding(key="n", action="app.switch_screen('network')", description="Network"),
        Binding(key="d", action="app.switch_screen('drive')", description="Drives"),
        Binding(key="m", action="app.switch_screen('main')", description="Main Screen"),
        Binding(key="v", action="app.switch_screen('gpu')", description="GPU"),
    ]

    update_timer: Timer

    mem_data = reactive(get_mem_data())

    container = getters.query_one("#mem-container", expect_type=Container)
    total_digits = getters.query_one("#total-digits", Digits)
    total_label = getters.query_one("#total-static-label", Label)
    avail_digits = getters.query_one("#avail-digits", Digits)
    avail_label = getters.query_one("#avail-static-label", Label)
    used_digits = getters.query_one("#used-digits", Digits)
    used_label = getters.query_one("#used-static-label", Label)
    perc_digits = getters.query_one("#perc-digits", Digits)

    def update_mem_data(self) -> None:
        """
        Update the memory information by calling `_get_mem_data`
        """
        self.mem_data = get_mem_data()

    @guard_watcher
    def watch_mem_data(self, data: dict[str, int | float]) -> None:
        """
        Watch for changes in the memory data and update the Widgets accordingly

        :param data: The new memory data
        """

        from textual_system_monitor.app import Monitor

        # Get KB size
        kb_size = cast(Monitor, self.app).CONTEXT["kb_size"]

        # Update total information
        value, denom = bytes_to_human(data["total"], kb_size).split(" ")
        self.total_label.update(f"Total Memory ({denom}):  ")
        self.total_digits.update(f"{value}")

        # Update available information
        value, denom = bytes_to_human(data["available"], kb_size).split(" ")
        self.avail_label.update(f"Available Memory ({denom}):  ")
        self.avail_digits.update(f"{value}")

        # Update used information
        value, denom = bytes_to_human(data["used"], kb_size).split(" ")
        self.used_label.update(f"Used Memory ({denom}):  ")
        self.used_digits.update(f"{value}")

        # Update percentage information
        palette = get_palette(self.app.theme)
        pct, color = compute_percentage_color(data["percent"])
        self.perc_digits.update(f"{pct}")
        self.perc_digits.styles.color = palette[color]

    def compose(self) -> ComposeResult:
        """
        Display the structure of the Memory Screen

        :return: The ComposeResult
        """
        yield Header(show_clock=True)
        with Container(id="mem-container"):
            with Container(classes="mem-static"):
                yield Label("", id="total-static-label", classes="label")
                yield Digits(id="total-digits", classes="digits")
            with Container(classes="mem-static"):
                yield Label("", id="avail-static-label", classes="label")
                yield Digits(id="avail-digits", classes="digits")
            with Container(classes="mem-static"):
                yield Label("", id="used-static-label", classes="label")
                yield Digits(id="used-digits", classes="digits")
            with Container(classes="mem-static"):
                yield Label("Percentage Used (%):  ", classes="label")
                yield Digits(id="perc-digits", classes="digits")
        yield Footer()

    def on_mount(self) -> None:
        """
        Perform initial setup for the Memory Screen
        """
        self.update_timer = self.set_interval(COMMON_INTERVAL, self.update_mem_data)
        self.container.border_title = self.BORDER_TITLE
        self.container.styles.border = ("round", get_palette(self.app.theme)["yellow"])

        def _on_theme_change() -> None:
            """
            Update the border color based on the theme
            """
            self.container.styles.border = ("round", get_palette(self.app.theme)["yellow"])

        self.watch(self.app, "theme", _on_theme_change, init=False)

    def on_unmount(self) -> None:
        """
        Kill the timer on unmount to avoid timer-related threading issues
        """
        if self.update_timer:
            self.update_timer.stop()

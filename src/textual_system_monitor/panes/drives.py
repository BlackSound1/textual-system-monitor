from typing import cast

from psutil import disk_partitions, disk_usage
from textual import getters
from textual.app import ComposeResult
from textual.containers import VerticalScroll
from textual.reactive import reactive
from textual.timer import Timer
from textual.widgets import Static

from ..utilities import RARE_INTERVAL, bytes_to_human, get_color_formatted_string, get_palette, guard_watcher


class DriveUsage(Static):
    BORDER_TITLE = f"Drive Usage - Updated every {RARE_INTERVAL}s"

    update_timer: Timer

    # Set the default disks value to an initial call to the function
    disks = reactive(
        {
            "device": item.device,
            "mountpoint": item.mountpoint,
            "fstype": item.fstype,
            "opts": item.opts,
        }
        for item in disk_partitions()
    )

    static = getters.query_one("#drives_pane_static", expect_type=Static)

    def update_disks(self) -> None:
        """
        Define how to update `self.disks`
        """
        self.disks = (
            {
                "device": item.device,
                "mountpoint": item.mountpoint,
                "fstype": item.fstype,
                "opts": item.opts,
            }
            for item in disk_partitions()
        )

    @guard_watcher
    def watch_disks(self, disks: list[dict[str, str]]) -> None:
        """
        Define what happens when `self.disks` changes.

        Update the Drive Usage pane with Statics for each disk

        :param disks: The list of new disks to render
        """

        from textual_system_monitor.app import Monitor  # Need to import here to avoid circular import

        kb_size = cast(Monitor, self.app).CONTEXT["kb_size"]

        palette = get_palette(self.app.theme)

        static_content = ""

        # Next, go through each updated disk, get its info, and update the content of the Static with
        # the updated info for each drive
        for disk in disks:
            options = disk["opts"]
            device = str(disk["device"]).replace(":\\", "")
            fs = disk["fstype"] or "N/A"

            # If the drive is a CD drive, treat it differently
            if options == "cdrom":
                static_content += f"Disk: {device} | Options: {options}\n\n"
            else:
                usage = disk_usage(disk["mountpoint"])
                used = bytes_to_human(usage.used, kb_size)
                free = bytes_to_human(usage.free, kb_size)
                total = bytes_to_human(usage.total, kb_size)

                # Add the new info for this drive to the content of the Static widget
                static_content += (
                    f"Disk: {device} | Options: {options} | Filesystem: {fs} | "
                    f"Usage: {get_color_formatted_string(palette, usage.percent)} % | "
                    f"Total: {total} | Used: {used} | Free: {free}\n\n"
                )

        # Update the content of the Static widget with the new info for all drives
        self.static.update(static_content)

    def on_mount(self) -> None:
        """
        Hook up the `update_disks` function, set to a long interval
        """
        self.update_timer = self.set_interval(RARE_INTERVAL, self.update_disks)

    def on_unmount(self) -> None:
        """
        Kill the timer on unmount to avoid timer-related threading issues
        """
        if self.update_timer:
            self.update_timer.stop()

    def on_click(self) -> None:
        """
        When this pane is clicked, switch to the Network screen
        """
        self.app.switch_screen("drive")

    def compose(self) -> ComposeResult:
        """
        Start off with a VerticalScroll Widget with a blank Static inside

        :return: The ComposeResult featuring the VerticalScroll and Static
        """
        with VerticalScroll():
            yield Static(id="drives_pane_static")

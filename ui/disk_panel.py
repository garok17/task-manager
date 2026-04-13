# ─────────────────────────────────────────
#  ui/disk_panel.py — Disk / Storage Panel
# ─────────────────────────────────────────

from rich.panel import Panel
from rich.table import Table
from rich.text  import Text
from rich       import box

from utils.colors     import disk_bar, colored_bar, PANEL_TITLE_COLOR, LABEL_COLOR, VALUE_COLOR, MUTED_COLOR
from utils.formatters import format_number
from ui.widgets       import make_header, make_sparkline, make_info_table
from core.history     import history


def render_disk_panel(disk_data):
    """
    Renders the full Disk panel as a Rich Panel.
    disk_data = output of monitors/disk.get_all_disk_data()
    """
    partitions   = disk_data.get("partitions", [])
    io           = disk_data.get("io") or {}
    io_per_drive = disk_data.get("io_per_drive", {})

    content = Table.grid(padding=(0, 1))
    content.add_column()

    # ── Per-partition usage bars ──────────
    content.add_row(make_header("Storage Usage"))

    if partitions:
        for part in partitions:
            mount   = part.get("mountpoint", "?")
            pct     = part.get("percent", 0)
            used    = part.get("used", 0)
            total   = part.get("total", 0)
            fstype  = part.get("fstype", "")

            label = f"  {mount:<12}"
            bar   = disk_bar(pct, width=28)
            info  = f"  {used} / {total} GB  [{fstype}]"

            content.add_row(Text.from_markup(f"{label} {bar}"))
            content.add_row(Text(info, style=MUTED_COLOR))
            content.add_row(Text(""))
    else:
        content.add_row(Text("  No partitions found.", style=MUTED_COLOR))
        content.add_row(Text(""))

    # ── Disk I/O history sparklines ───────
    read_hist  = history.get_disk_read_history()
    write_hist = history.get_disk_write_history()

    if read_hist or write_hist:
        content.add_row(make_header("Disk I/O History"))
        content.add_row(make_sparkline("  Read  (60s)", read_hist,  color="cyan",   width=50))
        content.add_row(make_sparkline("  Write (60s)", write_hist, color="yellow", width=50))
        content.add_row(Text(""))

    # ── Total I/O stats ───────────────────
    if io:
        content.add_row(make_header("Total I/O Since Boot"))
        io_rows = [
            ("  Total Read",    f"{io.get('read_mb', 0)} MB"),
            ("  Total Written", f"{io.get('write_mb', 0)} MB"),
            ("  Read Count",    format_number(io.get("read_count", 0))),
            ("  Write Count",   format_number(io.get("write_count", 0))),
            ("  Read Time",     f"{io.get('read_time_ms', 0)} ms"),
            ("  Write Time",    f"{io.get('write_time_ms', 0)} ms"),
        ]
        content.add_row(make_info_table(io_rows))
        content.add_row(Text(""))

    # ── Per-drive I/O ─────────────────────
    if io_per_drive:
        content.add_row(make_header("Per-Drive I/O"))
        drive_table = Table(
            box=box.SIMPLE_HEAD,
            show_header=True,
            header_style="bold cyan",
            padding=(0, 2),
            expand=True,
        )
        drive_table.add_column("Drive",     style=VALUE_COLOR)
        drive_table.add_column("Read MB",   justify="right", style="cyan")
        drive_table.add_column("Write MB",  justify="right", style="yellow")

        for drive, stats in io_per_drive.items():
            drive_table.add_row(
                drive,
                str(stats.get("read_mb", 0)),
                str(stats.get("write_mb", 0)),
            )
        content.add_row(drive_table)

    return Panel(
        content,
        title=f"[{PANEL_TITLE_COLOR}] Disk & Storage Monitor [/]",
        border_style="yellow",
        padding=(0, 1),
    )


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    from rich.console  import Console
    from monitors.disk import get_all_disk_data

    console = Console()
    data    = get_all_disk_data()
    console.print(render_disk_panel(data))
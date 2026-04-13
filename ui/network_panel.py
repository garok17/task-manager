# ─────────────────────────────────────────
#  ui/network_panel.py — Network Panel
# ─────────────────────────────────────────

from rich.panel import Panel
from rich.table import Table
from rich.text  import Text
from rich       import box

from utils.colors     import colorize_speed, PANEL_TITLE_COLOR, LABEL_COLOR, VALUE_COLOR, MUTED_COLOR
from utils.formatters import format_number
from ui.widgets       import make_header, make_sparkline, make_info_table
from core.history     import history


def render_network_panel(network_data):
    """
    Renders the full Network panel as a Rich Panel.
    network_data = output of monitors/network.get_all_network_data()
    """
    speed      = network_data.get("speed", {})
    interfaces = network_data.get("interfaces", [])

    upload_spd   = speed.get("upload_speed", 0)
    download_spd = speed.get("download_speed", 0)
    upload_lbl   = speed.get("upload_label", "0 B/s")
    download_lbl = speed.get("download_label", "0 B/s")

    content = Table.grid(padding=(0, 1))
    content.add_column()

    # ── Live speed display ────────────────
    content.add_row(make_header("Live Network Speed"))

    speed_table = Table.grid(padding=(0, 4))
    speed_table.add_column()
    speed_table.add_column()

    upload_text = Text()
    upload_text.append("  ▲ Upload    ", style=LABEL_COLOR)
    upload_text.append_text(Text.from_markup(colorize_speed(upload_spd)))

    download_text = Text()
    download_text.append("  ▼ Download  ", style=LABEL_COLOR)
    download_text.append_text(Text.from_markup(colorize_speed(download_spd)))

    speed_table.add_row(upload_text, download_text)
    content.add_row(speed_table)
    content.add_row(Text(""))

    # ── Sparkline history ─────────────────
    up_hist   = history.get_upload_history()
    down_hist = history.get_download_history()

    if up_hist or down_hist:
        content.add_row(make_header("Speed History"))
        content.add_row(make_sparkline("  Upload  (60s)", up_hist,   color="green", width=50))
        content.add_row(make_sparkline("  Download(60s)", down_hist, color="cyan",  width=50))
        content.add_row(Text(""))

    # ── Total data transferred ────────────
    content.add_row(make_header("Data Transferred Since Boot"))
    transfer_rows = [
        ("  Total Sent",     f"{speed.get('total_sent_mb', 0)} MB"),
        ("  Total Received", f"{speed.get('total_recv_mb', 0)} MB"),
        ("  Packets Sent",   format_number(speed.get("packets_sent", 0))),
        ("  Packets Recv",   format_number(speed.get("packets_recv", 0))),
        ("  Errors In",      str(speed.get("errors_in", 0))),
        ("  Errors Out",     str(speed.get("errors_out", 0))),
        ("  Dropped In",     str(speed.get("drop_in", 0))),
        ("  Dropped Out",    str(speed.get("drop_out", 0))),
    ]
    content.add_row(make_info_table(transfer_rows))
    content.add_row(Text(""))

    # ── Network interfaces table ──────────
    if interfaces:
        content.add_row(make_header("Network Interfaces"))
        iface_table = Table(
            box=box.SIMPLE_HEAD,
            show_header=True,
            header_style="bold cyan",
            padding=(0, 2),
            expand=True,
        )
        iface_table.add_column("Interface", style=VALUE_COLOR,  width=18)
        iface_table.add_column("IPv4",      style="cyan",       width=18)
        iface_table.add_column("Status",    justify="center",   width=10)

        for iface in interfaces:
            status_text = Text("● UP",   style="green") if iface.get("is_up") \
                     else Text("● DOWN", style="red")
            iface_table.add_row(
                iface.get("name", "—"),
                iface.get("ipv4", "—"),
                status_text,
            )
        content.add_row(iface_table)

    return Panel(
        content,
        title=f"[{PANEL_TITLE_COLOR}] Network Monitor [/]",
        border_style="green",
        padding=(0, 1),
    )


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    from rich.console     import Console
    from monitors.network import get_all_network_data
    import time

    console = Console()
    get_all_network_data()   # warm up
    time.sleep(1)
    data = get_all_network_data()
    console.print(render_network_panel(data))
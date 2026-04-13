# ─────────────────────────────────────────
#  ui/cpu_panel.py — CPU Panel
# ─────────────────────────────────────────

from rich.panel   import Panel
from rich.table   import Table
from rich.text    import Text
from rich.columns import Columns
from rich         import box

from utils.formatters import format_freq, format_temperature, format_number
from utils.colors     import (
    cpu_bar, colorize_cpu,
    PANEL_TITLE_COLOR, LABEL_COLOR,
    VALUE_COLOR, MUTED_COLOR,
)
from ui.widgets import (
    make_header, make_kv_row,
    make_sparkline, make_info_table,
)
from core.history import history


def render_cpu_panel(cpu_data):
    """
    Renders the full CPU panel as a Rich Panel.
    cpu_data = output of monitors/cpu.get_all_cpu_data()
    """
    usage   = cpu_data.get("usage", 0)
    cores   = cpu_data.get("per_core", [])
    freq    = cpu_data.get("frequency", {})
    count   = cpu_data.get("count", {})
    temp    = cpu_data.get("temperature")
    times   = cpu_data.get("times", {})
    stats   = cpu_data.get("stats", {})

    content = Table.grid(padding=(0, 1))
    content.add_column()

    # ── Overall usage bar ─────────────────
    content.add_row(make_header("CPU Usage"))
    overall = Text.from_markup(
        f"  Overall   {cpu_bar(usage, width=35)}"
    )
    content.add_row(overall)
    content.add_row(Text(""))

    # ── Per-core bars ─────────────────────
    if cores:
        content.add_row(make_header("Per-Core Usage"))
        core_table = Table.grid(padding=(0, 2))
        core_table.add_column()
        core_table.add_column()

        left_rows  = []
        right_rows = []

        for i, pct in enumerate(cores):
            label = f"  Core {i:<3}"
            bar   = cpu_bar(pct, width=20)
            row   = Text.from_markup(f"{label} {bar}")
            if i % 2 == 0:
                left_rows.append(row)
            else:
                right_rows.append(row)

        for l, r in zip(left_rows, right_rows):
            core_table.add_row(l, r)
        if len(left_rows) > len(right_rows):
            core_table.add_row(left_rows[-1], Text(""))

        content.add_row(core_table)
        content.add_row(Text(""))

    # ── Sparkline history ─────────────────
    cpu_hist = history.get_cpu_history()
    if cpu_hist:
        content.add_row(make_header("Usage History"))
        content.add_row(make_sparkline("  Last 60s", cpu_hist, color="green", width=50))
        content.add_row(Text(""))

    # ── CPU info table ────────────────────
    content.add_row(make_header("CPU Details"))
    rows = [
        ("  Logical cores",  count.get("logical", "N/A")),
        ("  Physical cores", count.get("physical", "N/A")),
        ("  Frequency",      format_freq(freq.get("current", 0))),
        ("  Max frequency",  format_freq(freq.get("max", 0))),
        ("  Temperature",    format_temperature(temp) if temp else "N/A"),
        ("  User time",      f"{times.get('user', 0)}%"),
        ("  System time",    f"{times.get('system', 0)}%"),
        ("  Idle time",      f"{times.get('idle', 0)}%"),
        ("  Context switches", format_number(stats.get("ctx_switches", 0))),
        ("  Interrupts",     format_number(stats.get("interrupts", 0))),
    ]
    content.add_row(make_info_table(rows))

    return Panel(
        content,
        title=f"[{PANEL_TITLE_COLOR}] CPU Monitor [/]",
        border_style="cyan",
        padding=(0, 1),
    )


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    from rich.console import Console
    from monitors.cpu import get_all_cpu_data
    import time

    console = Console()
    # Warm up cpu_percent
    get_all_cpu_data()
    time.sleep(0.5)
    data = get_all_cpu_data()
    console.print(render_cpu_panel(data))
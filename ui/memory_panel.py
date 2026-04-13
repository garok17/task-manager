# ─────────────────────────────────────────
#  ui/memory_panel.py — Memory Panel
# ─────────────────────────────────────────

from rich.panel import Panel
from rich.table import Table
from rich.text  import Text
from rich       import box

from utils.colors     import ram_bar, colored_bar, PANEL_TITLE_COLOR, LABEL_COLOR, VALUE_COLOR, MUTED_COLOR
from utils.formatters import format_bytes
from ui.widgets       import make_header, make_sparkline, make_info_table, make_kv_row
from core.history     import history


def render_memory_panel(memory_data):
    """
    Renders the full Memory panel as a Rich Panel.
    memory_data = output of monitors/memory.get_all_memory_data()
    """
    ram      = memory_data.get("ram", {})
    swap     = memory_data.get("swap", {})
    pressure = memory_data.get("pressure", "unknown")

    ram_pct  = ram.get("percent", 0)
    swap_pct = swap.get("percent", 0)

    # Pressure color
    pressure_colors = {
        "low":      "green",
        "moderate": "yellow",
        "high":     "dark_orange",
        "critical": "red",
    }
    pressure_color = pressure_colors.get(pressure, "white")

    content = Table.grid(padding=(0, 1))
    content.add_column()

    # ── RAM usage bar ─────────────────────
    content.add_row(make_header("RAM Usage"))
    content.add_row(
        Text.from_markup(f"  RAM      {ram_bar(ram_pct, width=35)}")
    )
    content.add_row(
        Text.from_markup(
            f"  Swap     {colored_bar(swap_pct, width=35, warn=50, critical=75)}"
        )
    )
    content.add_row(Text(""))

    # ── Memory pressure indicator ─────────
    pressure_text = Text()
    pressure_text.append("  Memory Pressure:  ", style=LABEL_COLOR)
    pressure_text.append(
        f"● {pressure.upper()}",
        style=f"bold {pressure_color}"
    )
    content.add_row(pressure_text)
    content.add_row(Text(""))

    # ── Sparkline history ─────────────────
    ram_hist  = history.get_ram_history()
    swap_hist = history.get_swap_history()
    if ram_hist:
        content.add_row(make_header("Usage History"))
        content.add_row(make_sparkline("  RAM  (60s)", ram_hist,  color="green",  width=50))
        content.add_row(make_sparkline("  Swap (60s)", swap_hist, color="yellow", width=50))
        content.add_row(Text(""))

    # ── RAM Details ───────────────────────
    content.add_row(make_header("RAM Details"))
    ram_rows = [
        ("  Total",     f"{ram.get('total', 0)} GB"),
        ("  Used",      f"{ram.get('used', 0)} GB"),
        ("  Free",      f"{ram.get('free', 0)} GB"),
        ("  Cached",    f"{ram.get('cached', 0)} MB"),
        ("  Buffers",   f"{ram.get('buffers', 0)} MB"),
        ("  Usage",     f"{ram_pct}%"),
    ]
    content.add_row(make_info_table(ram_rows))
    content.add_row(Text(""))

    # ── Swap Details ──────────────────────
    content.add_row(make_header("Swap / Page File"))
    swap_rows = [
        ("  Total",     f"{swap.get('total', 0)} GB"),
        ("  Used",      f"{swap.get('used', 0)} GB"),
        ("  Free",      f"{swap.get('free', 0)} GB"),
        ("  Usage",     f"{swap_pct}%"),
        ("  Swapped in",  f"{swap.get('sin', 0)} MB"),
        ("  Swapped out", f"{swap.get('sout', 0)} MB"),
    ]
    content.add_row(make_info_table(swap_rows))

    return Panel(
        content,
        title=f"[{PANEL_TITLE_COLOR}] Memory Monitor [/]",
        border_style="magenta",
        padding=(0, 1),
    )


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    from rich.console    import Console
    from monitors.memory import get_all_memory_data

    console = Console()
    data    = get_all_memory_data()
    console.print(render_memory_panel(data))
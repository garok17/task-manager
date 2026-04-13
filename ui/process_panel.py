# ─────────────────────────────────────────
#  ui/process_panel.py — Process Panel
# ─────────────────────────────────────────

from rich.panel  import Panel
from rich.table  import Table
from rich.text   import Text
from rich.prompt import Prompt
from rich        import box

from utils.colors     import colorize_status, colorize_cpu, PANEL_TITLE_COLOR, LABEL_COLOR, VALUE_COLOR, MUTED_COLOR
from utils.formatters import format_pid, format_process_name, format_number
from ui.widgets       import make_header, make_info_table, make_process_table
from monitors.processes import get_process_list, get_process_count, get_process_summary


def render_process_panel(process_data, sort_by="cpu", selected_pid=None):
    """
    Renders the full Process panel as a Rich Panel.
    process_data = output of monitors/processes.get_all_process_data()
    """
    processes = process_data.get("list", [])
    count     = process_data.get("count", 0)
    summary   = process_data.get("summary", {})

    content = Table.grid(padding=(0, 1))
    content.add_column()

    # ── Process summary row ───────────────
    content.add_row(make_header("Process Overview"))

    summary_table = Table.grid(padding=(0, 3))
    summary_table.add_column()
    summary_table.add_column()
    summary_table.add_column()
    summary_table.add_column()
    summary_table.add_column()

    def stat_cell(label, value, color="white"):
        t = Text()
        t.append(f"{label}: ", style=LABEL_COLOR)
        t.append(str(value),   style=f"bold {color}")
        return t

    summary_table.add_row(
        stat_cell("Total",    count,                        "cyan"),
        stat_cell("Running",  summary.get("running",  0),  "green"),
        stat_cell("Sleeping", summary.get("sleeping", 0),  "white"),
        stat_cell("Stopped",  summary.get("stopped",  0),  "yellow"),
        stat_cell("Zombie",   summary.get("zombie",   0),  "red"),
    )
    content.add_row(Text("  "))
    content.add_row(summary_table)
    content.add_row(Text(""))

    # ── Sort indicator ────────────────────
    sort_hint = Text()
    sort_hint.append("  Sorted by: ", style=LABEL_COLOR)
    sort_hint.append(sort_by.upper(), style="bold cyan")
    sort_hint.append("   [c] CPU  [r] RAM  [n] Name  [p] PID", style=MUTED_COLOR)
    content.add_row(sort_hint)
    content.add_row(Text(""))

    # ── Process table ─────────────────────
    content.add_row(make_header("Running Processes"))
    content.add_row(make_process_table(processes, selected_pid=selected_pid))

    return Panel(
        content,
        title=f"[{PANEL_TITLE_COLOR}] Process Manager [/]",
        border_style="blue",
        padding=(0, 1),
    )


def render_kill_prompt(console, processes):
    """
    Interactively prompts user to enter a PID to kill.
    Returns the PID as int, or None if cancelled.
    """
    console.print("\n[bold yellow]Enter PID to kill (or press Enter to cancel):[/bold yellow]")
    try:
        pid_str = Prompt.ask("  PID", default="")
        if not pid_str.strip():
            return None
        pid = int(pid_str.strip())
        return pid
    except (ValueError, KeyboardInterrupt):
        return None


def render_process_detail(process):
    """
    Renders a detailed view of a single selected process.
    """
    if not process:
        return Text("No process selected.", style=MUTED_COLOR)

    rows = [
        ("PID",      str(process.get("pid", "—"))),
        ("Name",     process.get("name", "—")),
        ("Status",   process.get("status", "—")),
        ("CPU %",    f"{process.get('cpu', 0)}%"),
        ("RAM",      f"{process.get('ram_mb', 0)} MB"),
        ("Threads",  str(process.get("threads", 0))),
        ("User",     process.get("username", "—")),
    ]
    return Panel(
        make_info_table(rows, title="Process Detail"),
        border_style="yellow",
        padding=(0, 2),
    )


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    from rich.console      import Console
    from monitors.processes import get_all_process_data

    console = Console()
    data    = get_all_process_data()
    console.print(render_process_panel(data, sort_by="cpu"))
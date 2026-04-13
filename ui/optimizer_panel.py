# ─────────────────────────────────────────
#  ui/optimizer_panel.py — Optimizer Panel
# ─────────────────────────────────────────

from rich.panel  import Panel
from rich.table  import Table
from rich.text   import Text
from rich        import box

from utils.colors     import PANEL_TITLE_COLOR, LABEL_COLOR, VALUE_COLOR, MUTED_COLOR, SUCCESS_COLOR, ERROR_COLOR
from ui.widgets       import make_header, make_info_table
from core.optimizer   import (
    get_suggestions,
    get_top_cpu_hogs,
    get_top_ram_hogs,
    clear_ram_cache,
    kill_by_pid,
)


def render_optimizer_panel(snapshot, last_action=None):
    """
    Renders the Optimizer panel showing suggestions,
    top hogs, and last action result.
    snapshot = full data snapshot from scheduler
    """
    suggestions = get_suggestions(snapshot)
    cpu_hogs    = get_top_cpu_hogs(5)
    ram_hogs    = get_top_ram_hogs(5)

    content = Table.grid(padding=(0, 1))
    content.add_column()

    # ── Last action result ────────────────
    if last_action:
        success, message = last_action
        result_text = Text()
        result_text.append(
            f"  {'✓' if success else '✗'}  {message}",
            style=SUCCESS_COLOR if success else ERROR_COLOR
        )
        content.add_row(
            Panel(result_text, border_style="green" if success else "red", padding=(0, 1))
        )
        content.add_row(Text(""))

    # ── Suggestions ───────────────────────
    content.add_row(make_header("Optimization Suggestions"))
    for i, suggestion in enumerate(suggestions, 1):
        icon  = "✓" if "running well" in suggestion else "⚠"
        color = "green" if "running well" in suggestion else "yellow"
        text  = Text()
        text.append(f"  {icon}  ", style=f"bold {color}")
        text.append(suggestion,    style=VALUE_COLOR)
        content.add_row(text)
    content.add_row(Text(""))

    # ── Top CPU hogs ──────────────────────
    content.add_row(make_header("Top CPU Consumers"))
    cpu_table = Table(
        box=box.SIMPLE_HEAD,
        show_header=True,
        header_style="bold cyan",
        padding=(0, 2),
        expand=True,
    )
    cpu_table.add_column("PID",    justify="right",  width=7,  style=MUTED_COLOR)
    cpu_table.add_column("Name",   justify="left",   width=28, style=VALUE_COLOR)
    cpu_table.add_column("CPU %",  justify="right",  width=8,  style="cyan")

    for proc in cpu_hogs:
        cpu_table.add_row(
            str(proc.get("pid",  "?")),
            proc.get("name", "—")[:28],
            f"{proc.get('cpu', 0):.1f}%",
        )
    content.add_row(cpu_table)
    content.add_row(Text(""))

    # ── Top RAM hogs ──────────────────────
    content.add_row(make_header("Top RAM Consumers"))
    ram_table = Table(
        box=box.SIMPLE_HEAD,
        show_header=True,
        header_style="bold magenta",
        padding=(0, 2),
        expand=True,
    )
    ram_table.add_column("PID",    justify="right",  width=7,  style=MUTED_COLOR)
    ram_table.add_column("Name",   justify="left",   width=28, style=VALUE_COLOR)
    ram_table.add_column("RAM MB", justify="right",  width=9,  style="magenta")

    for proc in ram_hogs:
        ram_table.add_row(
            str(proc.get("pid",    "?")),
            proc.get("name", "—")[:28],
            str(proc.get("ram_mb", 0)),
        )
    content.add_row(ram_table)
    content.add_row(Text(""))

    # ── Available actions ─────────────────
    content.add_row(make_header("Available Actions"))
    actions = [
        ("[k]",  "Kill a process by PID"),
        ("[o]",  "Clear RAM cache (Linux/sudo only)"),
        ("[f5]", "Force data refresh"),
        ("[a]",  "View active alerts"),
    ]
    for key, desc in actions:
        t = Text()
        t.append(f"  {key:<6}", style="bold yellow")
        t.append(f"  {desc}",   style=VALUE_COLOR)
        content.add_row(t)

    return Panel(
        content,
        title=f"[{PANEL_TITLE_COLOR}] System Optimizer [/]",
        border_style="red",
        padding=(0, 1),
    )


def render_alerts_panel(alerts):
    """
    Renders a panel showing all recent system alerts.
    alerts = list of alert dicts from core/alerts.py
    """
    content = Table.grid(padding=(0, 1))
    content.add_column()

    content.add_row(make_header(f"Active Alerts ({len(alerts)})"))

    if not alerts:
        content.add_row(Text("  ✓  No active alerts — system is healthy.", style="green"))
    else:
        for alert in alerts:
            level    = alert.get("level", "warning")
            category = alert.get("category", "").upper()
            message  = alert.get("message", "")
            ts       = alert.get("timestamp", "")

            icon  = "🔴" if level == "critical" else "🟡"
            color = "red" if level == "critical" else "yellow"

            row = Text()
            row.append(f"  {icon} [{ts}] ", style=MUTED_COLOR)
            row.append(f"[{category}] ",    style=f"bold {color}")
            row.append(message,             style=VALUE_COLOR)
            content.add_row(row)

    return Panel(
        content,
        title=f"[{PANEL_TITLE_COLOR}] Alerts [/]",
        border_style="yellow",
        padding=(0, 1),
    )


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    from rich.console import Console
    from core.scheduler import scheduler
    import time

    console = Console()
    scheduler.start()
    time.sleep(2)
    snap = scheduler.get_snapshot()
    scheduler.stop()

    console.print(render_optimizer_panel(snap))
    console.print(render_alerts_panel([
        {"level": "warning",  "category": "cpu",  "message": "CPU at 72%", "timestamp": "12:00:01"},
        {"level": "critical", "category": "disk", "message": "Disk C:\\ at 92%", "timestamp": "12:00:02"},
    ]))
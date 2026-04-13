# ─────────────────────────────────────────
#  ui/widgets.py — Shared Reusable Widgets
# ─────────────────────────────────────────

from rich.console import Console
from rich.table   import Table
from rich.panel   import Panel
from rich.text    import Text
from rich.columns import Columns
from rich         import box

from utils.formatters import format_percent_bar, format_sparkline, format_bytes
from utils.colors     import (
    color_for_percent, colored_bar,
    cpu_bar, ram_bar, disk_bar,
    PANEL_TITLE_COLOR, LABEL_COLOR,
    VALUE_COLOR, MUTED_COLOR,
)

console = Console()


# ── Progress Bar Widget ───────────────────

def make_progress_bar(label, value, width=30, warn=60, critical=80, unit="%"):
    """
    Returns a Rich Text object showing:
    LABEL  [████████░░░░░░░░░░░░]  72.5%
    """
    bar   = colored_bar(value, width, warn, critical)
    text  = Text()
    text.append(f"{label:<18}", style=LABEL_COLOR)
    text.append_text(Text.from_markup(bar))
    return text


# ── Metric Card Widget ────────────────────

def make_metric_card(title, value, subtitle="", color="cyan"):
    """
    Returns a small Rich Panel showing a single metric.
    e.g. CPU Usage / 72.5% / 8 cores
    """
    content = Text(justify="center")
    content.append(f"\n{value}\n", style=f"bold {color}")
    if subtitle:
        content.append(subtitle, style=MUTED_COLOR)
    return Panel(
        content,
        title=f"[{PANEL_TITLE_COLOR}]{title}[/{PANEL_TITLE_COLOR}]",
        border_style=color,
        padding=(0, 2),
    )


# ── Sparkline Widget ──────────────────────

def make_sparkline(label, history, color="green", width=40):
    """
    Returns a Rich Text showing label + ASCII sparkline.
    e.g. CPU History  ▁▂▃▄▅▆▇█▇▆
    """
    spark = format_sparkline(history, width)
    text  = Text()
    text.append(f"{label:<18}", style=LABEL_COLOR)
    text.append(spark, style=color)
    return text


# ── Section Header ────────────────────────

def make_header(title, subtitle=""):
    """Returns a styled section header Text."""
    text = Text()
    text.append(f" {title} ", style=f"bold white on blue")
    if subtitle:
        text.append(f"  {subtitle}", style=MUTED_COLOR)
    return text


# ── Key-Value Row ─────────────────────────

def make_kv_row(key, value, key_width=20, value_style=VALUE_COLOR):
    """
    Returns a single key: value line as Rich Text.
    e.g. 'Total RAM:          16.00 GB'
    """
    text = Text()
    text.append(f"{key:<{key_width}}", style=LABEL_COLOR)
    text.append(str(value),            style=value_style)
    return text


# ── Info Table ────────────────────────────

def make_info_table(rows, title="", show_header=False):
    """
    Build a two-column key/value Rich Table.
    rows = [("Label", "Value"), ...]
    """
    table = Table(
        box=box.SIMPLE,
        show_header=show_header,
        title=title or None,
        title_style=PANEL_TITLE_COLOR,
        padding=(0, 1),
        expand=True,
    )
    table.add_column("Key",   style=LABEL_COLOR,  no_wrap=True)
    table.add_column("Value", style=VALUE_COLOR,   no_wrap=False)

    for key, val in rows:
        table.add_row(str(key), str(val))

    return table


# ── Process Table ─────────────────────────

def make_process_table(processes, selected_pid=None):
    """
    Build a Rich Table of running processes.
    processes = list of dicts from monitors/processes.py
    """
    from utils.colors     import colorize_cpu, colorize_ram, colorize_status
    from utils.formatters import format_process_name, format_pid

    table = Table(
        box=box.SIMPLE_HEAD,
        show_header=True,
        header_style="bold cyan",
        padding=(0, 1),
        expand=True,
    )

    table.add_column("PID",     justify="right",  width=7)
    table.add_column("Name",    justify="left",   width=26)
    table.add_column("Status",  justify="center", width=10)
    table.add_column("CPU %",   justify="right",  width=7)
    table.add_column("RAM MB",  justify="right",  width=8)
    table.add_column("Threads", justify="right",  width=8)
    table.add_column("User",    justify="left",   width=12)

    for proc in processes:
        pid     = proc.get("pid", 0)
        is_sel  = pid == selected_pid
        row_style = "on grey23" if is_sel else ""

        table.add_row(
            Text(format_pid(pid),                          style=MUTED_COLOR),
            Text(format_process_name(proc.get("name","")), style="bold white" if is_sel else VALUE_COLOR),
            Text.from_markup(colorize_status(proc.get("status", "?"))),
            Text.from_markup(colorize_cpu(proc.get("cpu", 0))),
            Text(str(proc.get("ram_mb", 0)),               style=VALUE_COLOR),
            Text(str(proc.get("threads", 0)),              style=MUTED_COLOR),
            Text(str(proc.get("username", "—"))[:12],      style=MUTED_COLOR),
            style=row_style,
        )

    return table


# ── Divider ───────────────────────────────

def make_divider(color="blue", char="─"):
    """Returns a full-width Rich Text divider line."""
    text = Text()
    text.append(char * 80, style=color)
    return text


# ── Status Bar ────────────────────────────

def make_status_bar(hint_text, timestamp=""):
    """
    Returns a bottom status bar Text with keybind hints.
    """
    from utils.colors import INFO_COLOR, MUTED_COLOR
    text = Text()
    text.append(" " + hint_text, style=INFO_COLOR)
    if timestamp:
        text.append(f"  Updated: {timestamp}", style=MUTED_COLOR)
    return text


# ── Alert Badge ───────────────────────────

def make_alert_badge(alerts):
    """
    Returns a small alert count badge.
    e.g.  ⚠ 3 alerts
    """
    if not alerts:
        return Text("  ✓ No alerts", style="green")
    text = Text()
    text.append(f"  ⚠ {len(alerts)} alert(s)", style="bold yellow")
    return text


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    from rich.console import Console
    c = Console()

    c.print(make_header("CPU Monitor", "8 cores / 3.60 GHz"))
    c.print(make_progress_bar("CPU Usage", 72.5))
    c.print(make_progress_bar("RAM Usage", 45.0))
    c.print(make_progress_bar("Disk C:\\",  91.0, warn=75, critical=90))
    c.print()
    c.print(make_sparkline("CPU History", [10,20,40,60,80,70,50,90,100,60]))
    c.print()

    rows = [
        ("CPU Cores",    "8 logical / 4 physical"),
        ("Frequency",    "3.60 GHz"),
        ("Temperature",  "68.5°C"),
    ]
    c.print(make_info_table(rows, title="CPU Details"))

    procs = [
        {"pid":1234,"name":"python","status":"running","cpu":12.5,"ram_mb":150,"threads":4,"username":"user"},
        {"pid":5678,"name":"chrome","status":"sleeping","cpu":3.2,"ram_mb":800,"threads":32,"username":"user"},
    ]
    c.print(make_process_table(procs, selected_pid=1234))
    c.print(make_status_bar("[q] Quit  [k] Kill  [Tab] Switch"))
    c.print(make_alert_badge([{"level":"warning"}]))
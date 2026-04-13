# ─────────────────────────────────────────
#  utils/colors.py — Terminal Color Helpers
# ─────────────────────────────────────────
#
#  Uses Rich markup style strings:
#  e.g. "[green]text[/green]"
#
#  Threshold logic:
#    0  – WARNING  → green   (safe)
#    WARNING – CRITICAL → yellow  (moderate)
#    CRITICAL – 100 → red     (danger)
# ─────────────────────────────────────────

from config import (
    CPU_ALERT_WARNING,  CPU_ALERT_CRITICAL,
    RAM_ALERT_WARNING,  RAM_ALERT_CRITICAL,
    DISK_ALERT_WARNING, DISK_ALERT_CRITICAL,
)


# ── Core color picker ─────────────────────

def color_for_percent(value, warn=60, critical=80):
    """
    Returns a Rich color name based on usage percentage.
    green → yellow → red
    """
    if value is None:
        return "white"
    if value >= critical:
        return "red"
    elif value >= warn:
        return "yellow"
    else:
        return "green"


def style_for_percent(value, warn=60, critical=80):
    """
    Returns a Rich style string for a percentage value.
    e.g. 'bold red' / 'yellow' / 'green'
    """
    color = color_for_percent(value, warn, critical)
    if value is not None and value >= critical:
        return f"bold {color}"
    return color


# ── Metric-specific wrappers ──────────────

def cpu_color(value):
    return color_for_percent(value, CPU_ALERT_WARNING, CPU_ALERT_CRITICAL)

def cpu_style(value):
    return style_for_percent(value, CPU_ALERT_WARNING, CPU_ALERT_CRITICAL)

def ram_color(value):
    return color_for_percent(value, RAM_ALERT_WARNING, RAM_ALERT_CRITICAL)

def ram_style(value):
    return style_for_percent(value, RAM_ALERT_WARNING, RAM_ALERT_CRITICAL)

def disk_color(value):
    return color_for_percent(value, DISK_ALERT_WARNING, DISK_ALERT_CRITICAL)

def disk_style(value):
    return style_for_percent(value, DISK_ALERT_WARNING, DISK_ALERT_CRITICAL)

def battery_color(value, plugged=False):
    if plugged:
        return "cyan"
    return color_for_percent(100 - value, warn=60, critical=80)


# ── Rich markup wrappers ──────────────────

def colorize(text, color):
    """Wrap text in Rich color markup."""
    return f"[{color}]{text}[/{color}]"

def colorize_percent(value, warn=60, critical=80):
    """Return colored percent string ready for Rich console."""
    color = color_for_percent(value, warn, critical)
    return f"[{color}]{value:.1f}%[/{color}]"

def colorize_cpu(value):
    return colorize_percent(value, CPU_ALERT_WARNING, CPU_ALERT_CRITICAL)

def colorize_ram(value):
    return colorize_percent(value, RAM_ALERT_WARNING, RAM_ALERT_CRITICAL)

def colorize_disk(value):
    return colorize_percent(value, DISK_ALERT_WARNING, DISK_ALERT_CRITICAL)

def colorize_status(status):
    """Color a process status string."""
    status_colors = {
        "running":  "green",
        "sleeping": "white",
        "stopped":  "yellow",
        "zombie":   "red",
        "dead":     "red",
        "idle":     "cyan",
    }
    color = status_colors.get(status.lower(), "white")
    return f"[{color}]{status}[/{color}]"

def colorize_battery(value, plugged=False):
    color = battery_color(value, plugged)
    icon  = "⚡" if plugged else "🔋"
    return f"[{color}]{icon} {value:.1f}%[/{color}]"

def colorize_alert(level):
    """Color an alert level label."""
    if level == "critical":
        return "[bold red]CRITICAL[/bold red]"
    elif level == "warning":
        return "[yellow]WARNING[/yellow]"
    return "[white]INFO[/white]"

def colorize_speed(bytes_per_sec):
    """Color network/disk speed — faster = more intense."""
    from utils.formatters import format_speed
    label = format_speed(bytes_per_sec)
    if bytes_per_sec >= 10 * 1024 * 1024:     # >= 10 MB/s
        return f"[bold cyan]{label}[/bold cyan]"
    elif bytes_per_sec >= 1 * 1024 * 1024:    # >= 1 MB/s
        return f"[cyan]{label}[/cyan]"
    elif bytes_per_sec >= 100 * 1024:          # >= 100 KB/s
        return f"[green]{label}[/green]"
    else:
        return f"[white]{label}[/white]"


# ── Bar chart coloring ────────────────────

def colored_bar(value, width=20, warn=60, critical=80):
    """
    Returns a colored Rich markup progress bar string.
    e.g. '[green]████████░░░░░░░░░░░░[/green] 40.0%'
    """
    value  = max(0, min(100, value or 0))
    filled = int((value / 100) * width)
    bar    = "█" * filled + "░" * (width - filled)
    color  = color_for_percent(value, warn, critical)
    return f"[{color}]{bar}[/{color}] {value:.1f}%"

def cpu_bar(value, width=20):
    return colored_bar(value, width, CPU_ALERT_WARNING, CPU_ALERT_CRITICAL)

def ram_bar(value, width=20):
    return colored_bar(value, width, RAM_ALERT_WARNING, RAM_ALERT_CRITICAL)

def disk_bar(value, width=20):
    return colored_bar(value, width, DISK_ALERT_WARNING, DISK_ALERT_CRITICAL)


# ── Panel title colors ────────────────────

PANEL_TITLE_COLOR  = "bold cyan"
SECTION_COLOR      = "bold white"
LABEL_COLOR        = "dim white"
VALUE_COLOR        = "white"
HEADER_COLOR       = "bold blue"
HIGHLIGHT_COLOR    = "bold yellow"
ERROR_COLOR        = "bold red"
SUCCESS_COLOR      = "bold green"
INFO_COLOR         = "cyan"
MUTED_COLOR        = "dim"


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    from rich.console import Console
    console = Console()

    console.print("=== Percent bars ===")
    console.print(cpu_bar(30))
    console.print(cpu_bar(72))
    console.print(cpu_bar(91))

    console.print("\n=== Colorized values ===")
    console.print(colorize_cpu(25))
    console.print(colorize_ram(78))
    console.print(colorize_disk(93))

    console.print("\n=== Status colors ===")
    for s in ["running", "sleeping", "stopped", "zombie"]:
        console.print(colorize_status(s))

    console.print("\n=== Battery ===")
    console.print(colorize_battery(85, plugged=True))
    console.print(colorize_battery(15, plugged=False))

    console.print("\n=== Speed ===")
    console.print(colorize_speed(512))
    console.print(colorize_speed(500_000))
    console.print(colorize_speed(15_000_000))
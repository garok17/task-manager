# ─────────────────────────────────────────
#  utils/formatters.py — Data Formatters
# ─────────────────────────────────────────

import time
from datetime import datetime


# ── Bytes formatting ─────────────────────

def bytes_to_kb(b):
    """Convert bytes to KB."""
    return round(b / 1024, 1)


def bytes_to_mb(b):
    """Convert bytes to MB."""
    return round(b / (1024 ** 2), 1)


def bytes_to_gb(b):
    """Convert bytes to GB."""
    return round(b / (1024 ** 3), 2)


def format_bytes(b):
    """
    Auto-format bytes into the most readable unit.
    e.g. 1048576 → '1.0 MB'
    """
    if b is None or b < 0:
        return "0 B"
    if b < 1024:
        return f"{b} B"
    elif b < 1024 ** 2:
        return f"{b / 1024:.1f} KB"
    elif b < 1024 ** 3:
        return f"{b / (1024**2):.1f} MB"
    elif b < 1024 ** 4:
        return f"{b / (1024**3):.2f} GB"
    else:
        return f"{b / (1024**4):.2f} TB"


def format_speed(bytes_per_sec):
    """
    Format network/disk speed as human-readable.
    e.g. 2048000 → '1.95 MB/s'
    """
    if bytes_per_sec is None or bytes_per_sec < 0:
        return "0 B/s"
    if bytes_per_sec < 1024:
        return f"{bytes_per_sec:.0f} B/s"
    elif bytes_per_sec < 1024 ** 2:
        return f"{bytes_per_sec / 1024:.1f} KB/s"
    elif bytes_per_sec < 1024 ** 3:
        return f"{bytes_per_sec / (1024**2):.2f} MB/s"
    else:
        return f"{bytes_per_sec / (1024**3):.2f} GB/s"


# ── Percentage formatting ─────────────────

def format_percent(value, decimals=1):
    """
    Format a float as a percentage string.
    e.g. 72.456 → '72.5%'
    """
    if value is None:
        return "N/A"
    return f"{round(value, decimals)}%"


def format_percent_bar(value, width=20, fill="█", empty="░"):
    """
    Renders a text-based progress bar.
    e.g. value=60, width=10 → '██████░░░░  60%'
    """
    value    = max(0, min(100, value or 0))
    filled   = int((value / 100) * width)
    bar      = fill * filled + empty * (width - filled)
    return f"[{bar}] {value:.1f}%"


# ── Time formatting ───────────────────────

def format_uptime(seconds):
    """
    Convert uptime in seconds to readable string.
    e.g. 90061 → '1d 1h 01m'
    """
    if seconds is None or seconds < 0:
        return "Unknown"
    days    = int(seconds // 86400)
    hours   = int((seconds % 86400) // 3600)
    minutes = int((seconds % 3600) // 60)

    if days > 0:
        return f"{days}d {hours}h {minutes:02d}m"
    elif hours > 0:
        return f"{hours}h {minutes:02d}m"
    else:
        return f"{minutes}m"


def format_timestamp(ts=None):
    """
    Format a Unix timestamp as HH:MM:SS.
    Uses current time if ts is None.
    """
    if ts is None:
        ts = time.time()
    return datetime.fromtimestamp(ts).strftime("%H:%M:%S")


def format_datetime(ts=None):
    """Format a Unix timestamp as YYYY-MM-DD HH:MM:SS."""
    if ts is None:
        ts = time.time()
    return datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")


def format_seconds(secs):
    """
    Format seconds into mm:ss or hh:mm:ss.
    e.g. 3725 → '1:02:05'
    """
    if secs is None or secs < 0:
        return "—"
    secs  = int(secs)
    h     = secs // 3600
    m     = (secs % 3600) // 60
    s     = secs % 60
    if h > 0:
        return f"{h}:{m:02d}:{s:02d}"
    return f"{m}:{s:02d}"


# ── Number formatting ─────────────────────

def format_number(n):
    """
    Add thousand separators.
    e.g. 1234567 → '1,234,567'
    """
    if n is None:
        return "0"
    return f"{int(n):,}"


def format_freq(mhz):
    """
    Format CPU frequency.
    e.g. 3600 MHz → '3.60 GHz'
    """
    if mhz is None or mhz == 0:
        return "N/A"
    if mhz >= 1000:
        return f"{mhz / 1000:.2f} GHz"
    return f"{mhz:.0f} MHz"


def format_temperature(celsius):
    """
    Format temperature value.
    e.g. 72.5 → '72.5°C'
    """
    if celsius is None:
        return "N/A"
    return f"{celsius:.1f}°C"


def format_pid(pid):
    """Right-aligned PID string."""
    return str(pid).rjust(6)


def format_process_name(name, max_len=25):
    """Truncate long process names with ellipsis."""
    if not name:
        return "—"
    if len(name) > max_len:
        return name[:max_len - 1] + "…"
    return name.ljust(max_len)


# ── Sparkline ────────────────────────────

SPARK_CHARS = " ▁▂▃▄▅▆▇█"

def format_sparkline(values, width=20):
    """
    Render a mini ASCII sparkline from a list of values (0–100).
    e.g. [10, 40, 70, 90] → '▁▃▆█'
    """
    if not values:
        return " " * width

    # Take last `width` values
    vals = list(values)[-width:]
    if not vals:
        return " " * width

    max_val = max(vals) or 1
    result  = ""
    for v in vals:
        idx     = int((v / max_val) * (len(SPARK_CHARS) - 1))
        result += SPARK_CHARS[idx]

    # Pad left if shorter than width
    return result.rjust(width)


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    print(format_bytes(0))
    print(format_bytes(512))
    print(format_bytes(1_048_576))
    print(format_bytes(2_684_354_560))

    print(format_speed(0))
    print(format_speed(512))
    print(format_speed(1_500_000))

    print(format_percent(72.456))
    print(format_percent_bar(72.456))

    print(format_uptime(90061))
    print(format_uptime(3725))

    print(format_freq(3600))
    print(format_freq(800))

    print(format_temperature(72.5))
    print(format_number(1_234_567))

    print(format_sparkline([10, 20, 40, 60, 80, 100, 70, 50, 30, 10]))
    print(format_process_name("Microsoft Edge Helper (Renderer)"))
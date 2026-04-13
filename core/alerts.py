# ─────────────────────────────────────────
#  core/alerts.py — Threshold Alert System
# ─────────────────────────────────────────

import time
from config import (
    CPU_ALERT_WARNING,  CPU_ALERT_CRITICAL,
    RAM_ALERT_WARNING,  RAM_ALERT_CRITICAL,
    DISK_ALERT_WARNING, DISK_ALERT_CRITICAL,
)

# Track when each alert was last fired to avoid spam
_last_fired = {}
ALERT_COOLDOWN = 30  # seconds between repeated alerts


def _should_fire(key):
    """Returns True if enough time has passed since the last alert."""
    now = time.time()
    last = _last_fired.get(key, 0)
    if now - last >= ALERT_COOLDOWN:
        _last_fired[key] = now
        return True
    return False


def _make_alert(level, category, message):
    """Build a standard alert dictionary."""
    return {
        "level":     level,       # 'warning' or 'critical'
        "category":  category,    # 'cpu', 'ram', 'disk', 'network', 'battery'
        "message":   message,
        "timestamp": time.strftime("%H:%M:%S"),
    }


# ── Individual checkers ──────────────────

def check_cpu_alerts(cpu_data):
    alerts = []
    usage = cpu_data.get("usage", 0)

    if usage >= CPU_ALERT_CRITICAL and _should_fire("cpu_critical"):
        alerts.append(_make_alert(
            "critical", "cpu",
            f"CPU CRITICAL: {usage}% usage — system may be overloaded"
        ))
    elif usage >= CPU_ALERT_WARNING and _should_fire("cpu_warning"):
        alerts.append(_make_alert(
            "warning", "cpu",
            f"CPU WARNING: {usage}% usage"
        ))

    # Temperature alert
    temp = cpu_data.get("temperature")
    if temp and temp >= 90 and _should_fire("cpu_temp_critical"):
        alerts.append(_make_alert(
            "critical", "cpu",
            f"CPU TEMPERATURE CRITICAL: {temp}°C — risk of thermal throttling"
        ))
    elif temp and temp >= 75 and _should_fire("cpu_temp_warning"):
        alerts.append(_make_alert(
            "warning", "cpu",
            f"CPU temperature high: {temp}°C"
        ))

    return alerts


def check_ram_alerts(memory_data):
    alerts = []
    ram  = memory_data.get("ram", {})
    swap = memory_data.get("swap", {})

    ram_pct  = ram.get("percent", 0)
    swap_pct = swap.get("percent", 0)

    if ram_pct >= RAM_ALERT_CRITICAL and _should_fire("ram_critical"):
        alerts.append(_make_alert(
            "critical", "ram",
            f"RAM CRITICAL: {ram_pct}% used — consider closing applications"
        ))
    elif ram_pct >= RAM_ALERT_WARNING and _should_fire("ram_warning"):
        alerts.append(_make_alert(
            "warning", "ram",
            f"RAM WARNING: {ram_pct}% used"
        ))

    if swap_pct >= 80 and _should_fire("swap_high"):
        alerts.append(_make_alert(
            "warning", "ram",
            f"Swap usage high: {swap_pct}% — system is using disk as RAM"
        ))

    return alerts


def check_disk_alerts(disk_data):
    alerts = []
    partitions = disk_data.get("partitions", [])

    for part in partitions:
        pct   = part.get("percent", 0)
        mount = part.get("mountpoint", "?")
        key   = f"disk_{mount}"

        if pct >= DISK_ALERT_CRITICAL and _should_fire(f"{key}_critical"):
            alerts.append(_make_alert(
                "critical", "disk",
                f"DISK CRITICAL: {mount} is {pct}% full — free up space immediately"
            ))
        elif pct >= DISK_ALERT_WARNING and _should_fire(f"{key}_warning"):
            alerts.append(_make_alert(
                "warning", "disk",
                f"Disk WARNING: {mount} is {pct}% full"
            ))

    return alerts


def check_battery_alerts(battery_data):
    alerts = []
    bat = battery_data.get("battery")
    if bat is None:
        return alerts

    pct     = bat.get("percent", 100)
    plugged = bat.get("plugged", True)

    if not plugged:
        if pct <= 5 and _should_fire("bat_critical"):
            alerts.append(_make_alert(
                "critical", "battery",
                f"BATTERY CRITICAL: {pct}% — plug in immediately"
            ))
        elif pct <= 20 and _should_fire("bat_low"):
            alerts.append(_make_alert(
                "warning", "battery",
                f"Battery low: {pct}% remaining"
            ))

    return alerts


# ── Main entry point ─────────────────────

def check_alerts(snapshot):
    """
    Run all alert checks against the latest data snapshot.
    Returns a list of alert dicts (may be empty).
    """
    alerts = []
    alerts += check_cpu_alerts(snapshot.get("cpu", {}))
    alerts += check_ram_alerts(snapshot.get("memory", {}))
    alerts += check_disk_alerts(snapshot.get("disk", {}))
    alerts += check_battery_alerts(snapshot.get("battery", {}))
    return alerts


def format_alert(alert):
    """Format an alert dict into a colored terminal string."""
    level    = alert.get("level", "warning")
    category = alert.get("category", "").upper()
    message  = alert.get("message", "")
    ts       = alert.get("timestamp", "")

    icon = "🔴" if level == "critical" else "🟡"
    return f"{icon} [{ts}] [{category}] {message}"


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    fake_snapshot = {
        "cpu":    {"usage": 92, "temperature": 88},
        "memory": {"ram": {"percent": 82}, "swap": {"percent": 85}},
        "disk":   {"partitions": [{"mountpoint": "C:\\", "percent": 91}]},
        "battery":{"battery": {"percent": 12, "plugged": False}},
    }
    results = check_alerts(fake_snapshot)
    if results:
        for a in results:
            print(format_alert(a))
    else:
        print("No alerts.")
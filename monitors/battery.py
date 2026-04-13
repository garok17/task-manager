# ─────────────────────────────────────────
#  monitors/battery.py — Battery Data Collector
# ─────────────────────────────────────────

import psutil


def get_battery():
    """
    Returns battery status.
    Returns None if no battery found (e.g. desktop PC).
    """
    battery = psutil.sensors_battery()
    if battery is None:
        return None

    percent   = round(battery.percent, 1)
    plugged   = battery.power_plugged
    secs_left = battery.secsleft

    # Convert seconds left to readable format
    time_left = _format_time_left(secs_left, plugged)

    # Status label
    if plugged:
        if percent >= 100:
            status = "Full"
        else:
            status = "Charging"
    else:
        status = "Discharging"

    # Health label based on %
    health = _get_health_label(percent, plugged)

    return {
        "percent":   percent,
        "plugged":   plugged,
        "status":    status,
        "time_left": time_left,
        "health":    health,
        "secs_left": secs_left,
    }


def _format_time_left(secs, plugged):
    """Converts seconds remaining to h:mm format."""
    if plugged:
        return "Plugged in"
    if secs == psutil.POWER_TIME_UNLIMITED:
        return "Unlimited"
    if secs == psutil.POWER_TIME_UNKNOWN or secs < 0:
        return "Calculating..."
    hours   = secs // 3600
    minutes = (secs % 3600) // 60
    return f"{hours}h {minutes:02d}m remaining"


def _get_health_label(percent, plugged):
    """Returns a health label based on charge level."""
    if plugged:
        return "good"
    if percent > 50:
        return "good"
    elif percent > 20:
        return "moderate"
    else:
        return "low"


def get_all_battery_data():
    """Returns all battery metrics. None if no battery."""
    return {"battery": get_battery()}


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    import json
    data = get_all_battery_data()
    if data["battery"]:
        print(json.dumps(data, indent=2))
    else:
        print("No battery detected (desktop PC or battery sensor unavailable).")
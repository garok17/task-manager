# ─────────────────────────────────────────
#  monitors/cpu.py — CPU Data Collector
# ─────────────────────────────────────────

import psutil
from config import TEMPERATURE_UNIT


def get_cpu_usage():
    """Overall CPU usage percentage."""
    return psutil.cpu_percent(interval=0.1)


def get_per_core_usage():
    """CPU usage % for each individual core."""
    return psutil.cpu_percent(interval=0.1, percpu=True)


def get_cpu_frequency():
    """
    Returns current, min, max CPU frequency in MHz.
    Returns None if not available.
    """
    freq = psutil.cpu_freq()
    if freq:
        return {
            "current": round(freq.current, 1),
            "min":     round(freq.min, 1),
            "max":     round(freq.max, 1),
        }
    return {"current": 0, "min": 0, "max": 0}


def get_cpu_count():
    """Returns logical and physical core counts."""
    return {
        "logical":  psutil.cpu_count(logical=True),
        "physical": psutil.cpu_count(logical=False),
    }


def get_cpu_temperature():
    try:
        import wmi
        w = wmi.WMI(namespace="root\\OpenHardwareMonitor")
        sensors = w.Sensor()
        for sensor in sensors:
            if sensor.SensorType == "Temperature" and "CPU" in sensor.Name:
                return round(float(sensor.Value), 1)
    except Exception:
        return None
    return None


def get_cpu_stats():
    """CPU context switches, interrupts, syscalls."""
    stats = psutil.cpu_stats()
    return {
        "ctx_switches": stats.ctx_switches,
        "interrupts":   stats.interrupts,
        "syscalls":     getattr(stats, "syscalls", 0),
    }


def get_cpu_times():
    """CPU time breakdown: user, system, idle (%)."""
    times = psutil.cpu_times_percent(interval=0.1)
    return {
        "user":   round(times.user, 1),
        "system": round(times.system, 1),
        "idle":   round(times.idle, 1),
    }


def get_all_cpu_data():
    """Returns all CPU metrics in one dictionary."""
    return {
        "usage":       get_cpu_usage(),
        "per_core":    get_per_core_usage(),
        "frequency":   get_cpu_frequency(),
        "count":       get_cpu_count(),
        "temperature": get_cpu_temperature(),
        "stats":       get_cpu_stats(),
        "times":       get_cpu_times(),
    }


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    import json
    data = get_all_cpu_data()
    print(json.dumps(data, indent=2))
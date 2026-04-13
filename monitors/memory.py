# ─────────────────────────────────────────
#  monitors/memory.py — Memory Data Collector
# ─────────────────────────────────────────

import psutil


def bytes_to_gb(b):
    """Convert bytes to GB rounded to 2 decimal places."""
    return round(b / (1024 ** 3), 2)


def bytes_to_mb(b):
    """Convert bytes to MB rounded to 1 decimal place."""
    return round(b / (1024 ** 2), 1)


def get_ram():
    """
    Returns RAM stats:
    total, used, free, available, percent used.
    """
    ram = psutil.virtual_memory()
    return {
        "total":     bytes_to_gb(ram.total),
        "used":      bytes_to_gb(ram.used),
        "free":      bytes_to_gb(ram.available),
        "cached":    bytes_to_mb(getattr(ram, "cached", 0)),
        "buffers":   bytes_to_mb(getattr(ram, "buffers", 0)),
        "percent":   ram.percent,
    }


def get_swap():
    """
    Returns Swap/Page file stats:
    total, used, free, percent used.
    """
    swap = psutil.swap_memory()
    return {
        "total":   bytes_to_gb(swap.total),
        "used":    bytes_to_gb(swap.used),
        "free":    bytes_to_gb(swap.free),
        "percent": swap.percent,
        "sin":     bytes_to_mb(swap.sin),   # swapped in from disk
        "sout":    bytes_to_mb(swap.sout),  # swapped out to disk
    }


def get_memory_pressure():
    """
    Simple pressure label based on RAM usage %.
    Returns: 'low', 'moderate', 'high', 'critical'
    """
    percent = psutil.virtual_memory().percent
    if percent < 50:
        return "low"
    elif percent < 70:
        return "moderate"
    elif percent < 85:
        return "high"
    else:
        return "critical"


def get_all_memory_data():
    """Returns all memory metrics in one dictionary."""
    return {
        "ram":      get_ram(),
        "swap":     get_swap(),
        "pressure": get_memory_pressure(),
    }


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    import json
    data = get_all_memory_data()
    print(json.dumps(data, indent=2))
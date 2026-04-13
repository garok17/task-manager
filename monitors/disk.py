# ─────────────────────────────────────────
#  monitors/disk.py — Disk Data Collector
# ─────────────────────────────────────────

import psutil


def bytes_to_gb(b):
    return round(b / (1024 ** 3), 2)


def bytes_to_mb(b):
    return round(b / (1024 ** 2), 1)


def get_disk_partitions():
    """
    Returns usage info for every mounted disk partition.
    Skips unreadable/virtual mounts.
    """
    partitions = []
    for part in psutil.disk_partitions(all=False):
        try:
            usage = psutil.disk_usage(part.mountpoint)
            partitions.append({
                "device":      part.device,
                "mountpoint":  part.mountpoint,
                "fstype":      part.fstype,
                "total":       bytes_to_gb(usage.total),
                "used":        bytes_to_gb(usage.used),
                "free":        bytes_to_gb(usage.free),
                "percent":     usage.percent,
            })
        except (PermissionError, OSError):
            continue
    return partitions


def get_disk_io():
    """
    Returns disk read/write speeds and counts since boot.
    """
    try:
        io = psutil.disk_io_counters()
        if io is None:
            return None
        return {
            "read_count":  io.read_count,
            "write_count": io.write_count,
            "read_mb":     bytes_to_mb(io.read_bytes),
            "write_mb":    bytes_to_mb(io.write_bytes),
            "read_time_ms":  io.read_time,
            "write_time_ms": io.write_time,
        }
    except Exception:
        return None


def get_disk_io_per_drive():
    """
    Returns per-drive read/write counters.
    """
    try:
        counters = psutil.disk_io_counters(perdisk=True)
        result = {}
        for drive, io in counters.items():
            result[drive] = {
                "read_mb":  bytes_to_mb(io.read_bytes),
                "write_mb": bytes_to_mb(io.write_bytes),
            }
        return result
    except Exception:
        return {}


def get_all_disk_data():
    """Returns all disk metrics in one dictionary."""
    return {
        "partitions":   get_disk_partitions(),
        "io":           get_disk_io(),
        "io_per_drive": get_disk_io_per_drive(),
    }


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    import json
    data = get_all_disk_data()
    print(json.dumps(data, indent=2))
# ─────────────────────────────────────────
#  monitors/network.py — Network Data Collector
# ─────────────────────────────────────────

import time
import psutil
from config import NETWORK_INTERFACE

# Store previous snapshot to calculate speed
_prev_bytes_sent = 0
_prev_bytes_recv = 0
_prev_time       = time.time()


def bytes_to_mb(b):
    return round(b / (1024 ** 2), 2)


def bytes_to_kb(b):
    return round(b / 1024, 1)


def format_speed(bytes_per_sec):
    """Auto-format speed as KB/s or MB/s."""
    if bytes_per_sec >= 1024 * 1024:
        return f"{bytes_per_sec / (1024**2):.2f} MB/s"
    elif bytes_per_sec >= 1024:
        return f"{bytes_per_sec / 1024:.1f} KB/s"
    else:
        return f"{bytes_per_sec:.0f} B/s"


def get_network_speed():
    """
    Calculates real-time upload and download speed
    by comparing current vs previous byte counters.
    """
    global _prev_bytes_sent, _prev_bytes_recv, _prev_time

    try:
        if NETWORK_INTERFACE:
            counters = psutil.net_io_counters(pernic=True)
            io = counters.get(NETWORK_INTERFACE)
            if io is None:
                return _empty_speed()
        else:
            io = psutil.net_io_counters()

        now         = time.time()
        elapsed     = now - _prev_time or 1

        upload_speed   = (io.bytes_sent - _prev_bytes_sent) / elapsed
        download_speed = (io.bytes_recv - _prev_bytes_recv) / elapsed

        # Update previous snapshot
        _prev_bytes_sent = io.bytes_sent
        _prev_bytes_recv = io.bytes_recv
        _prev_time       = now

        return {
            "upload_speed":    max(0, upload_speed),
            "download_speed":  max(0, download_speed),
            "upload_label":    format_speed(max(0, upload_speed)),
            "download_label":  format_speed(max(0, download_speed)),
            "total_sent_mb":   bytes_to_mb(io.bytes_sent),
            "total_recv_mb":   bytes_to_mb(io.bytes_recv),
            "packets_sent":    io.packets_sent,
            "packets_recv":    io.packets_recv,
            "errors_in":       io.errin,
            "errors_out":      io.errout,
            "drop_in":         io.dropin,
            "drop_out":        io.dropout,
        }
    except Exception:
        return _empty_speed()


def _empty_speed():
    return {
        "upload_speed": 0, "download_speed": 0,
        "upload_label": "0 B/s", "download_label": "0 B/s",
        "total_sent_mb": 0, "total_recv_mb": 0,
        "packets_sent": 0, "packets_recv": 0,
        "errors_in": 0, "errors_out": 0,
        "drop_in": 0, "drop_out": 0,
    }


def get_network_interfaces():
    """Returns a list of all active network interfaces with their IPs."""
    interfaces = []
    addrs = psutil.net_if_addrs()
    stats = psutil.net_if_stats()
    for name, addr_list in addrs.items():
        is_up = stats[name].isup if name in stats else False
        ipv4 = next((a.address for a in addr_list if a.family.name == "AF_INET"), "—")
        interfaces.append({
            "name":  name,
            "ipv4":  ipv4,
            "is_up": is_up,
        })
    return interfaces


def get_all_network_data():
    """Returns all network metrics in one dictionary."""
    return {
        "speed":      get_network_speed(),
        "interfaces": get_network_interfaces(),
    }


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    import json
    print("Measuring speed (2 samples)...")
    get_network_speed()          # warm up
    time.sleep(1)
    data = get_all_network_data()
    print(json.dumps(data, indent=2, default=str))
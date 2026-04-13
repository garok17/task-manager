# ─────────────────────────────────────────
#  core/history.py — Historical Data Store
# ─────────────────────────────────────────

from collections import deque
from config import HISTORY_LENGTH


class History:
    """
    Stores the last N data points for each metric.
    Used to draw sparklines and live graphs in the UI.
    """

    def __init__(self, maxlen=HISTORY_LENGTH):
        self.maxlen = maxlen

        # CPU
        self.cpu_usage    = deque(maxlen=maxlen)
        self.cpu_per_core = deque(maxlen=maxlen)

        # Memory
        self.ram_percent  = deque(maxlen=maxlen)
        self.swap_percent = deque(maxlen=maxlen)

        # Network
        self.upload_speed   = deque(maxlen=maxlen)
        self.download_speed = deque(maxlen=maxlen)

        # Disk I/O
        self.disk_read_mb  = deque(maxlen=maxlen)
        self.disk_write_mb = deque(maxlen=maxlen)

    # ── Update methods ───────────────────

    def update_cpu(self, cpu_data):
        """Push new CPU data point."""
        self.cpu_usage.append(cpu_data.get("usage", 0))
        self.cpu_per_core.append(cpu_data.get("per_core", []))

    def update_memory(self, memory_data):
        """Push new memory data point."""
        ram  = memory_data.get("ram", {})
        swap = memory_data.get("swap", {})
        self.ram_percent.append(ram.get("percent", 0))
        self.swap_percent.append(swap.get("percent", 0))

    def update_network(self, network_data):
        """Push new network speed data point."""
        speed = network_data.get("speed", {})
        self.upload_speed.append(speed.get("upload_speed", 0))
        self.download_speed.append(speed.get("download_speed", 0))

    def update_disk(self, disk_data):
        """Push new disk I/O data point."""
        io = disk_data.get("io") or {}
        self.disk_read_mb.append(io.get("read_mb", 0))
        self.disk_write_mb.append(io.get("write_mb", 0))

    def update_all(self, snapshot):
        """
        Update all history from a full data snapshot.
        snapshot = {cpu, memory, disk, network}
        """
        if "cpu"     in snapshot: self.update_cpu(snapshot["cpu"])
        if "memory"  in snapshot: self.update_memory(snapshot["memory"])
        if "network" in snapshot: self.update_network(snapshot["network"])
        if "disk"    in snapshot: self.update_disk(snapshot["disk"])

    # ── Query methods ────────────────────

    def get_cpu_history(self):
        """Returns list of CPU usage % over time."""
        return list(self.cpu_usage)

    def get_ram_history(self):
        """Returns list of RAM usage % over time."""
        return list(self.ram_percent)

    def get_swap_history(self):
        """Returns list of swap usage % over time."""
        return list(self.swap_percent)

    def get_upload_history(self):
        """Returns list of upload speeds (bytes/sec) over time."""
        return list(self.upload_speed)

    def get_download_history(self):
        """Returns list of download speeds (bytes/sec) over time."""
        return list(self.download_speed)

    def get_disk_read_history(self):
        return list(self.disk_read_mb)

    def get_disk_write_history(self):
        return list(self.disk_write_mb)

    def get_latest_cpu(self):
        """Returns the most recent CPU usage %."""
        return self.cpu_usage[-1] if self.cpu_usage else 0

    def get_latest_ram(self):
        return self.ram_percent[-1] if self.ram_percent else 0

    def get_average_cpu(self):
        """Returns average CPU usage over stored history."""
        if not self.cpu_usage:
            return 0
        return round(sum(self.cpu_usage) / len(self.cpu_usage), 1)

    def get_average_ram(self):
        if not self.ram_percent:
            return 0
        return round(sum(self.ram_percent) / len(self.ram_percent), 1)

    def clear(self):
        """Wipe all stored history."""
        self.cpu_usage.clear()
        self.cpu_per_core.clear()
        self.ram_percent.clear()
        self.swap_percent.clear()
        self.upload_speed.clear()
        self.download_speed.clear()
        self.disk_read_mb.clear()
        self.disk_write_mb.clear()


# ── Singleton instance (shared across app) ───
history = History()


# ── Quick test ───────────────────────────────
if __name__ == "__main__":
    # Simulate some data points
    for i in range(5):
        history.update_all({
            "cpu":     {"usage": 20 + i * 10, "per_core": [15, 25]},
            "memory":  {"ram": {"percent": 50 + i}, "swap": {"percent": 10}},
            "network": {"speed": {"upload_speed": 1024 * i, "download_speed": 2048 * i}},
            "disk":    {"io": {"read_mb": 10 * i, "write_mb": 5 * i}},
        })

    print("CPU history:     ", history.get_cpu_history())
    print("RAM history:     ", history.get_ram_history())
    print("Avg CPU:         ", history.get_average_cpu())
    print("Latest RAM:      ", history.get_latest_ram())
    print("Upload history:  ", history.get_upload_history())
# ─────────────────────────────────────────
#  core/scheduler.py — Data Refresh Loop
# ─────────────────────────────────────────

import time
import threading
from config import REFRESH_INTERVAL

from monitors.cpu       import get_all_cpu_data
from monitors.memory    import get_all_memory_data
from monitors.disk      import get_all_disk_data
from monitors.network   import get_all_network_data
from monitors.processes import get_all_process_data
from monitors.battery   import get_all_battery_data

from core.history import history
from core.alerts  import check_alerts


class Scheduler:
    """
    Runs a background thread that collects system data
    every REFRESH_INTERVAL seconds and stores it in
    a shared snapshot dictionary.
    """

    def __init__(self):
        self._running  = False
        self._thread   = None
        self._lock     = threading.Lock()
        self._snapshot = {}
        self._callbacks = []       # UI refresh callbacks
        self._alerts    = []       # recent alert messages

    # ── Start / Stop ─────────────────────

    def start(self):
        """Start the background data collection loop."""
        if self._running:
            return
        self._running = True
        self._thread  = threading.Thread(
            target=self._loop, daemon=True, name="scheduler"
        )
        self._thread.start()

    def stop(self):
        """Stop the background loop."""
        self._running = False

    # ── Core loop ────────────────────────

    def _loop(self):
        while self._running:
            start_time = time.time()
            self._collect()
            elapsed = time.time() - start_time
            sleep_for = max(0, REFRESH_INTERVAL - elapsed)
            time.sleep(sleep_for)

    def _collect(self):
        """Collect all system data and update the snapshot."""
        try:
            snapshot = {
                "cpu":       get_all_cpu_data(),
                "memory":    get_all_memory_data(),
                "disk":      get_all_disk_data(),
                "network":   get_all_network_data(),
                "processes": get_all_process_data(),
                "battery":   get_all_battery_data(),
                "timestamp": time.time(),
            }

            # Update history
            history.update_all(snapshot)

            # Check for alerts
            new_alerts = check_alerts(snapshot)
            if new_alerts:
                with self._lock:
                    self._alerts.extend(new_alerts)
                    self._alerts = self._alerts[-50:]  # keep last 50

            # Store snapshot
            with self._lock:
                self._snapshot = snapshot

            # Notify UI callbacks
            for cb in self._callbacks:
                try:
                    cb(snapshot)
                except Exception:
                    pass

        except Exception as e:
            pass  # Don't crash the loop on a single bad read

    # ── Data access ──────────────────────

    def get_snapshot(self):
        """Returns the latest full data snapshot (thread-safe)."""
        with self._lock:
            return dict(self._snapshot)

    def get(self, key, default=None):
        """Get a specific section from the latest snapshot."""
        with self._lock:
            return self._snapshot.get(key, default)

    def get_alerts(self, clear=False):
        """Returns recent alert messages. Optionally clears them."""
        with self._lock:
            alerts = list(self._alerts)
            if clear:
                self._alerts.clear()
            return alerts

    # ── Callbacks ────────────────────────

    def register_callback(self, fn):
        """Register a function to call after each data refresh."""
        self._callbacks.append(fn)

    def unregister_callback(self, fn):
        if fn in self._callbacks:
            self._callbacks.remove(fn)

    @property
    def is_running(self):
        return self._running


# ── Singleton instance ────────────────────
scheduler = Scheduler()


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    print("Starting scheduler... (press Ctrl+C to stop)")
    scheduler.start()
    try:
        for _ in range(5):
            time.sleep(REFRESH_INTERVAL + 0.2)
            snap = scheduler.get_snapshot()
            cpu  = snap.get("cpu", {}).get("usage", 0)
            ram  = snap.get("memory", {}).get("ram", {}).get("percent", 0)
            net  = snap.get("network", {}).get("speed", {})
            print(f"  CPU: {cpu}%  |  RAM: {ram}%  |  "
                  f"↑ {net.get('upload_label','?')}  "
                  f"↓ {net.get('download_label','?')}")
    except KeyboardInterrupt:
        scheduler.stop()
        print("Stopped.")
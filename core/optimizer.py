# ─────────────────────────────────────────
#  core/optimizer.py — System Optimizer
# ─────────────────────────────────────────

import os
import sys
import psutil
import platform
from monitors.processes import kill_process


def bytes_to_mb(b):
    return round(b / (1024 ** 2), 1)


# ── Process actions ──────────────────────

def kill_by_pid(pid):
    """
    Kill a process by PID.
    Returns (success: bool, message: str)
    """
    return kill_process(pid)


def kill_by_name(name):
    """
    Kill all processes matching a name.
    Returns list of (success, message) tuples.
    """
    results = []
    for proc in psutil.process_iter(["pid", "name"]):
        try:
            if proc.info["name"].lower() == name.lower():
                result = kill_process(proc.info["pid"])
                results.append(result)
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    if not results:
        return [(False, f"No process named '{name}' found.")]
    return results


def get_top_cpu_hogs(n=5):
    """Returns top N processes consuming the most CPU."""
    procs = []
    for proc in psutil.process_iter(["pid", "name", "cpu_percent"]):
        try:
            procs.append({
                "pid":  proc.info["pid"],
                "name": proc.info["name"],
                "cpu":  proc.info["cpu_percent"] or 0,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return sorted(procs, key=lambda p: p["cpu"], reverse=True)[:n]


def get_top_ram_hogs(n=5):
    """Returns top N processes consuming the most RAM."""
    procs = []
    for proc in psutil.process_iter(["pid", "name", "memory_info"]):
        try:
            mem = proc.info["memory_info"]
            procs.append({
                "pid":    proc.info["pid"],
                "name":   proc.info["name"],
                "ram_mb": bytes_to_mb(mem.rss) if mem else 0,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return sorted(procs, key=lambda p: p["ram_mb"], reverse=True)[:n]


# ── Memory optimization ──────────────────

def clear_ram_cache():
    """
    Clears memory cache where supported.
    Linux: drops page cache via /proc/sys/vm/drop_caches
    Windows/macOS: not supported at OS level from Python.
    Returns (success, message)
    """
    system = platform.system()

    if system == "Linux":
        try:
            if os.geteuid() != 0:
                return False, "Root access required to clear cache on Linux. Run with sudo."
            with open("/proc/sys/vm/drop_caches", "w") as f:
                f.write("3\n")
            return True, "Linux page cache cleared successfully."
        except Exception as e:
            return False, f"Failed to clear cache: {e}"

    elif system == "Windows":
        return False, "Cache clearing not directly supported on Windows. Close unused apps instead."

    elif system == "Darwin":
        return False, "Cache clearing not directly supported on macOS. Use Activity Monitor or restart apps."

    return False, f"Unsupported OS: {system}"


# ── Optimization suggestions ─────────────

def get_suggestions(snapshot):
    """
    Analyzes current system state and returns
    a list of actionable suggestion strings.
    """
    suggestions = []

    cpu    = snapshot.get("cpu", {})
    memory = snapshot.get("memory", {})
    disk   = snapshot.get("disk", {})
    bat    = (snapshot.get("battery") or {}).get("battery")

    # CPU suggestions
    cpu_pct = cpu.get("usage", 0)
    if cpu_pct > 85:
        hogs = get_top_cpu_hogs(3)
        names = ", ".join(p["name"] for p in hogs if p["cpu"] > 5)
        if names:
            suggestions.append(f"High CPU: Consider closing — {names}")

    # RAM suggestions
    ram_pct = memory.get("ram", {}).get("percent", 0)
    if ram_pct > 80:
        hogs = get_top_ram_hogs(3)
        names = ", ".join(f"{p['name']} ({p['ram_mb']} MB)" for p in hogs)
        suggestions.append(f"High RAM: Top consumers — {names}")

    swap_pct = memory.get("swap", {}).get("percent", 0)
    if swap_pct > 60:
        suggestions.append("Swap usage is high — system is slow due to disk-based memory")

    # Disk suggestions
    for part in disk.get("partitions", []):
        if part.get("percent", 0) > 90:
            suggestions.append(
                f"Disk almost full: {part['mountpoint']} ({part['percent']}%) — free up space"
            )

    # Battery suggestions
    if bat and not bat.get("plugged") and bat.get("percent", 100) < 20:
        suggestions.append(f"Battery low ({bat['percent']}%) — plug in charger")

    if not suggestions:
        suggestions.append("System is running well. No actions needed.")

    return suggestions


def run_full_optimization(snapshot):
    """
    Runs all safe optimizations and returns a summary report.
    """
    report = []

    # Clear cache if on Linux
    success, msg = clear_ram_cache()
    report.append(("Cache clear", success, msg))

    # Get suggestions
    suggestions = get_suggestions(snapshot)
    report.append(("Suggestions", True, suggestions))

    return report


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    print("=== Top CPU hogs ===")
    for p in get_top_cpu_hogs():
        print(f"  [{p['pid']}] {p['name']:<30} {p['cpu']}%")

    print("\n=== Top RAM hogs ===")
    for p in get_top_ram_hogs():
        print(f"  [{p['pid']}] {p['name']:<30} {p['ram_mb']} MB")

    print("\n=== Cache clear ===")
    ok, msg = clear_ram_cache()
    print(f"  {'OK' if ok else 'FAIL'}: {msg}")
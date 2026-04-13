# ─────────────────────────────────────────
#  monitors/processes.py — Process Data Collector
# ─────────────────────────────────────────

import psutil
from config import MAX_PROCESSES, DEFAULT_SORT_BY, SORT_DESCENDING


def bytes_to_mb(b):
    return round(b / (1024 ** 2), 1)


def get_process_list(sort_by=DEFAULT_SORT_BY, limit=MAX_PROCESSES):
    """
    Returns a list of running processes sorted by the given field.
    sort_by options: 'cpu', 'ram', 'name', 'pid'
    """
    processes = []

    for proc in psutil.process_iter([
        "pid", "name", "status",
        "cpu_percent", "memory_info",
        "username", "create_time", "num_threads"
    ]):
        try:
            info = proc.info
            mem  = info.get("memory_info")
            processes.append({
                "pid":        info["pid"],
                "name":       info["name"] or "—",
                "status":     info["status"],
                "cpu":        round(info["cpu_percent"] or 0, 1),
                "ram_mb":     bytes_to_mb(mem.rss) if mem else 0,
                "username":   info.get("username") or "—",
                "threads":    info.get("num_threads") or 0,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue

    # Sort
    sort_key_map = {
        "cpu":  lambda p: p["cpu"],
        "ram":  lambda p: p["ram_mb"],
        "name": lambda p: p["name"].lower(),
        "pid":  lambda p: p["pid"],
    }
    key = sort_key_map.get(sort_by, sort_key_map["cpu"])
    processes.sort(key=key, reverse=SORT_DESCENDING if sort_by != "name" else False)

    return processes[:limit]


def get_process_count():
    """Returns total number of running processes."""
    return len(psutil.pids())


def get_process_summary():
    """
    Returns counts by process status:
    running, sleeping, stopped, zombie.
    """
    summary = {"running": 0, "sleeping": 0, "stopped": 0, "zombie": 0, "other": 0}
    for proc in psutil.process_iter(["status"]):
        try:
            status = proc.info["status"]
            if status in summary:
                summary[status] += 1
            else:
                summary["other"] += 1
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue
    return summary


def kill_process(pid):
    """
    Kills a process by PID.
    Returns (True, message) on success, (False, error) on failure.
    """
    try:
        proc = psutil.Process(pid)
        name = proc.name()
        proc.terminate()
        proc.wait(timeout=3)
        return True, f"Process '{name}' (PID {pid}) terminated."
    except psutil.NoSuchProcess:
        return False, f"PID {pid} does not exist."
    except psutil.AccessDenied:
        return False, f"Access denied — cannot kill PID {pid}."
    except psutil.TimeoutExpired:
        try:
            proc.kill()
            return True, f"PID {pid} force-killed."
        except Exception as e:
            return False, str(e)
    except Exception as e:
        return False, str(e)


def get_all_process_data():
    """Returns all process metrics in one dictionary."""
    return {
        "list":    get_process_list(),
        "count":   get_process_count(),
        "summary": get_process_summary(),
    }


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    import json
    data = get_all_process_data()
    print(f"Total processes: {data['count']}")
    print(f"Summary: {data['summary']}")
    print("\nTop processes:")
    for p in data["list"][:5]:
        print(f"  [{p['pid']}] {p['name']:<30} CPU: {p['cpu']}%  RAM: {p['ram_mb']} MB")
# ─────────────────────────────────────────
#  utils/keybinds.py — Keyboard Bindings
# ─────────────────────────────────────────

from config import (
    KEY_QUIT,
    KEY_KILL_PROCESS,
    KEY_SORT_CPU,
    KEY_SORT_RAM,
    KEY_SORT_NAME,
    KEY_OPTIMIZE,
    KEY_REFRESH,
)


# ── Keybind registry ──────────────────────

KEYBINDS = {
    # Navigation
    KEY_QUIT:          {"label": "Quit",             "group": "general"},
    "tab":             {"label": "Next panel",        "group": "navigation"},
    "shift+tab":       {"label": "Prev panel",        "group": "navigation"},
    "up":              {"label": "Scroll up",         "group": "navigation"},
    "down":            {"label": "Scroll down",       "group": "navigation"},
    "pageup":          {"label": "Page up",           "group": "navigation"},
    "pagedown":        {"label": "Page down",         "group": "navigation"},
    "home":            {"label": "Go to top",         "group": "navigation"},
    "end":             {"label": "Go to bottom",      "group": "navigation"},

    # Process actions
    KEY_KILL_PROCESS:  {"label": "Kill process",      "group": "process"},
    "enter":           {"label": "Select process",    "group": "process"},
    "escape":          {"label": "Deselect",          "group": "process"},

    # Sorting
    KEY_SORT_CPU:      {"label": "Sort by CPU",       "group": "sort"},
    KEY_SORT_RAM:      {"label": "Sort by RAM",       "group": "sort"},
    KEY_SORT_NAME:     {"label": "Sort by name",      "group": "sort"},
    "p":               {"label": "Sort by PID",       "group": "sort"},

    # Views / panels
    "1":               {"label": "Dashboard view",    "group": "view"},
    "2":               {"label": "Processes view",    "group": "view"},
    "3":               {"label": "Performance view",  "group": "view"},
    "4":               {"label": "Network view",      "group": "view"},
    "5":               {"label": "Disk view",         "group": "view"},
    "6":               {"label": "Optimizer view",    "group": "view"},

    # Actions
    KEY_OPTIMIZE:      {"label": "Run optimizer",     "group": "action"},
    KEY_REFRESH:       {"label": "Force refresh",     "group": "action"},
    "a":               {"label": "Show alerts",       "group": "action"},
    "h":               {"label": "Help",              "group": "action"},
    "?":               {"label": "Help",              "group": "action"},
}


# ── Lookup helpers ────────────────────────

def get_label(key):
    """Return the label for a key binding."""
    return KEYBINDS.get(key, {}).get("label", "Unknown")


def get_group(key):
    """Return the group for a key binding."""
    return KEYBINDS.get(key, {}).get("group", "general")


def get_by_group(group):
    """Return all keybinds in a specific group."""
    return {
        k: v for k, v in KEYBINDS.items()
        if v.get("group") == group
    }


def is_valid_key(key):
    """Check if a key is registered."""
    return key in KEYBINDS


# ── Help text generator ───────────────────

def get_help_text():
    """
    Returns a formatted help string showing all keybinds
    grouped by category. Ready to print to terminal.
    """
    groups = {
        "general":    "General",
        "navigation": "Navigation",
        "process":    "Process Actions",
        "sort":       "Sort",
        "view":       "Views",
        "action":     "Actions",
    }

    lines = []
    lines.append("╔══════════════════════════════════╗")
    lines.append("║        KEYBOARD SHORTCUTS        ║")
    lines.append("╠══════════════════════════════════╣")

    for group_key, group_name in groups.items():
        binds = get_by_group(group_key)
        if not binds:
            continue
        lines.append(f"║  {group_name:<32}║")
        lines.append("║" + "─" * 34 + "║")
        for key, info in binds.items():
            key_str   = f"[{key}]".ljust(14)
            label_str = info["label"].ljust(18)
            lines.append(f"║  {key_str}  {label_str}║")
        lines.append("║" + " " * 34 + "║")

    lines.append("╚══════════════════════════════════╝")
    return "\n".join(lines)


def get_statusbar_hint():
    """
    Returns a short one-line hint string for the bottom status bar.
    """
    return (
        f"[{KEY_QUIT}] Quit  "
        f"[Tab] Switch  "
        f"[{KEY_KILL_PROCESS}] Kill  "
        f"[{KEY_SORT_CPU}] CPU  "
        f"[{KEY_SORT_RAM}] RAM  "
        f"[{KEY_OPTIMIZE}] Optimize  "
        f"[h] Help"
    )


def get_action_for_key(key, app_state):
    """
    Maps a key press to an action name.
    app_state: dict with current app context (e.g. active panel)
    Returns action string or None.
    """
    action_map = {
        KEY_QUIT:         "quit",
        "tab":            "next_panel",
        "shift+tab":      "prev_panel",
        "up":             "scroll_up",
        "down":           "scroll_down",
        "pageup":         "page_up",
        "pagedown":       "page_down",
        "home":           "go_top",
        "end":            "go_bottom",
        "enter":          "select",
        "escape":         "deselect",
        KEY_KILL_PROCESS: "kill_process",
        KEY_SORT_CPU:     "sort_cpu",
        KEY_SORT_RAM:     "sort_ram",
        KEY_SORT_NAME:    "sort_name",
        "p":              "sort_pid",
        "1":              "view_dashboard",
        "2":              "view_processes",
        "3":              "view_performance",
        "4":              "view_network",
        "5":              "view_disk",
        "6":              "view_optimizer",
        KEY_OPTIMIZE:     "run_optimize",
        KEY_REFRESH:      "force_refresh",
        "a":              "show_alerts",
        "h":              "show_help",
        "?":              "show_help",
    }
    return action_map.get(key)


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    print(get_help_text())
    print()
    print("Status bar hint:")
    print(get_statusbar_hint())
    print()
    print("Action for 'k':", get_action_for_key("k", {}))
    print("Action for '3':", get_action_for_key("3", {}))
    print("Valid key 'q':", is_valid_key("q"))
    print("Valid key 'z':", is_valid_key("z"))
# ─────────────────────────────────────────
#  Task Manager — Global Configuration
# ─────────────────────────────────────────

# Refresh interval in seconds (how often data updates)
REFRESH_INTERVAL = 1.5

# Number of past data points to keep for graphs/sparklines
HISTORY_LENGTH = 60

# ── Alert Thresholds (%) ──────────────────
CPU_ALERT_WARNING  = 70   # yellow warning
CPU_ALERT_CRITICAL = 85   # red critical

RAM_ALERT_WARNING  = 70
RAM_ALERT_CRITICAL = 80

DISK_ALERT_WARNING  = 75
DISK_ALERT_CRITICAL = 90

# ── Color Thresholds (%) ─────────────────
# Below WARNING  → green
# WARNING–CRITICAL → yellow
# Above CRITICAL → red

# ── Process Table ────────────────────────
MAX_PROCESSES     = 20    # max rows shown in process table
DEFAULT_SORT_BY   = "cpu" # options: "cpu", "ram", "name", "pid"
SORT_DESCENDING   = True

# ── Network ──────────────────────────────
NETWORK_INTERFACE = None  # None = auto-detect primary interface

# ── Display ──────────────────────────────
APP_TITLE         = "Terminal Task Manager"
DATE_FORMAT       = "%Y-%m-%d %H:%M:%S"
TEMPERATURE_UNIT  = "C"   # "C" for Celsius, "F" for Fahrenheit

# ── Keybindings ──────────────────────────
KEY_QUIT          = "q"
KEY_KILL_PROCESS  = "k"
KEY_SORT_CPU      = "c"
KEY_SORT_RAM      = "r"
KEY_SORT_NAME     = "n"
KEY_OPTIMIZE      = "o"
KEY_REFRESH       = "f5"
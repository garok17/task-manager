# task-manager

# 🖥️ Terminal Task Manager

A fully-featured, real-time system monitoring tool that runs directly in your terminal.
Built with Python, Rich, and psutil — no GUI required.

---

## 📸 What It Shows

- **CPU** — usage %, per-core bars, frequency, temperature, sparkline history
- **RAM** — used/free/total, swap usage, memory pressure label
- **Disk** — storage per drive, read/write I/O speed
- **Network** — live upload/download speed, total data transferred, interfaces
- **Processes** — sortable live process table, kill by PID
- **Optimizer** — top CPU/RAM hogs, smart suggestions, alert system
- **Battery** — charge %, status, time remaining

---

## 📁 Project Structure

```
task-manager/
│
├── main.py                  # Entry point — run this file
├── config.py                # Global settings and thresholds
├── requirements.txt         # Python dependencies
├── README.md                # This file
│
├── monitors/                # OS data collectors (psutil)
│   ├── cpu.py               # CPU usage, frequency, temperature
│   ├── memory.py            # RAM and swap stats
│   ├── disk.py              # Storage and I/O per drive
│   ├── network.py           # Upload/download speed, interfaces
│   ├── processes.py         # Running processes, kill by PID
│   └── battery.py           # Battery charge and status
│
├── core/                    # App logic and data management
│   ├── history.py           # Stores last 60 data points for graphs
│   ├── scheduler.py         # Background thread — refreshes every 1.5s
│   ├── alerts.py            # Threshold-based warning system
│   └── optimizer.py         # Kill processes, cache clear, suggestions
│
├── utils/                   # Helper utilities
│   ├── formatters.py        # Format bytes, speed, time, sparklines
│   ├── colors.py            # Green/yellow/red Rich color helpers
│   └── keybinds.py          # Keyboard shortcuts and action mapper
│
└── ui/                      # Terminal UI panels (Rich library)
    ├── widgets.py            # Shared: progress bars, tables, sparklines
    ├── cpu_panel.py          # CPU monitor panel
    ├── memory_panel.py       # Memory monitor panel
    ├── disk_panel.py         # Disk & storage panel
    ├── network_panel.py      # Network monitor panel
    ├── process_panel.py      # Process manager panel
    ├── optimizer_panel.py    # Optimizer and alerts panel
    └── dashboard.py          # Main layout — combines all panels
```

---

## 🧰 Libraries & Concepts

### Core Libraries

| Library | Version | Purpose |
|---------|---------|---------|
| `psutil` | ≥ 5.9.0 | Reads CPU, RAM, disk, network, and process data from the OS |
| `rich` | ≥ 13.0.0 | Renders colored text, tables, panels, and live updating TUI |
| `textual` | ≥ 0.47.0 | Advanced TUI framework built on Rich (for future extensions) |
| `pynput` | optional | Enables real-time keyboard input without blocking the UI |

### Python Standard Library Used

| Module | Purpose |
|--------|---------|
| `collections.deque` | Fixed-length history buffer for sparkline graphs |
| `threading` | Background data collection thread (non-blocking UI) |
| `time` | Timing refresh intervals and timestamps |
| `platform` | Detect OS for platform-specific behavior |
| `sys` | Python version checks and clean exit |
| `os` | File system access for Linux cache clearing |
| `select` | Non-blocking stdin check for splash screen timer |

### Key Concepts

**Threading** — The scheduler runs in a `daemon` background thread, collecting system
data every 1.5 seconds. The UI reads from a shared snapshot dictionary protected by a
`threading.Lock()` to prevent race conditions.

**Deque (Ring Buffer)** — History data (CPU %, RAM %, speeds) is stored in a
`collections.deque(maxlen=60)` — a fixed-size circular buffer that automatically
drops old values as new ones arrive.

**IPC Pattern (Callback System)** — The scheduler supports registering UI callback
functions that fire after every data refresh, decoupling data collection from rendering.

**Rich Live Rendering** — The `rich.live.Live` context manager handles terminal
clearing and redrawing efficiently, updating only what changed rather than reprinting
the entire screen.

**Sparklines** — ASCII art mini-graphs built by mapping data values to Unicode block
characters (`▁▂▃▄▅▆▇█`) to visualize trends in a single line of text.

**Threshold Alerting with Cooldown** — Alerts fire only when a metric crosses a
threshold AND enough time has passed since the last alert for that metric (30 second
cooldown), preventing spam.

**Cross-platform Design** — All monitors use `psutil` which abstracts OS differences.
Platform-specific features (temperature on Linux, cache clearing) degrade gracefully
with informative messages on unsupported platforms.

---

## ⚙️ Configuration (`config.py`)

| Setting | Default | Description |
|---------|---------|-------------|
| `REFRESH_INTERVAL` | `1.5` | Seconds between data updates |
| `HISTORY_LENGTH` | `60` | Number of data points stored for graphs |
| `CPU_ALERT_WARNING` | `70` | CPU % to show yellow warning |
| `CPU_ALERT_CRITICAL` | `85` | CPU % to show red critical alert |
| `RAM_ALERT_WARNING` | `70` | RAM % warning threshold |
| `RAM_ALERT_CRITICAL` | `80` | RAM % critical threshold |
| `DISK_ALERT_WARNING` | `75` | Disk % warning threshold |
| `DISK_ALERT_CRITICAL` | `90` | Disk % critical threshold |
| `MAX_PROCESSES` | `20` | Max rows shown in process table |
| `DEFAULT_SORT_BY` | `"cpu"` | Default process sort column |
| `TEMPERATURE_UNIT` | `"C"` | Temperature unit: `"C"` or `"F"` |

---

## 🚀 Getting Started

### Prerequisites

- Python **3.8 or higher**
- pip (Python package manager)
- Windows 10/11, Linux, or macOS

Check your Python version:
```bash
python --version
```

---

### Step 1 — Clone the Repository

If this project is on GitHub:
```bash
git clone https://github.com/your-username/task-manager.git
cd task-manager
```

Or if you have the files locally, just navigate to the folder:
```bash
cd path/to/task-manager
```

---

### Step 2 — Install Dependencies

```bash
pip install -r requirements.txt
```

For keyboard navigation support (recommended):
```bash
pip install pynput
```

---

### Step 3 — Run the App

```bash
python main.py
```

The splash screen will appear for 2 seconds, then the dashboard launches automatically.
Press **Enter** to skip the splash and start immediately.

---

### Step 4 — Navigate the Dashboard

| Key | Action |
|-----|--------|
| `1` | Dashboard (overview of all metrics) |
| `2` | Processes (sortable process table) |
| `3` | CPU monitor |
| `4` | Network monitor |
| `5` | Disk & storage monitor |
| `6` | Optimizer & suggestions |
| `Tab` | Cycle to next panel |
| `Shift+Tab` | Cycle to previous panel |
| `c` | Sort processes by CPU |
| `r` | Sort processes by RAM |
| `n` | Sort processes by name |
| `p` | Sort processes by PID |
| `k` | Kill a process (enter PID when prompted) |
| `o` | Run optimizer |
| `a` | View active alerts |
| `h` or `?` | Show help / all keybinds |
| `q` | Quit |

---

## 🪟 Windows Notes

Two limitations exist on Windows:

**1. Temperature sensors** — Windows does not expose CPU temperature through standard
APIs. Temperature will show as `N/A`. To enable it, install
[LibreHardwareMonitor](https://github.com/LibreHardwareMonitor/LibreHardwareMonitor)
and run:
```bash
pip install wmi
```

**2. Cache clearing** — Clearing RAM cache is a Linux-only feature. On Windows the
optimizer will still show suggestions and kill processes, but cache clearing is skipped.

---

## 🐧 Linux Notes

Cache clearing requires root access. Run with sudo to enable it:
```bash
sudo python main.py
```

---

## 🍎 macOS Notes

Temperature sensors and cache clearing are not supported on macOS from Python directly.
All other features work normally.

---

## 🔧 Troubleshooting

**`refresh_per_second must be > 0` error**
Open `ui/dashboard.py` and find the `Live(...)` call. Change:
```python
refresh_per_second=int(1 / REFRESH_INTERVAL)
```
to:
```python
refresh_per_second=max(1, int(1 / REFRESH_INTERVAL))
```

**`ModuleNotFoundError: No module named 'psutil'`**
Run: `pip install -r requirements.txt`

**Keyboard input not working**
Install pynput: `pip install pynput`
Without it the dashboard still runs but keyboard navigation is disabled.

**App crashes on startup**
Make sure all folders exist: `monitors/`, `core/`, `utils/`, `ui/`
Each folder must contain the correct `.py` files as shown in the project structure above.

**Process table is empty**
On Windows, some processes require admin privileges to read.
Try running the terminal as Administrator.

---

## 📦 Full Dependency List

```
psutil>=5.9.0
rich>=13.0.0
textual>=0.47.0
pynput          (optional — for keyboard support)
wmi             (optional — for CPU temp on Windows)
```

---

## 🛠️ Built With

- [Python](https://www.python.org/) — core language
- [psutil](https://github.com/giampaolo/psutil) — cross-platform system monitoring
- [Rich](https://github.com/Textualize/rich) — terminal formatting and live UI
- [Textual](https://github.com/Textualize/textual) — TUI framework

---

## 📄 License

This project is open source and free to use for personal and educational purposes.

---

*Built step by step — 22 files, one terminal dashboard.*

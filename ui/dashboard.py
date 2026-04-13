# ─────────────────────────────────────────
#  ui/dashboard.py — Main Dashboard Layout
# ─────────────────────────────────────────

import time
import sys
from rich.console import Console
from rich.layout  import Layout
from rich.panel   import Panel
from rich.table   import Table
from rich.text    import Text
from rich.live    import Live
from rich.columns import Columns
from rich         import box

from config       import APP_TITLE, REFRESH_INTERVAL
from core.scheduler    import scheduler
from core.history      import history
from core.optimizer    import kill_by_pid, clear_ram_cache

from ui.widgets         import make_status_bar, make_alert_badge, make_divider
from ui.cpu_panel       import render_cpu_panel
from ui.memory_panel    import render_memory_panel
from ui.disk_panel      import render_disk_panel
from ui.network_panel   import render_network_panel
from ui.process_panel   import render_process_panel, render_kill_prompt
from ui.optimizer_panel import render_optimizer_panel, render_alerts_panel

from utils.colors     import PANEL_TITLE_COLOR, MUTED_COLOR
from utils.formatters import format_timestamp
from utils.keybinds   import get_statusbar_hint

console = Console()


# ── View names ────────────────────────────
VIEWS = ["dashboard", "processes", "cpu", "memory", "network", "disk", "optimizer", "alerts"]


class Dashboard:
    """
    Main TUI Dashboard controller.
    Manages view switching, keyboard input, and live rendering.
    """

    def __init__(self):
        self.current_view  = "dashboard"
        self.sort_by       = "cpu"
        self.selected_pid  = None
        self.last_action   = None
        self.running       = True
        self.scroll_offset = 0

    # ── Render current view ───────────────

    def render(self, snapshot):
        """Build and return the renderable for the current view."""
        if not snapshot:
            return Text("  Collecting data...", style=MUTED_COLOR)

        view = self.current_view

        if view == "dashboard":
            return self._render_dashboard(snapshot)
        elif view == "cpu":
            return render_cpu_panel(snapshot.get("cpu", {}))
        elif view == "memory":
            return render_memory_panel(snapshot.get("memory", {}))
        elif view == "disk":
            return render_disk_panel(snapshot.get("disk", {}))
        elif view == "network":
            return render_network_panel(snapshot.get("network", {}))
        elif view == "processes":
            return render_process_panel(
                snapshot.get("processes", {}),
                sort_by=self.sort_by,
                selected_pid=self.selected_pid,
            )
        elif view == "optimizer":
            return render_optimizer_panel(snapshot, last_action=self.last_action)
        elif view == "alerts":
            return render_alerts_panel(scheduler.get_alerts())
        else:
            return Text(f"Unknown view: {view}", style="red")

    def _render_dashboard(self, snapshot):
        """Overview dashboard — summary cards for all metrics."""
        cpu    = snapshot.get("cpu", {})
        memory = snapshot.get("memory", {})
        disk   = snapshot.get("disk", {})
        net    = snapshot.get("network", {})
        bat    = (snapshot.get("battery") or {}).get("battery")
        procs  = snapshot.get("processes", {})

        content = Table.grid(padding=(0, 1))
        content.add_column()

        # Title bar
        title_text = Text(justify="center")
        title_text.append(f"\n  {APP_TITLE}  ", style="bold white on blue")
        title_text.append(
            f"   {format_timestamp()}",
            style=MUTED_COLOR
        )
        content.add_row(title_text)
        content.add_row(Text(""))

        # ── Top row: CPU + RAM bars ───────
        from utils.colors import cpu_bar, ram_bar, disk_bar, colorize_speed

        top = Table.grid(padding=(0, 2))
        top.add_column(ratio=1)
        top.add_column(ratio=1)

        cpu_pct = cpu.get("usage", 0)
        ram_pct = memory.get("ram", {}).get("percent", 0)

        left = Table.grid(padding=(0, 0))
        left.add_column()
        left.add_row(Text("  CPU", style="bold cyan"))
        left.add_row(Text.from_markup(f"  {cpu_bar(cpu_pct, width=28)}"))
        left.add_row(Text(""))
        left.add_row(Text("  RAM", style="bold magenta"))
        left.add_row(Text.from_markup(f"  {ram_bar(ram_pct, width=28)}"))

        right = Table.grid(padding=(0, 0))
        right.add_column()

        # Network speed
        speed = net.get("speed", {})
        right.add_row(Text("  Network", style="bold green"))
        up_text   = Text()
        down_text = Text()
        up_text.append("  ▲ ", style=MUTED_COLOR)
        up_text.append_text(Text.from_markup(colorize_speed(speed.get("upload_speed", 0))))
        down_text.append("  ▼ ", style=MUTED_COLOR)
        down_text.append_text(Text.from_markup(colorize_speed(speed.get("download_speed", 0))))
        right.add_row(up_text)
        right.add_row(down_text)
        right.add_row(Text(""))

        # Battery
        if bat:
            from utils.colors import colorize_battery
            right.add_row(Text("  Battery", style="bold yellow"))
            right.add_row(Text.from_markup(
                f"  {colorize_battery(bat.get('percent', 0), bat.get('plugged', False))}"
                f"  {bat.get('time_left', '')}"
            ))

        top.add_row(
            Panel(left,  border_style="cyan",    title="[cyan]CPU & RAM[/cyan]",   padding=(0,1)),
            Panel(right, border_style="green",   title="[green]Network[/green]",   padding=(0,1)),
        )
        content.add_row(top)
        content.add_row(Text(""))

        # ── Disk usage bars ───────────────
        partitions = disk.get("partitions", [])
        if partitions:
            disk_grid = Table.grid(padding=(0, 1))
            disk_grid.add_column()
            disk_grid.add_row(Text("  Storage", style="bold yellow"))
            for part in partitions[:4]:
                mount = part.get("mountpoint", "?")
                pct   = part.get("percent", 0)
                disk_grid.add_row(
                    Text.from_markup(f"  {mount:<10} {disk_bar(pct, width=30)}")
                )
            content.add_row(
                Panel(disk_grid, border_style="yellow", title="[yellow]Disk[/yellow]", padding=(0,1))
            )
            content.add_row(Text(""))

        # ── Process summary ───────────────
        proc_summary = procs.get("summary", {})
        proc_count   = procs.get("count", 0)
        proc_text    = Text()
        proc_text.append("  Processes: ", style=MUTED_COLOR)
        proc_text.append(str(proc_count), style="bold cyan")
        proc_text.append("   Running: ", style=MUTED_COLOR)
        proc_text.append(str(proc_summary.get("running",  0)), style="bold green")
        proc_text.append("   Sleeping: ", style=MUTED_COLOR)
        proc_text.append(str(proc_summary.get("sleeping", 0)), style="white")
        proc_text.append("   Zombie: ",  style=MUTED_COLOR)
        proc_text.append(str(proc_summary.get("zombie",   0)), style="bold red")
        content.add_row(proc_text)
        content.add_row(Text(""))

        # ── Alerts badge ──────────────────
        alerts = scheduler.get_alerts()
        content.add_row(make_alert_badge(alerts))
        content.add_row(Text(""))

        # ── Sparklines row ────────────────
        cpu_hist  = history.get_cpu_history()
        ram_hist  = history.get_ram_history()
        from ui.widgets import make_sparkline
        if cpu_hist:
            content.add_row(Text("  History", style=MUTED_COLOR))
            content.add_row(make_sparkline("  CPU", cpu_hist, color="cyan",    width=55))
            content.add_row(make_sparkline("  RAM", ram_hist, color="magenta", width=55))

        return Panel(content, border_style="blue", padding=(0, 1))

    # ── Navigation ────────────────────────

    def switch_view(self, view_name):
        if view_name in VIEWS:
            self.current_view = view_name
            self.scroll_offset = 0
            self.last_action   = None

    def next_view(self):
        idx = VIEWS.index(self.current_view) if self.current_view in VIEWS else 0
        self.current_view = VIEWS[(idx + 1) % len(VIEWS)]

    def prev_view(self):
        idx = VIEWS.index(self.current_view) if self.current_view in VIEWS else 0
        self.current_view = VIEWS[(idx - 1) % len(VIEWS)]

    # ── Status bar ────────────────────────

    def render_status_bar(self):
        view_tabs = Text()
        for v in VIEWS:
            if v == self.current_view:
                view_tabs.append(f" [{v.upper()}] ", style="bold white on blue")
            else:
                view_tabs.append(f"  {v}  ", style=MUTED_COLOR)
        return view_tabs

    # ── Main run loop ─────────────────────

    def run(self):
        """Start the live dashboard with auto-refresh."""
        console.clear()
        scheduler.start()

        # Wait for first data
        time.sleep(0.5)

        hint = get_statusbar_hint()

        try:
            with Live(
                console=console,
                refresh_per_second=max(1, int(1 / REFRESH_INTERVAL)),
                screen=True,
            ) as live:
                while self.running:
                    snapshot = scheduler.get_snapshot()

                    # Build full layout
                    layout_table = Table.grid(padding=(0, 0))
                    layout_table.add_column()

                    # Tab bar
                    layout_table.add_row(self.render_status_bar())

                    # Main content
                    layout_table.add_row(self.render(snapshot))

                    # Status bar
                    layout_table.add_row(
                        make_status_bar(hint, format_timestamp())
                    )

                    live.update(layout_table)
                    time.sleep(REFRESH_INTERVAL)

        except KeyboardInterrupt:
            pass
        finally:
            scheduler.stop()
            console.clear()
            console.print("\n[bold cyan]Task Manager exited.[/bold cyan]\n")

    def handle_key(self, key):
        """Process a key press and update state."""
        from utils.keybinds import get_action_for_key
        action = get_action_for_key(key, {})

        if action == "quit":
            self.running = False
        elif action == "next_panel":
            self.next_view()
        elif action == "prev_panel":
            self.prev_view()
        elif action == "view_dashboard":
            self.switch_view("dashboard")
        elif action == "view_processes":
            self.switch_view("processes")
        elif action == "view_performance":
            self.switch_view("cpu")
        elif action == "view_network":
            self.switch_view("network")
        elif action == "view_disk":
            self.switch_view("disk")
        elif action == "view_optimizer":
            self.switch_view("optimizer")
        elif action == "show_alerts":
            self.switch_view("alerts")
        elif action == "sort_cpu":
            self.sort_by = "cpu"
        elif action == "sort_ram":
            self.sort_by = "ram"
        elif action == "sort_name":
            self.sort_by = "name"
        elif action == "sort_pid":
            self.sort_by = "pid"
        elif action == "kill_process":
            pid = render_kill_prompt(console, [])
            if pid:
                self.last_action = kill_by_pid(pid)
        elif action == "run_optimize":
            self.last_action = clear_ram_cache()
            self.switch_view("optimizer")


# ── Singleton ─────────────────────────────
dashboard = Dashboard()


# ── Quick test ───────────────────────────
if __name__ == "__main__":
    dashboard.run()
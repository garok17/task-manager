# ─────────────────────────────────────────
#  main.py — Terminal Task Manager
#  Entry Point
#
#  Run with:  python main.py
#  Quit with: q  or  Ctrl+C
# ─────────────────────────────────────────

import sys
import os
import time
import platform

from rich.console import Console
from rich.text    import Text
from rich.panel   import Panel
from rich.table   import Table
from rich.live    import Live
from rich.prompt  import Prompt

console = Console()


# ── Startup checks ────────────────────────

def check_python_version():
    """Ensure Python 3.8 or higher is being used."""
    if sys.version_info < (3, 8):
        console.print("[bold red]Error:[/bold red] Python 3.8 or higher is required.")
        console.print(f"  You are using Python {sys.version}")
        sys.exit(1)


def check_dependencies():
    """Check all required packages are installed."""
    missing = []
    packages = {
        "psutil": "psutil",
        "rich":   "rich",
    }
    for module, pip_name in packages.items():
        try:
            __import__(module)
        except ImportError:
            missing.append(pip_name)

    if missing:
        console.print("[bold red]Missing dependencies:[/bold red]")
        for pkg in missing:
            console.print(f"  • {pkg}")
        console.print("\nInstall them with:")
        console.print(f"  [bold cyan]pip install -r requirements.txt[/bold cyan]")
        sys.exit(1)


def check_platform():
    """Warn about any platform-specific limitations."""
    system = platform.system()
    warnings = []

    if system == "Windows":
        warnings.append("Temperature sensors may not be available on Windows.")
        warnings.append("Cache clearing is not supported on Windows.")
    elif system == "Darwin":
        warnings.append("Cache clearing is not supported on macOS.")

    return warnings, system


# ── Splash screen ─────────────────────────

def show_splash(system, warnings):
    """Show startup splash screen with system info."""
    console.clear()

    splash = Table.grid(padding=(0, 2))
    splash.add_column(justify="center")

    splash.add_row(Text(""))
    splash.add_row(Text(
        "  ████████╗ █████╗ ███████╗██╗  ██╗    ███╗   ███╗ ██████╗ ██████╗  ",
        style="bold cyan"
    ))
    splash.add_row(Text(
        "     ██╔══╝██╔══██╗██╔════╝██║ ██╔╝    ████╗ ████║██╔════╝ ██╔══██╗ ",
        style="bold cyan"
    ))
    splash.add_row(Text(
        "     ██║   ███████║███████╗█████╔╝     ██╔████╔██║██║  ███╗██████╔╝ ",
        style="bold cyan"
    ))
    splash.add_row(Text(
        "     ██║   ██╔══██║╚════██║██╔═██╗     ██║╚██╔╝██║██║   ██║██╔══██╗ ",
        style="cyan"
    ))
    splash.add_row(Text(
        "     ██║   ██║  ██║███████║██║  ██╗    ██║ ╚═╝ ██║╚██████╔╝██║  ██║ ",
        style="cyan"
    ))
    splash.add_row(Text(
        "     ╚═╝   ╚═╝  ╚═╝╚══════╝╚═╝  ╚═╝   ╚═╝     ╚═╝ ╚═════╝ ╚═╝  ╚═╝ ",
        style="cyan"
    ))
    splash.add_row(Text(""))
    splash.add_row(Text(
        "          Terminal Task Manager  —  Built with Python & Rich          ",
        style="bold white"
    ))
    splash.add_row(Text(""))

    # System info
    info_table = Table.grid(padding=(0, 3))
    info_table.add_column(justify="right", style="dim")
    info_table.add_column(style="bold white")

    info_table.add_row("OS",      f"{platform.system()} {platform.release()}")
    info_table.add_row("Python",  sys.version.split()[0])
    info_table.add_row("Machine", platform.machine())
    info_table.add_row("Node",    platform.node())

    splash.add_row(Panel(
        info_table,
        title="[bold cyan]System Info[/bold cyan]",
        border_style="blue",
        padding=(0, 4),
    ))
    splash.add_row(Text(""))

    # Warnings
    if warnings:
        for w in warnings:
            splash.add_row(Text(f"  ⚠  {w}", style="yellow"))
        splash.add_row(Text(""))

    # Controls hint
    hint = Text(justify="center")
    hint.append("  [1-6] Switch views  ", style="dim")
    hint.append("[Tab] Next panel  ",     style="dim")
    hint.append("[k] Kill process  ",     style="dim")
    hint.append("[q] Quit  ",             style="dim")
    hint.append("[h] Help",               style="dim")
    splash.add_row(hint)
    splash.add_row(Text(""))

    splash.add_row(Text(
        "  Starting in 2 seconds... (Press Enter to start immediately)",
        style="bold green"
    ))
    splash.add_row(Text(""))

    console.print(Panel(
        splash,
        border_style="cyan",
        padding=(1, 2),
    ))


# ── Keyboard input thread ─────────────────

def start_keyboard_listener(dashboard):
    """
    Start a background thread to listen for keypresses.
    Works cross-platform using 'pynput' if available,
    falls back to basic input loop.
    """
    try:
        from pynput import keyboard

        def on_press(key):
            try:
                k = key.char
            except AttributeError:
                k = str(key).replace("Key.", "")
            if k:
                dashboard.handle_key(k)

        listener = keyboard.Listener(on_press=on_press)
        listener.daemon = True
        listener.start()
        return listener

    except ImportError:
        # pynput not installed — keyboard input won't work in live mode
        # User can still quit with Ctrl+C
        return None


# ── Simple mode (no live keyboard) ───────

def run_simple_mode(dashboard):
    """
    Simple refresh loop without live keyboard input.
    User switches views by restarting with a flag.
    Press Ctrl+C to quit.
    """
    from core.scheduler import scheduler
    from utils.formatters import format_timestamp
    from utils.keybinds   import get_statusbar_hint

    scheduler.start()
    hint = get_statusbar_hint()

    console.print(
        "\n[bold yellow]Note:[/bold yellow] Install [cyan]pynput[/cyan] "
        "for keyboard navigation:  [bold]pip install pynput[/bold]\n"
    )
    console.print("[dim]Press Ctrl+C to quit.[/dim]\n")
    time.sleep(1)

    try:
        with Live(console=console, refresh_per_second=1, screen=True) as live:
            while dashboard.running:
                snapshot = scheduler.get_snapshot()

                layout = Table.grid(padding=(0, 0))
                layout.add_column()
                layout.add_row(dashboard.render_status_bar())
                layout.add_row(dashboard.render(snapshot))
                from ui.widgets import make_status_bar
                layout.add_row(make_status_bar(hint, format_timestamp()))

                live.update(layout)
                time.sleep(1.5)

    except KeyboardInterrupt:
        pass
    finally:
        scheduler.stop()
        console.clear()
        console.print("\n[bold cyan]Task Manager exited.[/bold cyan]\n")


# ── Main entry point ──────────────────────

def main():
    # Step 1 — pre-flight checks
    check_python_version()
    check_dependencies()
    warnings, system = check_platform()

    # Step 2 — show splash screen
    show_splash(system, warnings)

    # Step 3 — wait 2 seconds or for Enter
    try:
        import select
        # On Unix, wait for Enter with timeout
        if system != "Windows":
            ready, _, _ = select.select([sys.stdin], [], [], 2)
        else:
            time.sleep(2)
    except Exception:
        time.sleep(2)

    # Step 4 — import and launch dashboard
    try:
        from ui.dashboard import Dashboard
        dashboard = Dashboard()

        # Try to start with keyboard support
        listener = start_keyboard_listener(dashboard)

        if listener:
            # Full live mode with keyboard
            dashboard.run()
        else:
            # Fallback: simple auto-refresh mode
            run_simple_mode(dashboard)

    except ImportError as e:
        console.print(f"\n[bold red]Import error:[/bold red] {e}")
        console.print("Make sure all files are in the correct folders.")
        console.print("Run:  [bold cyan]pip install -r requirements.txt[/bold cyan]")
        sys.exit(1)

    except Exception as e:
        console.print(f"\n[bold red]Unexpected error:[/bold red] {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


# ── Run ───────────────────────────────────

if __name__ == "__main__":
    main()
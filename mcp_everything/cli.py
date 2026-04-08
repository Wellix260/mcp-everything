"""
mcp-everything CLI — setup wizard and server management.

Usage:
    mcp-everything setup     # interactive setup wizard
    mcp-everything list      # show available servers
    mcp-everything add <server>   # add a single server
    mcp-everything remove <server>  # remove a single server
    mcp-everything status    # show currently configured servers
"""

import click
from rich.console import Console
from rich.panel import Panel
from rich.table import Table
from rich.text import Text
from rich import box

from mcp_everything import __version__
from mcp_everything.config import (
    SERVERS,
    build_server_entry,
    get_claude_config_path,
    load_config,
    save_config,
)

console = Console()

BANNER = r"""
  _ __ ___   ___ _ __       _____   _____ _ __ _   _| |_| |__ (_)_ __   __ _
 | '_ ` _ \ / __| '_ \ ____/ _ \ \ / / _ \ '__| | | | __| '_ \| | '_ \ / _` |
 | | | | | | (__| |_) |___/  __/\ V /  __/ |  | |_| | |_| | | | | | | | (_| |
 |_| |_| |_|\___| .__/     \___| \_/ \___|_|   \__, |\__|_| |_|_|_| |_|\__, |
                |_|                              |___/                   |___/
"""


def _print_banner():
    console.print(f"[bold cyan]{BANNER}[/bold cyan]")
    console.print(f"[dim]v{__version__} — plug-and-play MCP servers for Claude[/dim]\n")


def _get_server_by_key(key: str) -> dict | None:
    return next((s for s in SERVERS if s["key"] == key), None)


def _collect_env(server: dict) -> dict[str, str]:
    """Prompt for API keys and return as env dict."""
    env: dict[str, str] = {}
    for var in server.get("env_vars", []):
        required = var.get("required", True)
        label = "[bold yellow]required[/bold yellow]" if required else "[dim]optional — skip to use without[/dim]"
        console.print(f"\n  {var['prompt']} ({label})")
        console.print(f"  [dim]{var['hint']}[/dim]")
        value = click.prompt("  Enter key", default="", show_default=False).strip()
        if value:
            env[var["name"]] = value
        elif required:
            console.print(f"  [yellow]⚠  Skipping {server['label']} (no API key provided)[/yellow]")
            return {}
    return env


@click.group()
def main():
    """mcp-everything — plug-and-play MCP servers for Claude Desktop."""
    pass


@main.command()
def setup():
    """Interactive setup wizard — configure MCP servers for Claude Desktop."""
    _print_banner()

    config_path = get_claude_config_path()
    if config_path is None:
        console.print("[red]❌ Could not detect your OS. Please run on macOS, Windows, or Linux.[/red]")
        raise SystemExit(1)

    console.print(f"[green]✓[/green] Found Claude Desktop config at:\n  [bold]{config_path}[/bold]\n")

    # Show server table
    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("#", style="dim", width=4)
    table.add_column("Server", style="bold")
    table.add_column("What it does")
    table.add_column("API key?", justify="center")

    for i, s in enumerate(SERVERS, 1):
        key_badge = "[yellow]🔑 Yes[/yellow]" if s["needs_key"] else "[green]✅ No[/green]"
        table.add_row(str(i), s["label"], s["description"], key_badge)

    console.print(table)
    console.print()

    # Choose servers
    console.print("[bold]Which servers do you want to enable?[/bold]")
    console.print("Enter numbers separated by commas, or [bold]'all'[/bold] for all, [bold]'free'[/bold] for no-API-key servers only.")
    console.print(f"[dim](e.g. 1,2,3 or all or free)[/dim]\n")

    choice = click.prompt("Your choice", default="free").strip().lower()

    if choice == "all":
        selected_indices = list(range(len(SERVERS)))
    elif choice == "free":
        selected_indices = [i for i, s in enumerate(SERVERS) if not s["needs_key"]]
    else:
        selected_indices = []
        for part in choice.split(","):
            part = part.strip()
            if part.isdigit():
                idx = int(part) - 1
                if 0 <= idx < len(SERVERS):
                    selected_indices.append(idx)
        if not selected_indices:
            console.print("[red]No valid servers selected. Exiting.[/red]")
            raise SystemExit(1)

    selected = [SERVERS[i] for i in selected_indices]
    console.print(f"\n[green]Selected {len(selected)} server(s):[/green] {', '.join(s['label'] for s in selected)}\n")

    # Collect keys and build config entries
    config = load_config(config_path)
    mcp_servers = config.setdefault("mcpServers", {})

    added = []
    for server in selected:
        console.rule(f"[bold cyan]{server['label']}[/bold cyan]")
        if server["needs_key"]:
            env = _collect_env(server)
            if not env and any(v["required"] for v in server["env_vars"]):
                continue
        else:
            env = {}

        mcp_servers[server["key"]] = build_server_entry(server["module"], env or None)
        added.append(server["label"])

    if not added:
        console.print("\n[yellow]No servers were added.[/yellow]")
        raise SystemExit(0)

    save_config(config_path, config)

    console.print()
    console.print(
        Panel(
            f"[green bold]✅ Done![/green bold] Added [bold]{len(added)}[/bold] MCP server(s):\n"
            + "\n".join(f"  • {name}" for name in added)
            + f"\n\n[dim]Config saved to {config_path}[/dim]\n\n"
            + "[bold]Restart Claude Desktop[/bold] for the changes to take effect.",
            title="[bold green]mcp-everything setup complete[/bold green]",
            border_style="green",
        )
    )


@main.command()
def list():
    """List all available MCP servers."""
    _print_banner()
    table = Table(box=box.ROUNDED, show_header=True, header_style="bold cyan")
    table.add_column("Server", style="bold")
    table.add_column("Key")
    table.add_column("Description")
    table.add_column("API Key Required", justify="center")
    table.add_column("Tools")

    tool_counts = {
        "hackernews": 4,
        "wikipedia": 4,
        "arxiv": 3,
        "weather": 2,
        "pokedex": 3,
        "reddit": 4,
        "github": 5,
        "news": 3,
    }

    for s in SERVERS:
        key_badge = "🔑 Yes" if s["needs_key"] else "✅ No"
        table.add_row(
            s["label"],
            s["key"],
            s["description"],
            key_badge,
            str(tool_counts.get(s["key"], "?")),
        )

    console.print(table)
    console.print(
        f"\n[dim]Run [bold]mcp-everything setup[/bold] to configure these servers in Claude Desktop.[/dim]"
    )


@main.command()
@click.argument("server_key")
def add(server_key: str):
    """Add a single MCP server to Claude Desktop config.

    SERVER_KEY: Server identifier (e.g. hackernews, wikipedia, github)
    """
    server = _get_server_by_key(server_key)
    if not server:
        keys = [s["key"] for s in SERVERS]
        console.print(f"[red]Unknown server '{server_key}'.[/red] Available: {', '.join(keys)}")
        raise SystemExit(1)

    config_path = get_claude_config_path()
    if config_path is None:
        console.print("[red]Could not detect OS / Claude config path.[/red]")
        raise SystemExit(1)

    console.print(f"\n[bold]Adding {server['label']}...[/bold]")
    env: dict[str, str] = {}
    if server["needs_key"]:
        env = _collect_env(server)
        if not env and any(v["required"] for v in server["env_vars"]):
            console.print("[red]Required API key missing. Aborting.[/red]")
            raise SystemExit(1)

    config = load_config(config_path)
    config.setdefault("mcpServers", {})[server["key"]] = build_server_entry(server["module"], env or None)
    save_config(config_path, config)
    console.print(f"[green]✅ {server['label']} added.[/green] Restart Claude Desktop to apply changes.")


@main.command()
@click.argument("server_key")
def remove(server_key: str):
    """Remove a single MCP server from Claude Desktop config.

    SERVER_KEY: Server identifier (e.g. hackernews, wikipedia)
    """
    config_path = get_claude_config_path()
    if config_path is None:
        console.print("[red]Could not detect OS / Claude config path.[/red]")
        raise SystemExit(1)

    config = load_config(config_path)
    mcp_servers = config.get("mcpServers", {})

    if server_key not in mcp_servers:
        console.print(f"[yellow]'{server_key}' is not in your Claude Desktop config.[/yellow]")
        raise SystemExit(0)

    del mcp_servers[server_key]
    save_config(config_path, config)
    console.print(f"[green]✅ '{server_key}' removed.[/green] Restart Claude Desktop to apply changes.")


@main.command()
def status():
    """Show which mcp-everything servers are currently configured in Claude Desktop."""
    config_path = get_claude_config_path()
    if config_path is None:
        console.print("[red]Could not detect OS / Claude config path.[/red]")
        raise SystemExit(1)

    config = load_config(config_path)
    mcp_servers = config.get("mcpServers", {})
    our_keys = {s["key"] for s in SERVERS}
    active = {k: v for k, v in mcp_servers.items() if k in our_keys}

    if not active:
        console.print("[yellow]No mcp-everything servers configured.[/yellow]")
        console.print("Run [bold]mcp-everything setup[/bold] to get started.")
        return

    table = Table(box=box.ROUNDED, header_style="bold cyan")
    table.add_column("Server", style="bold green")
    table.add_column("Status", justify="center")
    table.add_column("Has API key", justify="center")

    for key in active:
        server = _get_server_by_key(key)
        label = server["label"] if server else key
        has_env = bool(active[key].get("env"))
        table.add_row(label, "✅ Active", "Yes" if has_env else "No")

    console.print(table)
    console.print(f"\n[dim]Config: {config_path}[/dim]")


if __name__ == "__main__":
    main()

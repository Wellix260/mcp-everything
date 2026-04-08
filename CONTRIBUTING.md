# Contributing to mcp-everything

Thanks for wanting to contribute! Adding new servers is very welcome, and the bar is intentionally low.

## Adding a new server

1. Create `mcp_everything/servers/yourserver.py`
2. Use FastMCP — see any existing server as a template
3. Add an entry to `SERVERS` in `mcp_everything/config.py`
4. Add a row to the server table in `README.md`
5. Open a PR with a brief description of the server and its tools

### Guidelines for new servers
- **Free or freemium APIs preferred** — paid-only APIs have limited reach
- **Keep tools focused** — 2-5 tools per server is ideal
- **Docstrings are critical** — Claude reads your tool docstrings to decide when to use them; make them clear
- **Handle errors gracefully** — return a helpful string rather than raising exceptions where possible
- **No rate-limit abuse** — add `timeout=10` on all httpx calls, respect robots.txt

## Running locally

```bash
git clone https://github.com/yourusername/mcp-everything
cd mcp-everything
pip install -e ".[dev]"
```

Test a server directly:
```bash
python -m mcp_everything.servers.hackernews
```

## Code style

- Black-compatible formatting (88 char lines)
- Type hints everywhere
- Async functions for all I/O

# Changelog

All notable changes to mcp-everything are documented here.
Format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/).

---

## [0.4.0] — 2026-04-08

### Added
- **`mcp-everything serve`** — a full web dashboard at `localhost:7337` for managing servers, entering API keys, and running live tests. No terminal required.
- **`.env` file support** — API keys are now stored in `~/.mcp-everything/.env` instead of inside `claude_desktop_config.json`. Cleaner, more secure, easier to edit.
- **`mcp-everything export`** — export your enabled server configuration as a shareable JSON file (keys excluded).
- **`mcp-everything import <file>`** — import a configuration shared by someone else; prompts for any missing API keys.
- **GitHub Actions CI** — automated syntax and import checks on every push across Python 3.10, 3.11, and 3.12.

### Changed
- All API-key servers (GitHub, News, NASA, Movies, YouTube) now auto-load `~/.mcp-everything/.env` on startup, falling back to environment variables as before.

---

## [0.3.0] — 2026-04-08

### Added
- **`mcp-everything create <name>`** — scaffold a new custom MCP server from a template. Generates a ready-to-edit `.py` file and auto-registers it in Claude Desktop.
- **`mcp-everything doctor`** — full diagnostics: Python version, package installs, Claude Desktop config path, API key presence, and import checks for all 18 servers.
- **`mcp-everything update`** — check PyPI for a newer version and display the upgrade command.
- **`mcp-everything test [server]`** — fire a real live API call against one or all servers and display a pass/fail table with response times.

---

## [0.2.0] — 2026-04-08

### Added
- 10 new MCP servers, bringing the total to 18:
  - **Crypto** (CoinGecko) — live prices, trending coins, market caps. No API key.
  - **Countries** (REST Countries) — country info, region lists, side-by-side comparisons. No API key.
  - **Books** (Open Library) — book search, author lookup, ISBN details, trending. No API key.
  - **Recipes** (TheMealDB) — recipe search, random meals, browse by category. No API key.
  - **Dictionary** (Free Dictionary API) — word definitions, phonetics, synonyms, antonyms. No API key.
  - **Translate** (MyMemory) — translate text across 60+ languages. No API key.
  - **Public Holidays** (Nager.Date) — public holidays by country, next upcoming holiday. No API key.
  - **NASA** — Astronomy Picture of the Day, Near-Earth Objects, Mars rover photos. Free API key (or DEMO_KEY).
  - **Movies & TV** (TMDB) — search, trending, top rated. Free API key.
  - **YouTube** (YouTube Data API v3) — search videos, video stats, trending. Free API key.

---

## [0.1.0] — 2026-04-08

### Added
- Initial release with 8 MCP servers:
  - **Hacker News** — top stories, search, comments, Ask HN. No API key.
  - **Wikipedia** — search, summaries, random article, On This Day. No API key.
  - **ArXiv** — paper search, recent publications, paper lookup. No API key.
  - **Weather** (Open-Meteo) — current conditions and forecasts for any city. No API key.
  - **Pokédex** (PokéAPI) — Pokémon stats, moves, type matchups. No API key.
  - **Reddit** — hot/top posts, search, comment threads. No API key.
  - **GitHub** — repo search, issue listing, code search. Free token.
  - **News** (NewsAPI) — top headlines, article search, source listing. Free API key.
- Interactive `setup` wizard with server selection and auto-config of Claude Desktop.
- `list`, `add`, `remove`, `status` CLI commands.

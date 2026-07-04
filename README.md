# DevUtils — Data Tools Hub

A browser-based launcher that hosts developer utility tools. Each tool runs as its own web app;
the launcher starts and manages them on demand. No command line needed for day-to-day use.

## Quick Start

```bash
git clone https://github.com/raovkkappuser/devutils
cd devutils
python setup.py
```

That's it. The launcher opens at **http://localhost:5010** automatically.

## Tools

| # | Tool | Port | What it does |
|---|------|------|-------------|
| 0 | Launcher | 5010 | Central hub — starts and manages all tools |
| 1 | Git Manager | 5011 | Push, fetch, pull, commit, sync across all repos |

## Adding a new tool

1. Create `tool_name/` with the standard folder structure (see `git_manager/` as reference)
2. Add an entry to `launcher/config/tool_registry.yml`
3. Add a service block to `docker-compose.yml`
4. Restart the launcher

## Project Structure

```
devutils/
  setup.py              ← one-command setup
  shared/               ← common library (db, webui, pdf)
  launcher/             ← central hub (port 5010)
  git_manager/          ← git operations tool (port 5011)
  docker/               ← shared Dockerfile
  docker-compose.yml
  logs/                 ← per-run audit log
```

## Requirements

- Python 3.11+
- Git (for Git Manager)

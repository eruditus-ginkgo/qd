# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

QD (Qiandao) is an HTTP request timed task automation framework built on Tornado Server with a HAR Editor frontend. Users create HTTP request templates from HAR captures, then schedule them as recurring tasks. The system supports SQLite3 and MySQL databases, Redis for rate-limiting/caching, and push notifications (email, webhooks).

## Common Commands

### Running the server
```bash
python run.py              # Start web server + worker (default port 8923)
python run.py -p 8080      # Start on custom port
```

### Running a task manually via CLI
```bash
python qd.py tpl.har env.json           # Run template with env file
python qd.py tpl.har --key=value        # Run template with inline variables
```

### Running worker standalone
```bash
python worker.py           # Run task worker independently
```

### Testing and linting
```bash
uv run pytest tests/ -v          # Run all tests
uv run ruff check .              # Lint check
uv run ruff format --check .     # Format check
uv run ruff format .             # Auto-format
```

### Docker
```bash
docker-compose up -d       # Start with Redis (maps port 8923->80)
```

### Frontend assets
```bash
cd web && pnpm install && pnpm run build   # Build frontend (Grunt-based)
```

### Dependencies
```bash
uv sync                    # Install Python deps (Python 3.11+ required)
uv sync --all-extras       # Include dev dependencies (ruff, pytest, etc.)
uv lock                    # Regenerate lockfile after changing pyproject.toml
```

## Architecture

### Entry Points
- **`run.py`** — Main entry point. Initializes the DB, starts the Tornado HTTP server, and launches the task worker (Queue or Batch mode) in the same IOLoop.
- **`qd.py`** — CLI tool to run a single HAR template against an env. Can auto-start the server if not running.
- **`worker.py`** — Standalone worker process. `QueueWorker` (default) uses producer-consumer with asyncio queues; `BatchWorker` (legacy) scans all tasks each cycle.

### Configuration (`config.py`)
All settings are environment-variable driven with sensible defaults. Key patterns:
- `QD_*` prefix for framework settings (e.g., `QD_DEBUG`, `QD_EVIL`)
- `DB_TYPE` switches between `sqlite3` and `mysql`
- `REDISCLOUD_URL` / `JAWSDB_MARIA_URL` for service connection strings
- `WORKER_METHOD` selects `Queue` (recommended) or `Batch` worker mode
- A `local_config.py` file (gitignored) can override any setting via `from local_config import *`

### Web Layer (`web/`)
- **`web/app.py`** — Tornado `Application` subclass. Sets up Jinja2 templating, static files, and injects `db`, `config`, `version` into templates.
- **`web/handlers/`** — Each `.py` file exports a `handlers` list of `(pattern, handler_class)` tuples. Auto-discovered by `__init__.py` via `__import__`. Key handlers: `index`, `login`, `task`, `tpl`, `har`, `my`, `site`, `subscribe`, `push`.
- **`web/handlers/base.py`** — `BaseHandler` extends `tornado.web.RequestHandler`. Provides `self.db` access via `__getattr__` delegation to `self.application`. Uses Jinja2 for `render_string` instead of Tornado's default loader.
- **`web/tpl/`** — Jinja2 HTML templates. `base.html` is the layout.
- **`web/static/`** — Frontend assets (CSS, JS, CoffeeScript, HAR editor components).

### Database Layer (`db/`)
- **`db/__init__.py`** — `DB` class aggregates all model mixins: `User`, `Tpl`, `Task`, `Tasklog`, `PushRequest`, `RedisDB`, `Site`, `Pubtpl`, `Notepad`.
- **`db/basedb.py`** — `AlchemyMixin` provides SQLAlchemy async engine setup and shared session management. Uses SQLAlchemy 2.x with `DeclarativeBase` and asyncio extension.
- Each model file (e.g., `db/task.py`, `db/user.py`) is a mixin class with async CRUD methods that accept an optional `sql_session` parameter for transaction scoping.
- **`db/db_converter.py`** — Schema migration utility for data type conversions.

### Libraries (`libs/`)
- **`libs/fetcher.py`** — Core HTTP request executor. `Fetcher.do_fetch()` replays HAR templates with variable substitution, session management, and proxy support. Uses PyCurl when available, falls back to Tornado/requests.
- **`libs/funcs.py`** — `Cal` (cron/schedule calculator) and `Pusher` (notification dispatcher for email/webhook/etc).
- **`libs/mcrypto.py`** — AES encryption and PBKDF2 for user data at rest.
- **`libs/safe_eval.py`** — Sandboxed expression evaluation for template variables.
- **`libs/parse_url.py`** — URL parsing utility.

### Task Execution Flow
1. `QueueWorker.producer()` scans DB for due tasks → puts them in an asyncio queue
2. `QueueWorker.runner()` consumers pull tasks → call `BaseWorker.do(task)`
3. `do()` fetches the template, decrypts env, calls `Fetcher.do_fetch()`, encrypts results, updates DB, and triggers push notifications
4. Failed tasks retry with exponential backoff (configurable via `TASK_MAX_RETRY_COUNT`)

## Key Design Patterns

- **Transaction scoping**: DB methods accept `sql_session` to participate in larger transactions. Use `async with self.db.transaction() as sql_session:` to get a scoped session.
- **Encryption at rest**: User task environments and sessions are encrypted with AES before DB storage. `db.user.encrypt()`/`decrypt()` handle this transparently.
- **Handler auto-discovery**: Adding a new `.py` file to `web/handlers/` with a `handlers` list automatically registers routes.
- **Worker modes**: `Queue` mode (producer-consumer, default) vs `Batch` mode (legacy periodic full scan). Set via `WORKER_METHOD` env var.

## Language

Code comments and user-facing strings are primarily in Chinese (Simplified). The UI is fully localized in Chinese.

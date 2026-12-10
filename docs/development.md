# Development quickstart

Prerequisites: Python 3.12, Docker (only for full stack).

```powershell
cp .env.example .env
.venv\Scripts\python -m pip install -r requirements/development.txt
.venv\Scripts\python manage.py migrate
.venv\Scripts\python manage.py bootstrap_dev
.venv\Scripts\python manage.py ensure_admin
.venv\Scripts\python manage.py runserver
```

`bootstrap_dev` creates the unmanaged mail tables (`users`, `domains`, `mailboxes`,
`aliases`, `dkim_keys`, `dns_provider_config`) that `init-db.sh` owns in production.
`ensure_admin` creates the administrator from `DJANGO_SUPERUSER_EMAIL` and
`DJANGO_SUPERUSER_PASSWORD` on first run.

Open `http://127.0.0.1:8000/accounts/login/`.

Useful targets (`Makefile`):

| Command | What it does |
|---|---|
| `make migrate` / `make run` / `make shell` | Django basics |
| `.venv\Scripts\python -m pytest -q` | Full suite (uses `.venv`, not system python) |
| `make test TEST_ARGS="-k accounts"` | Filtered suite |
| `make coverage` | Coverage with a 70% gate (`fail_under` in `pyproject.toml`); term + html report |
| `make lint` / `make format-check` | `ruff check` / `ruff format --check` |
| `make lint-fix` / `make fmt` | Autofix |
| `make check` | Django system checks |
| `make provision DOMAIN=example.com` | Full production stack (needs `provisioning/.env`) |
| `make up` / `make ps` / `make logs` / `make health` | Compose lifecycle (needs `provisioning/.env`) |

Notes:

* Always use `.venv\Scripts\python` — system Python lacks `ninja` and fails
  collection with `ModuleNotFoundError: No module named 'ninja'`.
* `.env` is loaded automatically by `backend.config.settings.development`
  (real environment variables win, empty values count as unset), so
  `cp .env.example .env` is enough — no manual export needed. `DOMAIN` and
  `MAIL_DOMAIN` are interchangeable; `DOMAIN` wins when both are set.
* `USE_SQLITE=1` (default in `.env.example`) avoids Postgres/Redis locally.
* Windows: set `PYTHONUTF8=1` before running pytest. Without it, CSS tests fail
  because Python reads UTF-8 assets with the cp1252 locale encoding:
  `$env:PYTHONUTF8=1; .venv\Scripts\python -m pytest -q`.
* Windows: directory-sync and storage tests create symlinks. They need
  Developer Mode or an elevated shell; otherwise `os.symlink` fails with
  `WinError 1314` (environment, not product behavior).
* Windows: bash-backed provisioning/telemetry tests fail with
  `WinError 2` when `sh` is missing; they are skipped/failing for the same reason.
  Log-reading and vCard tests also assume POSIX newlines. Run the suite under
  WSL or Linux for a clean signal.
* Windows: `test_provisioning_contract.py:ShellSyntaxTests` skips without bash.
* Before committing: `ruff check backend`, `ruff format --check backend`,
  `pytest -q`.

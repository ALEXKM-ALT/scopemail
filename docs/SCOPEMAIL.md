# ScopeMail

ScopeMail is a self-hosted email platform: a single-VPS mail appliance for teams that
want their own domain, mailboxes and deliverability without handing mail to a hosted
provider.

- **Product name:** ScopeMail
- **Domain:** scopemail.com
- **Upstream:** [ifinsta/ifinmail](https://github.com/ifinsta/ifinmail)
- **Base snapshot:** `862ccc07ed3fb84138c1baef4a0c0ac7b6c01e5a`

## What is in this repository

| Path | Purpose |
| --- | --- |
| `backend/` | Django control plane: accounts, domains, mailboxes, aliases, DNS, API, telemetry |
| `frontend/` | Django templates, design-system CSS and vanilla JS for the admin console |
| `clients/` | Kotlin Multiplatform mobile/desktop clients |
| `provisioning/` | Docker Compose, Postfix, Dovecot, Rspamd, nginx, cloud-init and bootstrap |
| `modules/webmail/` | Vue 3 + Capacitor webmail client imported from the earlier ScopeMail prototype |
| `docs/` | Operator and developer documentation |

The mail data plane (SMTP/IMAP/LMTP, spam filtering, DKIM, TLS) is Postfix, Dovecot and
Rspamd. Django never stores message bodies; it provisions accounts and reads metadata
through the mail services.

## Branding policy

ScopeMail is a brand-level rename of the upstream product. To stay compatible with the
upstream release process and existing installations:

- User-facing strings, the console brand, the website and documentation say **ScopeMail**.
- Internal identifiers stay **ifinmail**: Python packages, environment variables, Docker
  service names, database tables, the `ifm_` API-key prefix, static file names and CSS
  class names (`ifinmail-*`).
- Do not mass-rename internal identifiers. A database or deployment migrated from
  upstream must keep working.

Brand values live in `branding_overrides.json` at the repository root and are loaded by
`backend/config/branding.py`. When `branding_overrides.json` is absent or a value is
empty, the defaults in `backend/config/branding.py` apply.

## Webmail module

`modules/webmail/` is a Vue 3 + Vite webmail client (Capacitor shell for mobile) imported
from the earlier ScopeMail prototype. Django serves the built SPA at `/webmail/` with a
JSON API under `/webmail/api/`; nginx serves the built assets from `/static/webmail/`.

- Mailbox users sign in with their `MailUser` account and a Django session cookie.
  Console staff accounts are refused and continue to use the admin console.
- The client calls `/webmail/api/auth/csrf` and sends `X-CSRFToken` on unsafe requests.
- `backend/apps/mail/services/webmail.py` adapts the existing IMAP reader and send
  service; message ids are opaque folder/UID values scoped to the signed-in mailbox.
- Connected accounts (Gmail, Outlook, iCloud, Yahoo and any IMAP/SMTP server) are stored
  per user in `ClientAccount` and cached headers in `ClientMessage`
  (`backend/apps/mail/services/client_mail.py`). Passwords and OAuth tokens are encrypted
  with `account_vault.py` and are never returned by the API.
- The inbox is unified by default (`All inboxes`) and can be switched to one account; the
  composer sends through the account picked in its From menu.
- Gmail/Outlook OAuth is optional: set `GMAIL_CLIENT_ID`, `GMAIL_CLIENT_SECRET`,
  `GMAIL_REDIRECT_URI` and the matching `OUTLOOK_*` values. Without them the client falls
  back to app passwords.
- Registration, password reset, vacation replies and forwarding are intentionally
  unavailable. They return 501 or are hidden in the UI.
- The prototype's service worker is disabled: its `/static/webmail/` scope cannot
  control pages served from `/webmail/`.

## Development

### Backend (Windows)

The upstream backend targets Django 5.2 and PostgreSQL. For local UI work SQLite is
sufficient.

```powershell
py -3.12 -m venv .venv --system-site-packages
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements\development.txt
Copy-Item .env.example .env
python manage.py migrate
python manage.py bootstrap_dev
python manage.py ensure_admin
python manage.py runserver
```

Set `USE_SQLITE=1` in `.env` for the SQLite path. `bootstrap_dev` creates the unmanaged
mail tables that `provisioning/docker/init-db.sh` owns in production, and `ensure_admin`
creates the first administrator from `DJANGO_SUPERUSER_EMAIL`/`_PASSWORD`. Production uses
PostgreSQL 16 and the Docker Compose stack in `provisioning/`.

### Webmail

```powershell
cd modules\webmail
npm.cmd install
npm.cmd run dev
```

Vite serves <http://localhost:5174> and proxies `/webmail/api` to
`http://127.0.0.1:8000`. The production build writes to
`frontend/static/webmail/`; Django serves the SPA shell from `/webmail/` and
`collectstatic` copies the assets for nginx.

## Roadmap

1. **Branded unified repo + dev setup** (current): ScopeMail branding, docs, webmail
   module, reproducible local backend.
2. **Webmail integration** (done): Django-served SPA, session API, message
   list/read/send, connected accounts, settings and CSRF handling.
3. **Deployment**: ScopeMail-specific installer defaults, domain presets, backup policy.
4. **Operations**: monitoring, upgrade path from upstream ifinmail, security review of
   imported modules.
5. **Commercial layer** (deferred): billing, M-Pesa and multi-tenancy from the prototype,
   only after the single-tenant appliance is stable.

## Compatibility and security

- The upstream security model is the source of truth: no message bodies in Django, no
  secrets in templates, all media through `backend/apps/core/storage`, all URLs via
  `{% url %}`/`reverse()`.
- Imported prototype code is treated as untrusted until reviewed. Known findings are in
  the prototype repository's `docs/AUDIT_REPORT.md`.
- The mail gateway was ported with verified TLS, encrypted credentials, signed OAuth
  state, per-user scoping and loopback/metadata host blocking.
- Billing, multi-tenancy and JWT authentication are deliberately not merged into the
  critical path yet.

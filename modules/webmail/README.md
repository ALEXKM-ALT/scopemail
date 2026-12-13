# ScopeMail Webmail

Vue 3 + Vite webmail client, with a Capacitor shell for Android. The Django app serves
the production build at `/webmail/` and exposes its JSON API under `/webmail/api/`.

**Status:** integrated with the Django session backend.

## Run

```powershell
npm.cmd install
npm.cmd run dev
```

Vite serves on <http://localhost:5174> and proxies `/webmail/api` to
`http://127.0.0.1:8000`.

```powershell
npm.cmd run build
```

The build goes to `frontend/static/webmail/` and is served from
`/static/webmail/`. Django serves the SPA shell from `/webmail/`; run
`manage.py collectstatic` when deploying.

## Authentication and API

- Login uses `POST /webmail/api/auth/login` and a Django session cookie.
- The client stores the marker token `session`, not a JWT.
- Unsafe requests first fetch `/webmail/api/auth/csrf` and send `X-CSRFToken`.
- A 401 clears the local session and returns to `/webmail/login`.
- Mailbox users are ordinary `MailUser` logins with a matching `Mailbox` row.
  Console staff accounts are refused; they sign in at the admin console.

Implemented API areas:

| Area | Endpoints |
| --- | --- |
| Session | `/auth/csrf`, `/auth/login`, `/auth/logout`, `/account/me` |
| Mailbox | `/mail-gateway/accounts`, `/providers`, `/accounts/{id}/folders`, `/messages`, `/send` |
| Messages | `/mail-gateway/messages/{id}` (GET/DELETE), `/attachments/{name}`, `/read`, `/star`, `/archive` |
| Settings | `/account/change-password`, `/account/sessions` |

Message ids are opaque base64url values containing the folder and IMAP UID. They are
resolved only against the signed-in user's mailbox.

## Limitations

- One server-managed mailbox per login; adding external IMAP accounts is disabled.
- Server-side vacation replies and forwarding return 501 and are hidden in Settings.
- Registration, password reset and JWT refresh are not part of this integration.
- Sent messages are relayed by the existing send service; a Sent-folder copy is not
  stored by the webmail layer.
- The prototype service worker is disabled because its scope cannot cover `/webmail/`
  from `/static/webmail/`.

## Branding

User-visible strings say ScopeMail. Internal `scopemail_*` storage keys, Python packages
and the Android application id `com.scopemail.mail` stay unchanged.

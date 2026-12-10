# ScopeMail — One-Product Merge Plan

| Field | Value |
|---|---|
| Status | Draft for approval |
| Date | 2026-11-18 |
| Canonical base | `C:\Users\karim\Desktop\scopemail` (ScopeMail v0.0.75 / ifinmail snapshot `862ccc0`) |
| Secondary sources | `C:\Users\karim\Desktop\ifinmail` (upstream baseline), `C:\Users\karim\Desktop\ifinmail alex` (v0.1.0 commercial/developer build) |
| Target | One product: ScopeMail — independent email provider for personal users, businesses and developers |

---

## 1. Product decisions locked

These come from the approved ScopeMail direction and are treated as requirements for the merge.

1. **Independent email provider**, not a client for Gmail/Outlook. ScopeMail owns the mail infrastructure: SMTP, IMAP, POP3, spam filtering, TLS, DNS, DKIM.
2. **Three revenue divisions sharing one infrastructure:**
   - **Personal** — `@scopemail.com` accounts, webmail and mobile apps.
   - **Business** — companies buy packages by number of users and storage per user; custom domains; a company administration dashboard.
   - **Developers** — projects, API credentials, OTP API, transactional API, bulk email API, templates, delivery reports, usage and billing.
3. **Custom domains** for businesses, **`@scopemail.com`** for personal accounts (both supported).
4. **Developer anti-abuse / non-predictability:** cryptographically random credentials, public/secret separation, non-sequential IDs, short-lived hashed OTPs, rate limits, key rotation/revocation, webhook signing, encrypted secrets, idempotency, audit logs, allowed IPs/domains, approval states and suppression.
5. **Four interfaces:** Personal inbox, Business dashboard, Developer dashboard, Super Admin dashboard.
6. **Design direction:** modern, adaptive (desktop → mobile), multilingual including RTL, accessible, “powerful underneath, simple on the surface”.
7. **Platforms:** Web, Android, iOS, desktop, developer API platform. ScopeMail already has a Kotlin Multiplatform client covering these targets.
8. **Storage packages:** packages sized by users and GB per user; plan limits must be enforced by mailbox quotas, not just displayed.
9. **Stack stays Django.** The earlier ChatGPT/NestJS suggestion is not adopted: the existing Django control plane, Postfix/Dovecot/Rspamd data plane, Vue webmail and KMP clients are already built and tested. Rewriting to NestJS would restart the product.

---

## 2. Source analysis

### 2.1 What each folder is

| Folder | Identity | State | Role in merge |
|---|---|---|---|
| `scopemail` | ScopeMail rebrand of ifinmail | Most advanced: v0.0.75, 1,293 files, 125 Python test files, webmail Vue, KMP clients, plugins, full mail stack, `/api/v1` | **Canonical base** |
| `ifinmail` | Upstream ifinmail | v0.0.75, no webmail module, 123 test files | Reference only; already superseded by scopemail |
| `ifinmail alex` | IFINMAIL “Alex” build | v0.1.0, 1,331 files, different, simpler architecture; strong commercial layer; business/attachment report artifacts | **Source of missing features** |

### 2.2 What `ifinmail alex` uniquely provides

| Area | Files | Why it matters |
|---|---|---|
| Organizations / tenancy | `backend/apps/core/accounts/models.py` (`Organization`, `OrganizationMember`), `backend/apps/core/organizations/` | Business customers, roles, invitations, contacts, portal isolation |
| Billing | `backend/apps/billing/` (`Plan`, `Subscription`, `Invoice`, `Transaction`, `UsageRecord`, M-Pesa service) | Packages, invoices, M-Pesa payments, usage metering |
| OTP | `backend/apps/core/accounts/otp_service.py`, `otp_api.py`, `models.py` (`OTP`) | Developer OTP product and personal account verification |
| Developer API governance | `backend/apps/comms/models.py` (`APIClient`), `comms/api.py`, `comms/middleware.py` | Project/client approval, service flags, per-service rate limits, allowed IPs/domains, request logs, usage |
| Client portal analytics | `backend/apps/core/organizations/portal_api.py` | Per-customer usage, delivery and key summaries |
| Rust accelerator | `rust/ifinmail-core`, `rust/ifinmail-py`, `backend/rust_core`, `backend/apps/admin_orchestrator/rust_core.py` | Fast MIME parsing and trust-level send policy with Python fallback |
| Product/business docs | `docs/Business_Plan.md`, `IFINMAIL_Framework_Documentation.md`, `IFINMAIL_Cohort15/` | Packaging/pricing and positioning input |

### 2.3 What has already been merged into `scopemail`

- `modules/webmail/src/views/` contains the same feature set as `ifinmail alex/mail-app/src/views/` (Splash, Onboarding, Login, Register, Forgot, ResetPassword, Inbox, Compose, Folders, Starred, MessageDetail, Accounts, AddAccount, OAuthCallback, Settings). Files differ, but the UX has already been combined.
- `backend/apps/mail/webmail_urls.py` already exposes the client-mail gateway under `/webmail/api/mail-gateway/*` with connected external accounts (`ClientAccount`, `ClientMessage`, `client_mail.py`).
- ScopeMail already has developer API tokens (`APIToken`), scopes, sandbox keys, webhooks, approvals, suppressions, campaigns, audiences, templates and delivery tracking. The merge must **extend** these, not duplicate them.

### 2.4 What must NOT be ported

| Do not port | Reason |
|---|---|
| `ifinmail alex/client-backend/main.py` | Prototype: in-memory `fake_tokens`, global IMAP objects, `localhost:993/587`; not production-safe. Its endpoints are already superseded by `/webmail/api/*`. |
| `ifinmail alex/client/` Vite app | Duplicate of ScopeMail's webmail; no new capability. |
| `ifinmail alex` Django `User`, JWT auth, managed `users` table | Conflicts with ScopeMail's unmanaged Dovecot-compatible `users` table and `MailUser`; merging would break mail login. |
| `ifinmail alex` `admin_orchestrator`, webhooks, campaigns, suppression, templates | ScopeMail has equivalent, more complete implementations. |
| `ifinmail alex` `mail_gateway` tables/routes | Duplicate of ScopeMail's `ClientAccount`/`ClientMessage` and webmail gateway. |
| Prebuilt `backend/rust_core/ifinmail_py.cpython-313-x86_64-linux-gnu.so` | Built for Python 3.13 / Linux; the Windows dev environment is Python 3.12 and production builds need per-platform wheels. Port source + build pipeline, not this binary. |
| `ifinmail alex` `.doc`, `.pdf`, images, `.db`, `__pycache__`, report generators | Project/attachment artifacts, not product code. |

---

## 3. Target architecture

```
ScopeMail
├── Control plane (Django 5.2, Python 3.12)
│   ├── backend/apps/accounts        identity, console auth, MFA, API tokens
│   ├── backend/apps/organizations   NEW: tenants, members, invites, contacts
│   ├── backend/apps/billing         NEW: plans, subscriptions, invoices, M-Pesa, usage
│   ├── backend/apps/developer       NEW: projects/API clients, request logs, OTP governance
│   ├── backend/apps/domains         domains, DKIM, verification
│   ├── backend/apps/mail            mailboxes, aliases, sending, marketing, webmail API
│   ├── backend/apps/dns             authoritative DNS/DNSSEC/providers
│   └── backend/apps/core            platform, plugins, storage, telemetry, assistant
├── Data plane
│   ├── Postfix (25/465/587)   Dovecot (143/993/110/995 + LMTP)
│   ├── Rspamd (spam, DKIM, SPF/DMARC/ARC)
│   └── Knot DNS (optional), Radicale (optional), nginx, certbot, firewall
├── Storage
│   └── PostgreSQL 16 (control/metadata) + Redis 7 (queues/cache) + object storage plugin
├── Clients
│   ├── modules/webmail             Vue 3 SPA at /webmail/
│   ├── clients/android             Kotlin Multiplatform: Android/iOS/desktop/web
│   └── optional Capacitor shell    from mail-app as PWA/store wrapper
└── Public API
    └── /api/v1 (Django Ninja) behind api.scopemail.com gateway
```

### URL surface plan

| Surface | URL | Auth | Audience |
|---|---|---|---|
| Personal webmail | `/webmail/` | Django session | Personal users; business members |
| Business dashboard | `/business/` | Session + org role | Company owners/admins |
| Developer dashboard | `/developers/` | Session | Developer customers |
| Super Admin console | `/accounts/` | Session + staff/RBAC + MFA | ScopeMail ops |
| Public API | `/api/v1/` (canonical), `api.scopemail.com/v1/` (gateway) | API key / public where stated | Integrations |
| OpenAPI | `/api/v1/openapi.json` | Public | Developers |

Business and developer dashboards start as role-gated Django sections using the existing design system. Extracting them into separate Vue apps is deferred until the flows stabilize.

---

## 4. Naming, branding, compatibility

- User-facing name everywhere: **ScopeMail**; domain `scopemail.com`; default sending identity `noreply@scopemail.com`.
- Keep internal identifiers (`ifinmail` packages, `ifm_`/`ifs_` credential prefixes, `ifinmail-*` CSS, database names) unchanged during the merge. Renaming them adds risk without user-visible benefit and breaks existing tokens/backups.
- New code uses `ScopeMail` in docs/UI and neutral module names (`organizations`, `billing`, `developer`). Avoid introducing new `ifinmail` names.
- `branding_overrides.json` remains the brand source. Plan limits/pricing are data, never hard-coded in templates.
- API versioning follows `backend/config/api_versions.py`: add endpoints to v1 only; breaking changes go to v2.

---

## 5. Data model and migration strategy

### 5.1 Constraints of the existing schema

- `users`, `domains`, `mailboxes`, `aliases`, `dkim_keys`, `dns_provider_config` are **unmanaged** Django models created by `provisioning/docker/init-db.sh`.
- `users` is shared with Dovecot; `mailboxes.quota_bytes` is enforced by Dovecot.
- Core tables must not be renamed. New features should prefer **new managed tables** with FKs to the unmanaged tables' UUIDs.

### 5.2 New managed tables

#### Organizations (`backend/apps/organizations`)

| Model | Key fields | Notes |
|---|---|---|
| `Organization` | `id UUID`, `name`, `slug unique`, `owner FK MailUser`, `status` (`pending/approved/suspended/rejected`), `mailing_list_email`, `created_at`, `updated_at` | Port from alex; add `billing_currency`. Do not add a duplicate `plan` string; plans are derived from subscriptions. |
| `OrganizationMember` | `organization`, `user`, `role` (`owner/admin/member`), `first_name`, `last_name`, unique `(organization,user)` | Port |
| `OrganizationInvite` | `organization`, `email`, `token`, `role`, `accepted`, `expires_at` | Port; store token hash, never plaintext |
| `OrgContact` | `organization`, `email`, `name`, `created_by` | Port |
| `OrganizationDomain` | `organization`, `domain_id UUID unique`, `ownership_verified_at`, `created_at` | NEW mapping table; avoids altering unmanaged `domains` |
| `MailboxAssignment` | `mailbox_id UUID unique`, `organization` (null), `user` (null), `assigned_at` | NEW; reconciles a mailbox to a user/org without altering `mailboxes` |
| `AccountProfile` | `user OneToOne`, `is_verified`, `verified_at`, `trust_level`, `plan FK billing.Plan null`, `storage_override_bytes`, `terms_accepted_at`, `signup_source` | NEW; extends unmanaged `MailUser` (do not ALTER `users` for these) |

Rules:
- A mailbox may belong to a personal user or an organization (exactly one via `MailboxAssignment`).
- A domain may be platform-owned (`scopemail.com`) or organization-owned (exactly one `OrganizationDomain`).
- Every tenant query filters through `OrganizationMember`; super admin is the only global path.
- Deleting an organization suspends its mailboxes and domains; it does not silently delete mail data. Add a retention/purge workflow.

#### Billing (`backend/apps/billing`)

Port alex models with these changes:

| Model | Changes for ScopeMail |
|---|---|
| `Plan` | Add `kind` (`mail`/`developer`), `storage_per_user_gb` (keep bytes internally), `max_users`, `max_domains`, `max_mailboxes`, `price_kes`, `billing_period` (`monthly/annual`), `trial_days`, `is_public`, `sort_order`. Keep a `limits JSON` extension for future plan knobs. |
| `Subscription` | `organization` nullable, `user` nullable (exactly one), `plan`, `status`, `current_period_start/end`, `trial_end`, `canceled_at`; add `seats` and `storage_gb` for negotiated enterprise plans. |
| `Invoice` | Keep; add `currency`, `line_items JSON`, `pdf_url`, `paid_at`, `mpesa_receipt`, `due_date`, `status`. |
| `Transaction` | Keep; M-Pesa STK state machine; idempotent `checkout_request_id`. |
| `UsageRecord` | Keep `transactional/bulk/otp`, plus `api_requests`; partition-friendly indexes on `(period, kind)`. Add a unique constraint to make `get_or_create` race-safe. |
| `PaymentEvent` | NEW: raw provider callback payload, signature/verification result, processed state, audit. |
| `CreditLedger` | NEW if developer prepaid credits are chosen; otherwise omit. |

#### Developer (`backend/apps/developer`)

Do not copy alex's `APIKey`; adapt ScopeMail's existing `APIToken`.

| Model | Key fields | Notes |
|---|---|---|
| `Project` (ported `APIClient`) | `id UUID`, `organization FK`, `owner FK MailUser`, `name`, `environment`, `status` (`pending/active/disabled/suspended`), `allow_transactional`, `allow_bulk`, `allow_otp`, `req_per_min`, `bulk_per_min`, `otp_per_min`, `allowed_ips JSON`, `allowed_domains JSON`, timestamps | Rename in UI to “Project”; internal table `developer_project` |
| `APIToken.project FK` | Add nullable FK to `Project`; keep prefix/hash, scopes, expiry, rotation, allowed networks/senders, rate limit, daily send limit, sandbox | Existing tokens remain valid; project is null for legacy keys |
| `ApiRequestLog` | `request_id`, `method`, `path`, `status`, `latency_ms`, `ip`, `project`, `token`, `user`, `created_at` | Port and feed from API middleware |
| `SendEvent` | `event`, `recipient`, `sender`, `campaign`, `project`, `meta`, `created_at` | Use ScopeMail delivery events where possible; add unified developer view |
| `IdempotencyKey` | `project`, `key`, `request_hash`, `response_status`, `response_body`, `expires_at` | NEW; prevents duplicate OTP/bulk sends |
| `OTPChallenge` (in accounts or developer) | `id`, `email`, `purpose`, `code_hash`, `expires_at`, `used`, `attempts`, `requested_ip`, `project`, `created_at` | Port alex OTP, add project binding and per-IP controls |

#### Reuse, do not duplicate

| ScopeMail existing | Use for |
|---|---|
| `accounts.APIToken`, `accounts.Role`, permissions, MFA, audit chain | Authentication, RBAC, console security |
| `mail.Campaign`, `CampaignRecipient`, `CampaignLink`, `CampaignClick`, `Audience`, `Template`, `Suppression` | Bulk email; add `project_id`/`key_prefix` filters for developer scoping |
| `mail.WebhookEndpoint`, `WebhookDelivery` | Webhook API; developer projects create endpoints scoped to their key |
| `mail.SandboxMessage` | Developer sandbox |
| `mail.PendingMessage` | Human approval for risky sends |
| `core.telemetry`, `core.platform` audit | Metrics and audit |
| `ClientAccount`, `ClientMessage`, `client_mail.py` | Connected accounts / unified inbox |

### 5.3 Migration strategy

1. **Back up first:** database dump, `.env`, GPG backup key, `branding_overrides.json`.
2. Create new apps with normal Django migrations. They reference unmanaged models by UUID fields; Django supports FKs to unmanaged models as long as the table exists.
3. Add only additive, idempotent SQL to `provisioning/docker/init-db.sh` and `db-upgrade.sql` where strictly necessary:
   - indexes on new mapping columns;
   - no column drops, no type changes;
   - grants for the app role on new tables are automatic via default privileges.
4. Do not modify `users` for profile fields; use `AccountProfile`.
5. Backfill in a data migration or management command:
   - create `AccountProfile` for every existing `MailUser`;
   - create `MailboxAssignment` from `mailboxes` (unassigned until an operator maps them);
   - map each existing domain to an organization where applicable; leave `scopemail.com` platform-owned.
6. Add constraint tests: exactly one owner for subscription; unique mailbox assignment; unique active OTP per `(email,purpose)` is not enforceable cheaply — enforce in service.
7. Deploy order: migrate → create plans/seed data → enable features by flag → open signup.
8. Rollback: new tables are additive; disable routes/flags and roll back the app image. No core-table rollback needed.

---

## 6. Module port map

### 6.1 Organizations

| Source (`ifinmail alex`) | Destination (`scopemail`) | Action |
|---|---|---|
| `backend/apps/core/accounts/models.py` → `Organization`, `OrganizationMember` | `backend/apps/organizations/models.py` | Move, keep tables; remove duplicate `plan` string; add currency |
| `backend/apps/core/organizations/models.py` | `backend/apps/organizations/models.py` | Port invites/contacts; hash invite tokens |
| `backend/apps/core/organizations/api.py` | `backend/apps/organizations/api.py` + `viewsets/` | Rewrite auth to ScopeMail session/API scopes; enforce org roles |
| `backend/apps/core/organizations/portal_api.py` | `backend/apps/organizations/portal.py` | Scope all queries by membership; expose usage/delivery summaries |
| migrations `0001`–`0011` | New clean migrations | Do not copy migration history; generate fresh after models settle |

Acceptance:
- Org admin can create an org, invite a member, assign roles, add a custom domain, provision mailboxes and see only their own data.
- A member cannot read another org's domains, mailboxes, invoices or usage (tests).
- Suspending an org blocks provisioning and sending but preserves data.

### 6.2 Billing and packages

| Source | Destination | Action |
|---|---|---|
| `billing/models.py` | `backend/apps/billing/models.py` | Port with schema changes above |
| `billing/schemas.py` | `backend/apps/billing/serializers.py` | Pydantic/Ninja schemas |
| `billing/mpesa.py` | `backend/apps/billing/services/mpesa.py` | Port; add timeouts, retries, callback verification, idempotency |
| `billing/api.py` | `backend/apps/billing/api.py` + `viewsets/` | **Fix authorization**: every staff operation requires an explicit permission; plans must not be creatable by any authenticated user |
| `.env` keys | `.env.example` | `MPESA_CONSUMER_KEY/SECRET`, `MPESA_PASSKEY`, `MPESA_SHORTCODE`, `MPESA_ENVIRONMENT`, `MPESA_CALLBACK_URL` |
| Usage recording calls in comms/OTP | `billing/services/usage.py` | Call from ScopeMail send, campaign, OTP paths |

Plan enforcement:
- On subscription/seat change, set mailbox quota via `mail.services.mailboxes.set_quota` and `quota_bytes`.
- Provisioning checks: `max_users`, `max_domains`, `max_mailboxes`, `storage_per_user_gb`, `seats`.
- Over-quota behavior: warn at 80%/95%; at 100% Dovecot already rejects delivery/append; console shows upgrade CTA; 7-day grace after renewal failure.
- Shared storage pool is an enterprise option: add `Organization.storage_pool_bytes` and compute allocated vs used; default to per-user allocation.
- Invoice lifecycle: `draft → open → paid|void|uncollectible`; M-Pesa callback moves open → paid exactly once.

Acceptance:
- Creating users/domains/mailboxes beyond plan limits fails with a clear 402/403 and an audit entry.
- Paid M-Pesa callback marks the invoice paid once, records the receipt and extends the subscription.
- Duplicate/replayed callbacks do not double-credit.
- Staff-only plan management is enforced by tests.

### 6.3 OTP and developer platform

| Source | Destination | Action |
|---|---|---|
| `accounts/otp_service.py` | `backend/apps/accounts/services/otp_service.py` | Port hashing, CSPRNG, cooldown, attempt limit; add project/ip binding |
| `accounts/otp_api.py` | `backend/apps/developer/api/otp.py` and webmail auth endpoints | Split developer API from personal signup flows |
| `accounts/models.py` → `OTP` | `backend/apps/accounts/models/OTPChallenge` or developer model | Port; never store plaintext |
| `comms/models.py` → `APIClient` | `backend/apps/developer/models.Project` | Rename/adapt |
| `comms/api.py` control plane | `backend/apps/developer/viewsets/` | Rebuild on ScopeMail RBAC; remove staff-only assumptions from customer endpoints |
| `comms/services.py` | **Do not port** | ScopeMail `campaign_runner.py` already runs campaigns; instead wire project scoping into it |
| `comms/middleware.py` | `backend/apps/developer/middleware.py` | Adapt request logging + project attribution |
| `core/organizations/portal_api.py` usage/event summaries | Developer + business portal views | Reuse queries, tenant-scoped |
| `accounts/schema.py` OTP schemas | `backend/apps/developer/serializers.py` | Port OTP request/verify schemas |

Developer onboarding flow:
1. Create account (email OTP verified).
2. Create Project.
3. Verify sender domain (reuse `domains` verification + DKIM/SPF/DMARC).
4. Create API key with explicit scopes; secret shown once.
5. Test in sandbox (`SandboxMessage`); inspect logs.
6. Go live: status moves `pending → active` only after staff approval or an automated policy; sending limits apply.

Key scopes (align with existing ScopeMail scopes):
- `mail.send`, `mail.read` (existing)
- `marketing.send`, `marketing.manage`
- `otp.send`, `otp.verify`
- `usage.read`, `delivery.read`
- `webhooks.manage`
- `domains.manage` (business/developer self-service)

Acceptance:
- OTP send requires an active project with `allow_otp`; suspended/disabled/pending projects receive 403.
- OTP is unguessable, expires in 10 minutes, burns after 5 failed attempts, respects 60-second cooldown, and returns the same neutral response whether the email exists or not.
- Rate limits per project/key/IP are enforced and visible.
- Every OTP/bulk/transactional send produces a `UsageRecord` and a request log with a request ID.
- `Idempotency-Key` replay returns the original response and does not resend.

### 6.4 Personal self-service

ScopeMail currently has console login and a webmail SPA with registration routes redirected to `/login`. Add:

- `POST /webmail/api/auth/register` (or `/api/v1/signup`): username availability, password policy, OTP verification, terms acceptance, create `MailUser` + `Mailbox` under the `scopemail.com` domain + `AccountProfile` with the free plan.
- `POST /webmail/api/auth/otp/send` and `/verify` for signup and password reset.
- Password reset: single-use token, expiry, rate limited; revoke sessions on change.
- Username availability endpoint already exists (`accounts`), reuse it.
- Do not create a mailbox until OTP verification succeeds.
- Free plan defaults: configurable storage (default 1 GB), send limits, daily trust limits.
- Abuse controls: per-IP signup limits, disposable-domain checks, CAPTCHA or proof-of-work hook, new-account warm-up limits, suspension workflow.

Acceptance:
- A new user can register, verify OTP, land in the inbox and send/receive mail without staff involvement.
- Duplicate username/email attempts do not reveal whether an account exists.
- Reset tokens are single-use and expire; changing the password invalidates old sessions.
- New accounts cannot send bulk until manually or automatically promoted.

### 6.5 Client webmail / mail app

Already merged into `modules/webmail`; finish rather than replace:

- Enable `/register`, `/forgot`, `/reset-password` routes once backend exists.
- Keep `/webmail/api/mail-gateway/*` as the single client API; retire `client-backend`.
- Preserve connected accounts, OAuth callback, vacation/forwarding, drafts, offline handling.
- Add PWA install, push notifications (Web Push where supported), swipe actions, scheduled send, undo send, conversation grouping, labels, search filters and storage manager.
- Use the Capacitor shell from `mail-app` only if app-store packaging is needed; the KMP client remains the native path.
- Test on Android/iOS/desktop KMP clients against the same API contract; no separate backend.

Acceptance:
- Feature parity checklist in `docs/` passes on web and at least one native target.
- No credentials or tokens are stored in `localStorage` beyond the existing session design; connected-account secrets remain encrypted server-side.
- Offline drafts sync without duplicates.

### 6.6 Rust accelerator

- Copy `rust/ifinmail-core` and `rust/ifinmail-py` into `rust/` in ScopeMail.
- Expose a single optional adapter: `backend/apps/core/platform/rust_core.py` with pure-Python fallbacks.
- Use Rust only where profiling justifies it: MIME parsing for inbound/outbound and trust-level send policy checks.
- Build wheels per platform/Python version (`maturin build --release --compatibility linux`), publish to the image build; never commit the prebuilt `.so`.
- Feature flag `SCOPE_RUST_CORE=0|1`; startup logs whether the extension loaded.
- Tests run in both modes in CI.

Acceptance:
- With the extension absent, the application passes the full test suite and behaves identically.
- With the extension present, parsing results match the Python fallback on a fixture corpus.

### 6.7 UI surfaces

| Surface | Work | Notes |
|---|---|---|
| Personal | Finish webmail registration/reset/OTP, onboarding, storage manager, search, labels, scheduling, undo, dark mode, i18n/RTL | Vue app |
| Business | New templates under `frontend/templates/business/`: overview, employees, mailboxes, domains, storage, groups/aliases, security, activity, billing, settings | Modeled on alex `frontend/src/views` but rebuilt in ScopeMail design system |
| Developer | New templates under `frontend/templates/developer/`: overview, projects, keys, OTP, transactional, bulk, templates, sender domains, webhooks, delivery logs, usage/billing, docs | Reuse ScopeMail API-key and campaign screens where possible |
| Super Admin | Add sections to existing console: organizations, plans/subscriptions, payments, developer projects, platform usage, abuse | Existing `frontend/templates/admin/` design system |

Navigation and permissions:
- Business users see `/business/` only for orgs they belong to.
- Developer users see `/developers/` only for projects they own.
- Super admin roles can be scoped (finance, support, security, operations, auditor) rather than one all-powerful role.
- Do not show mailbox content to super admins by default; audited break-glass only.

### 6.8 Versioning and docs

- Add all crate/module changes to `CHANGELOG.md` under a new release (suggest `v0.1.0-scope` or next project version once agreed).
- Update `README.md`, `docs/SCOPEMAIL.md`, `docs/development.md`, `docs/environment.md`, and `.env.example`.
- Add developer docs: quickstart, OTP, transactional, bulk, webhooks, errors, rate limits, idempotency, sandbox.
- Keep the OpenAPI schema as the source of truth; generate examples (`examples/python`) for the new endpoints.

---

## 7. API surface

### 7.1 Existing endpoints to extend

- `/api/v1/messages` — transactional send; attach `project`, usage and idempotency.
- `/api/v1/campaigns`, `/audiences`, `/templates`, `/suppressions` — bulk/marketing; scope by project and plan.
- `/api/v1/webhooks` — allow project-scoped endpoints; sign with per-project secret.
- `/api/v1/api-keys` (rename in docs to API keys/tokens) — support project binding and rotation overlap.
- `/api/v1/approvals`, `/sandbox`, `/metrics` — keep.
- `/api/v1/domains` — allow business self-service within plan limits.

### 7.2 New endpoints

| Method | Path | Auth/scope | Purpose |
|---|---|---|---|
| GET | `/api/v1/plans` | Public | Public package catalogue |
| POST | `/api/v1/organizations` | Session/API `org.manage` | Create business |
| GET | `/api/v1/organizations` | Session | List my organizations |
| GET/PATCH | `/api/v1/organizations/{id}` | Org role | Read/update org |
| POST | `/api/v1/organizations/{id}/invites` | Org admin | Invite member |
| POST | `/api/v1/organizations/invites/accept` | Session | Accept invite |
| GET/POST | `/api/v1/organizations/{id}/members` | Org admin | List/add members |
| PATCH/DELETE | `/api/v1/organizations/{id}/members/{user_id}` | Org admin | Role/remove |
| GET/POST/DELETE | `/api/v1/organizations/{id}/contacts` | Org member | Contacts |
| GET/POST | `/api/v1/organizations/{id}/domains` | Org admin | Custom domains |
| GET/POST | `/api/v1/organizations/{id}/mailboxes` | Org admin | Provision mailboxes |
| GET | `/api/v1/organizations/{id}/usage` | Org admin | Storage/send usage |
| GET/POST | `/api/v1/billing/subscriptions` | Org/admin | Subscribe/list |
| POST | `/api/v1/billing/subscriptions/{id}/cancel` | Org admin | Cancel |
| GET | `/api/v1/billing/invoices` | Org admin | Invoices |
| POST | `/api/v1/billing/mpesa/stk-push` | Org admin | Start payment |
| POST | `/api/v1/billing/mpesa/callback` | Provider verification | Callback (idempotent) |
| GET | `/api/v1/billing/mpesa/status/{checkout_request_id}` | Org admin | Payment status |
| GET | `/api/v1/billing/usage` | Session | Current usage |
| GET/POST | `/api/v1/projects` | Developer | List/create project |
| GET/PATCH/DELETE | `/api/v1/projects/{id}` | Project owner | Manage |
| POST | `/api/v1/projects/{id}/keys` | Project owner | Create key (secret once) |
| DELETE | `/api/v1/projects/{id}/keys/{key_id}` | Project owner | Revoke |
| POST | `/api/v1/projects/{id}/keys/{key_id}/rotate` | Project owner | Rotate |
| GET | `/api/v1/projects/{id}/requests` | Project owner | API request log |
| GET | `/api/v1/projects/{id}/usage` | Project owner | Usage/credits |
| POST | `/api/v1/otp/send` | API key `otp.send` | Send OTP |
| POST | `/api/v1/otp/verify` | API key or public | Verify OTP |
| GET | `/api/v1/events` | API key `delivery.read` | Delivery events |
| POST | `/api/v1/signup` | Public + OTP | Personal signup (alternative to webmail route) |
| POST | `/api/v1/auth/password-reset` | Public | Request reset |
| POST | `/api/v1/auth/password-reset/confirm` | Public | Complete reset |

### 7.3 API rules

- Credentials stay in the existing format: public `ifm_...`, secret `ifs_...`, Bearer `ifm.<prefix>.<secret>`; secrets stored hashed, shown once, revocable/rotatable with overlap.
- Every write endpoint accepts `Idempotency-Key`; replays return the stored response.
- Every response carries `X-Request-Id`; errors use a stable problem format with a machine code and request ID.
- Rate limit headers on all authenticated endpoints.
- Public endpoints return neutral messages to prevent account/key enumeration.
- Pagination is cursor-based on logs/events and page-based on admin lists.
- OpenAPI documents scopes per operation and includes sandbox examples.

---

## 8. Security and anti-abuse requirements

This section turns the approved “must not be predictable” requirement into testable controls.

### 8.1 Credentials and identifiers

- CSPRNG for API secrets, OTP codes, invite tokens, reset tokens and webhook secrets.
- Non-sequential UUIDs for public identifiers; never expose database integer counters.
- Separate public key prefix and secret; store only hashes; constant-time comparison.
- Rotation with overlap, revocation timestamps and audit entries.
- Secrets encrypted at rest using the existing vault (`account_vault.py`); never returned by APIs.

### 8.2 OTP

- 6 digits from `secrets`, leading zeros preserved; 10-minute expiry; 5 attempts; 60-second cooldown.
- Only SHA-256 hashes stored; plaintext exists transiently for one email.
- Lookup by challenge, never by code; constant-time compare; burn on expiry/abuse.
- Rate limit per email, per IP, per project and globally; alert on spikes.
- Neutral responses on send/verify to avoid account enumeration.
- OTP emails use a dedicated verified sender/domain (SPF/DKIM/DMARC aligned) and never include marketing content.
- `Idempotency-Key` prevents duplicate sends; `purpose` binds the challenge to signup/reset/login.

### 8.3 Developer/API abuse controls

- Project approval and status state machine: `pending → active → disabled/suspended`.
- Service flags (`allow_transactional`, `allow_bulk`, `allow_otp`) plus per-service per-minute limits.
- Allowed IP CIDRs and sender domains per project.
- Per-key scopes, expiry, daily send limits, sandbox-only keys.
- Trust levels for new senders with warm-up limits; automatic suspension on bounce/complaint thresholds.
- Suppression list enforced on every send; one-click unsubscribe headers on bulk.
- API request logging with request IDs; anomaly detection feeding existing threat tooling.
- Webhook HMAC signing with timestamp and replay window; retries with backoff.

### 8.4 Billing and payments

- M-Pesa callback verification (source IP allowlist where available, payload validation, amount and account reference checks).
- Idempotent processing keyed by `CheckoutRequestID`/receipt; raw callback stored.
- No card data stored; only provider references.
- Invoice/plan changes audited; staff permissions separated (finance vs support).

### 8.5 Tenant isolation and privacy

- Every organization/developer query includes a membership/ownership filter; tests assert cross-tenant access returns 404, not 403, to avoid existence leaks.
- Super admin does not get mailbox-body access by default.
- Logs redact passwords, OTPs, API secrets, tokens and payment secrets.
- Data retention and deletion workflow for organizations and personal accounts; legal hold flag.

### 8.6 Platform hardening (already present, keep)

- CSP/HSTS, Axes lockout, MFA/passkeys, step-up confirmation, hash-chained audit trail, rate limiting, fail2ban, firewall agent, encrypted backups, restore tests.
- CI: `pip_audit`, `gitleaks`, `ruff`, `mypy`, `django check --deploy`, compose validation.

---

## 9. Package, quota and billing design

### 9.1 Package catalogue (initial defaults; prices/storage to be confirmed)

| Package | Users | Storage/user | Domains | Intended customer |
|---|---|---|---|---|
| Personal Free | 1 | 1 GB | `@scopemail.com` | Individuals |
| Personal Plus | 1 | configurable | `@scopemail.com` | Individuals |
| Business Starter | 5 | 5 GB | 1 custom domain | Small teams |
| Business | 20 | 15 GB | 3 domains | SMEs |
| Professional | 50 | 30 GB | 10 domains | Larger teams |
| Enterprise | Custom | Custom | Custom | Negotiated |

Developer plans are separate (`Plan.kind='developer'`) and priced by sends/OTP credits or monthly subscription; keep the billing engine generic enough for both.

### 9.2 Enforcement points

| Limit | Enforced in |
|---|---|
| Users/seats | Org membership create + mailbox provision |
| Domains | Domain create/verify |
| Mailboxes | Mailbox create |
| Storage per user | `mailboxes.quota_bytes` (Dovecot) + `set_quota` on plan change |
| Shared pool | Aggregated `quota_bytes` check before provisioning |
| Send volume/rate | API key/project limits + trust levels + campaign pacing |
| OTP volume | OTP project limits + cooldowns |
| API requests | Token/project rate limits + middleware |

### 9.3 Billing lifecycle

1. Signup → trial subscription (configurable days).
2. Active → invoice generated at period end (or prepaid).
3. Payment via M-Pesa STK push (Kenya) or manual staff mark-paid; provider callbacks are idempotent.
4. `past_due` → grace email → limited service after grace → suspend.
5. Cancel → service until period end, then downgrade to free or suspend.
6. Enterprise invoices support custom line items and purchase orders.

---

## 10. Delivery plan

### Milestone M0 — Safety and baseline (0.5–1 day)

- Snapshot/backup all three folders; record checksums.
- Initialise version control (or confirm existing remote) and a working branch.
- Run `make check`, `make test`, webmail `npm run build`; record baseline.
- Freeze feature work in the other two folders; mark them read-only references.
- Approve this plan and the open decisions in §12.

Exit: baseline green; backups verified; sources frozen.

### Milestone M1 — Organizations and tenancy (4–6 dev-days)

- New `organizations` app, models, migrations, services.
- Backfill profiles/assignments.
- Admin console: organizations list/detail, members, invites, domains, mailboxes, storage.
- Business dashboard read-only first, then write.
- Cross-tenant isolation tests.

Exit: create org → invite → provision mailbox → suspend; no cross-tenant leaks.

### Milestone M2 — Billing, packages, storage (5–7 dev-days)

- Port plans/subscriptions/invoices/transactions/usage.
- M-Pesa service + callback + status.
- Enforce plan limits and mailbox quotas; upgrade flow.
- Billing UI in business dashboard and super admin.
- Tests for callbacks, replay, limits, invoices.

Exit: a business can buy a package, get quotas applied, and be suspended/restored correctly.

### Milestone M3 — Developer platform (5–7 dev-days)

- Project model, keys scopes/rotation, approvals, allowed IPs/domains.
- OTP service + developer endpoints; personal OTP flows.
- Usage metering and request logs; usage dashboards.
- Sandbox + idempotency + rate limits.
- Developer docs and examples.

Exit: an external integration can send OTP and transactional mail, see delivery/usage, and be suspended for abuse.

### Milestone M4 — Personal + dashboards (4–6 dev-days)

- Enable webmail registration/reset/OTP; free plan provisioning.
- Username availability, terms, abuse checks.
- Business and developer dashboards complete.
- Scheduling/undo/labels/search/storage manager webmail features.
- i18n scaffolding (English first, RTL-ready).

Exit: personal signup works end-to-end; all four surfaces usable.

### Milestone M5 — Clients, Rust, polish (4–6 dev-days)

- Verify webmail and KMP client parity against the API.
- Add PWA/push/offline as scoped; optional Capacitor build.
- Rust adapter and per-platform build pipeline; dual-mode tests.
- Multilingual content, accessibility audit (WCAG 2.2 AA target).

Exit: web + one native target pass the feature checklist; Rust optional path green both ways.

### Milestone M6 — Hardening and pilot (3–5 dev-days)

- Threat model review, pen-test checklist, dependency audit, backup/restore drill.
- Load/soak test deliveries and API rate limits.
- Pilot with a small set of personal/business/developer accounts.
- Runbooks, support macros, status page, incident process.

Exit: pilot feedback triaged; release candidate approved.

---

## 11. Testing and CI

### 11.1 Ported and new tests

- Port alex tests selectively after adapting models/auth; do not copy tests that assert alex-specific JWTs or adapter behavior.
- New suites:
  - `organizations`: roles, invites, tenant isolation, suspension.
  - `billing`: plan limits, invoice state machine, M-Pesa replay/signature, proration basics.
  - `developer`: key scopes, project states, allowed IPs/domains, rate limits, idempotency.
  - `otp`: hashing, expiry, attempts, cooldown, enumeration resistance, per-project limits.
  - `signup`: availability, OTP gate, username/email conflicts, free-plan quota.
  - `webmail`: registration/reset/sessions, connected accounts, drafts, send.
  - `rust`: fallback parity fixtures.
- Maintain the existing 70% coverage gate; new apps must meet it.

### 11.2 CI gates

`make check` → `make lint` → `make typecheck` → `make test` → coverage → `pip_audit` → `gitleaks` → compose validation → webmail build.

Add a nightly job that runs the Rust-absent and Rust-present variants.

### 11.3 Manual acceptance scripts

- Personal: register → verify OTP → inbox → send → receive → reset password → enable MFA.
- Business: signup → package → domain verify → 5 mailboxes → quota hit → upgrade → invoice paid.
- Developer: project → domain → key → sandbox send → live OTP → bulk campaign → usage report → key rotation → abuse suspension.

---

## 12. Risks and open decisions

### 12.1 Risks

| Risk | Impact | Mitigation |
|---|---|---|
| Unmanaged core tables + new FKs | Migration failures in production | Additive managed tables/mapping tables; test on a restored database |
| Two API-key generations (`APIToken` vs alex `APIKey`) | Confusing auth bugs | One model (`APIToken`) + `Project` FK; migration command to convert if needed |
| Campaign duplication | Duplicate sends/metrics | Reuse ScopeMail `Campaign`; only add project scoping |
| OTP email deliverability | Codes land in spam | Dedicated sender domain, DMARC alignment, warm-up, monitoring |
| M-Pesa production credentials/regulatory | Payments blocked | Sandbox-first, callback verification, finance sign-off |
| Personal signup abuse | Spam accounts/reputation damage | Trust levels, CAPTCHA/PoW, per-IP limits, manual review queue |
| Message-body privacy vs admin | Trust/legal exposure | No body access by default; break-glass with audit |
| Rust binary/platform mismatch | Build failures | Source + maturin per platform; optional runtime |
| Scope creep (rewrite to NestJS/React Native) | Delay | Explicitly rejected; extend current stack |
| No git in current environment | No history/rollback | Install git or use GitHub Desktop before edits |

### 12.2 Decisions needed before M2

1. Final package prices, storage sizes, currency(ies) and free-tier storage.
2. Payment methods beyond M-Pesa (card/Stripe/PayPal) and invoicing/PO support.
3. Developer billing: subscription with included credits, pay-as-you-go, or both; overage pricing.
4. Whether `@scopemail.com` personal signup is open or invite-only at launch.
5. Business storage model default: per-user allocation vs shared pool (recommend per-user, support pool for enterprise).
6. Custom domains at launch or after pilot.
7. Launch countries/languages and data-residency obligations (Kenya DPA, GDPR if applicable).
8. Whether to publish the Android app via Play Store or keep OTA-only.
9. Whether to pursue a shared codebase for webmail on Capacitor or rely on KMP only.

### 12.3 Recommended defaults

- Start with per-user storage, monthly KES pricing, M-Pesa + manual staff payments.
- Open personal signup with email OTP, 1 GB free, aggressive new-account send limits.
- Developer: monthly plan with included sends plus overage; prepaid credits later.
- Keep internal names; rebrand UI only.

---

## 13. Source-to-destination checklist

### Backend

- [ ] Create `backend/apps/organizations/{apps.py,models.py,api.py,services/,viewsets/,serializers/,tests/}`
- [ ] Create `backend/apps/billing/{apps.py,models.py,api.py,services/mpesa.py,services/usage.py,viewsets/,serializers/,tests/}`
- [ ] Create `backend/apps/developer/{apps.py,models.py,api.py,middleware.py,services/,viewsets/,serializers/,tests/}`
- [ ] Add `OTPChallenge` + `otp_service` under accounts (or developer)
- [ ] Extend `APIToken` with `project` FK, revocation status and rotation audit
- [ ] Add `AccountProfile`, `OrganizationDomain`, `MailboxAssignment`
- [ ] Add `Project` scoping to campaigns, templates, audiences, suppressions, webhooks, sandbox
- [ ] Add usage recording to send/campaign/OTP paths
- [ ] Mount routers in `backend/apps/accounts/api.py` (business/org/billing/developer) and `backend/config/urls.py` (webmail/business/developer/auth pages)
- [ ] Add settings/env keys (`MPESA_*`, `COMMS_PUBLIC_BASE_URL`, `SCOPE_RUST_CORE`, signup flags)
- [ ] Add permissions/scopes for org, billing, developer operations
- [ ] Add management commands: seed plans, backfill profiles, convert legacy keys, nightly usage rollups

### Frontend

- [ ] `frontend/templates/business/` pages + nav + forms
- [ ] `frontend/templates/developer/` pages + nav + docs view
- [ ] `frontend/templates/admin/organizations.html`, `billing.html`, `developer_projects.html`, `usage.html`
- [ ] Update admin nav/partials and permission gating
- [ ] Enable webmail `/register`, `/forgot`, `/reset-password`; add storage manager, labels, schedule, undo, search
- [ ] Add i18n catalogue and RTL styles
- [ ] Web Push/PWA assets

### Ops and docs

- [ ] `.env.example` additions and `docs/environment.md`
- [ ] Docker compose: no new services required; keep Postgres/Redis/Celery
- [ ] `docs/SCOPEMAIL.md`, `README.md`, `CHANGELOG.md`
- [ ] Developer API docs + examples (`examples/python`)
- [ ] Backup/restore and DR runbook updates for new tables
- [ ] CI jobs for new tests and Rust dual-mode

---

## 14. Definition of done

The merge is complete when:

1. One repository (ScopeMail) contains the personal, business, developer and super-admin surfaces on one Django backend.
2. A personal user can self-register with OTP and use webmail and a native client.
3. A business can buy a package, bring a domain, provision users, and have limits enforced.
4. A developer can create a project, obtain scoped keys, send OTP/transactional/bulk mail, inspect delivery/usage, and be suspended for abuse.
5. Payments/invoices work (sandbox verified) with idempotent callbacks.
6. Cross-tenant isolation, OTP brute-force resistance, key non-predictability, quota enforcement and audit logging are covered by automated tests.
7. CI is green, backups/restore are verified, and the pilot acceptance scripts pass.
8. The other two folders are archived read-only and clearly marked as superseded sources.

---

## 15. Immediate next actions

1. Approve this plan and answer the decisions in §12.2 (at minimum package prices/storage and developer billing model).
2. Install/confirm `git`, initialise the canonical repository and commit the untouched baseline.
3. Create a pre-merge backup of `scopemail/db.sqlite3`, `.env`, `branding_overrides.json` and the three project folders.
4. Open M1 with the `organizations` app and tenant tests; do not touch billing/OTP until M1 exits green.
5. Port the alex modules file-by-file using the checklist in §13; adapt auth/permissions on every endpoint instead of copying decorators.
6. Keep `ifinmail` and `ifinmail alex` read-only from this point; all new work lands in `scopemail`.

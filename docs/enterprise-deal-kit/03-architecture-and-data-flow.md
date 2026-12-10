# 03 — Architecture and data flow

**Prepared for:** `[CUSTOMER]` · **Baseline:** release candidate `v0.1.0` (untagged) · **Date:** 2026-12-10

This document describes what runs, where data lives, which boundaries are crossed, and what fails
when a component fails. It is deliberately concrete: a security reviewer should be able to map every
claim to a container, a port or a directory.

---

## 1. One deployment, one organisation

ScopeMail is **single-tenant**. One Compose stack serves one organisation, one console and one set
of domains. There is no tenant ID, no cross-tenant query path and no shared database between
customers. A customer who needs separate security domains needs separate deployments.

The mail data plane is Postfix, Dovecot and Rspamd. Django is the control plane: it provisions
accounts and domains, reads metadata, serves the console/API and records audit events. **Django does
not store message bodies.** The console mounts the mail volume read-only on purpose, so deleting
mail remains a deliberate operator action.

---

## 2. Components

```
                         Internet
                            │
        ┌───────────────────┼────────────────────┐
        │                   │                    │
   25/465/587           80/443                53/tcp+udp
        │                   │                    │
   ┌────▼────┐         ┌────▼────┐          ┌────▼────┐
   │ Postfix │         │  Nginx  │          │   DNS   │  (Knot, when authoritative)
   └────┬────┘         └────┬────┘          └─────────┘
        │                   │
   ┌────▼────┐         ┌────▼─────────────────────────┐
   │ Rspamd  │         │ Django API / console / site  │
   └────┬────┘         └────┬───────────────┬─────────┘
        │                   │               │
   ┌────▼────┐         ┌────▼────┐     ┌────▼────┐
   │ Dovecot │         │PostgreSQL│    │  Redis  │
   └────┬────┘         └─────────┘     └─────────┘
        │
   ┌────▼──────────────┐        ┌──────────────────────┐
   │ Mail volume       │        │ Host agent / firewall│
   │ (Maildir, index)  │        │ entry-point rules    │
   └───────────────────┘        └──────────────────────┘

   Worker (Celery) ── Redis ── periodic mail/DNS/webhook/audit jobs
   Certbot ───────── ACME ──── TLS certificates
   Backup cron ───── pg_dump + volumes ── GPG ── local disk + off-site SSH
```

| Component | Role | Data it holds |
|---|---|---|
| Nginx | TLS termination, static assets, reverse proxy | Request logs; no mail |
| Django (`api`, `worker`) | Console, `/api/v1`, webmail API, provisioning, audit | Metadata only; no message bodies |
| PostgreSQL | Accounts, domains, mailboxes, aliases, tokens, settings, audit, campaign/audience metadata | Metadata |
| Redis | Cache, sessions, Celery broker, rate counters | Ephemeral; no mail bodies |
| Postfix | SMTP inbound/outbound, submission | Queue/spool (transient message bodies) |
| Dovecot | IMAP/POP, LMTP delivery, mail storage | Message bodies and attachments |
| Rspamd | Spam scoring, DKIM signing, rate limiting | Message stream; DKIM keys |
| Knot DNS | Authoritative DNS/DNSSEC | Zone data |
| Certbot | ACME certificates | TLS private keys |
| Backup scripts | Database dump, volumes, encryption, off-site copy | Encrypted backups |

---

## 3. Network exposure

| Port | Protocol | Purpose | Who should reach it |
|---|---|---|---|
| 25 | SMTP | Inbound mail from other mail servers | Internet |
| 465 | SMTPS | Submission over implicit TLS | Customer users |
| 587 | SMTP + STARTTLS | Submission | Customer users |
| 993 | IMAPS | Mailbox access | Customer users |
| 995 | POP3S | Mailbox access (if enabled) | Customer users |
| 110 / 143 | POP3 / IMAP | Legacy plaintext ports; authentication still requires TLS | Prefer closed |
| 80 | HTTP | ACME challenge and redirect to HTTPS | Internet |
| 443 | HTTPS | Console, webmail, public site, API | Internet / customer |
| 53 | DNS TCP/UDP | Authoritative DNS when the server runs it | Internet (if authoritative) |

The installer applies entry-point rules and System health reports drift. **Cloud security groups
are the customer's responsibility**; a permissive provider firewall can silently undo the host
rules. Review both.

Internal services (PostgreSQL, Redis, Rspamd, Django) are on the Docker network and are not
published to the host in a correct deployment.

---

## 4. Data inventory

| Data | Where | Protection | Retention |
|---|---|---|---|
| Message bodies and attachments | Mail volume (Maildir) | Host/volume encryption is the operator's responsibility; no application-level encryption | Customer-controlled; deleting a mailbox does **not** delete the mail files |
| Account and domain metadata | PostgreSQL | Database access controls; host encryption is the operator's responsibility | Life of the deployment |
| Console passwords | PostgreSQL | Salted Django password hashes | Life of the account |
| Mailbox passwords | PostgreSQL | SHA512-CRYPT hashes for Dovecot | Life of the account |
| TOTP secrets | PostgreSQL | Encrypted with a key derived from `SECRET_KEY` | Life of the account |
| Recovery codes | PostgreSQL | Hashes only, single use | Until regenerated |
| API tokens | PostgreSQL | SHA-256 hash; plaintext shown once | ≤ 90 days |
| DNS provider credentials | PostgreSQL | Encrypted with a key derived from `SECRET_KEY` | Until changed |
| OAuth tokens for connected accounts | PostgreSQL | Encrypted (`account_vault`) | Until disconnected |
| Model API key (optional assistant) | PostgreSQL | Encrypted | Until removed |
| DKIM private keys | PostgreSQL + `/etc/dkim` | **Plaintext by design** (accepted risk F8); file mode 0644 so Rspamd can read it | Life of the domain |
| TLS private keys | `certs` volume | File permissions; mounted read-only into the console | Auto-renewed |
| DNSSEC keys | `dns_data` volume | File permissions | Key rollover |
| `SECRET_KEY`, database/Redis passwords, backup passphrase | `provisioning/.env` | File mode 600, root | Until reprovisioned |
| Backup key | Host GPG keyring + escrowed copy | Passphrase-protected GPG key | Quarterly rotation |
| Audit events | PostgreSQL | Hash-chained; 365-day retention | 365 days (minimum 30) |
| Telemetry/errors | PostgreSQL | Application access controls | 30 days |
| Backups | Local disk + off-site SSH target | GPG-encrypted; off-site copy never leaves encrypted | 30 days |
| Container/mail logs | Host logging | Host permissions | Host configuration |
| Browser session | Cookie | `Secure`, `HttpOnly`, `SameSite=Lax` in production; 12 h absolute / 30 min idle | Session |
| Theme preference | Browser `localStorage` | Not sensitive | Until cleared |

**The two facts a reviewer will push on:** mail at rest is not application-encrypted, and DKIM
private keys are plaintext on the host. Both are documented accepted risks with reversal options in
`docs/secrets-map.md`. Do not describe the platform as "encrypted at rest" without the qualifier.

---

## 5. Data flows

### 5.1 Inbound mail

```
Sender MTA → Postfix :25 → Rspamd (spam, virus, policy) → Dovecot LMTP → Maildir
                                   │
                                   └── delivery events → PostgreSQL / audit / webhooks
```

- TLS is negotiated with the sending MTA; MTA-STS and TLS-RPT improve delivery security.
- Rejected mail never reaches the mailbox. Quarantine/junk behaviour is policy-driven.
- Django does not see the message body; it may read metadata and delivery events.

### 5.2 Outbound mail and submission

```
User/API → Postfix :587/:465 → Rspamd (DKIM, rate limit) → Internet
                │
Django API ─────┘  (provisions sender, enforces scopes, records audit)
```

- Submission requires TLS before authentication.
- Sender addresses are restricted to the authenticated login's own addresses.
- Default limits: 100 messages/hour per login, 40/hour per login and recipient domain; API daily
  caps; campaigns have separate pacing and bounce guards.

### 5.3 Console, public site and API

```
Browser → Nginx :443 → Django → PostgreSQL / Redis
                         │
                         └── host agent (firewall/entry points), mail services (provisioning)
```

- Console sessions are cookie-based with CSRF protection; API clients use bearer tokens.
- The public site reads templates and a small settings cache; only the download page reads the
  database for published Android builds.
- The assistant, when configured, calls the customer-chosen model host with the question and check
  results only — never message contents, passwords or keys.

### 5.4 Webmail and connected accounts

```
Browser → Nginx → Django webmail API → Dovecot IMAP
                                   └→ external IMAP/SMTP (Gmail, Outlook, …) when configured
```

- Connected-account credentials/tokens are encrypted at rest.
- Outbound connections block loopback and metadata endpoints.
- The prototype service worker is disabled; the SPA cannot control pages outside `/webmail/`.

### 5.5 Backups

```
Cron → pg_dump + mail/config volumes → tar → GPG encrypt → local disk
                                                     └→ SSH → off-site target → SHA-256 verify
```

- New installs enable `BACKUP_ENCRYPT=true`; verify on an existing install.
- The off-site script refuses plaintext and verifies the far-side hash.
- The backup key is exported and proven against the newest backup with `make backup-key`; the
  escrowed copy must not live on the same server.

### 5.6 Updates

```
make update → database snapshot → fetch release → migrate → restart → health check
                                                              └→ automatic rollback on failure
```

- A failed update rolls back automatically.
- New security defaults apply to new installs; an existing install gets a health warning and an
  explicit switch rather than a silent posture change.

---

## 6. Trust boundaries

| Boundary | Crossing | Control |
|---|---|---|
| Internet → edge | SMTP, HTTP, HTTPS, DNS | TLS, firewall/entry-point rules, rate limits, Rspamd |
| Edge → application | Nginx → Django | Internal Docker network; no direct database exposure |
| Application → data | Django → PostgreSQL/Redis | Credentials from `.env`; network isolation |
| Application → host | Console → host agent/firewall | Narrow agent surface; audited actions |
| Host → off-site | Backup script → SSH target | Key-based SSH; encrypted payload; hash verification |
| Console → model provider | Optional assistant | Customer-chosen host; no mail contents; daily token budget |
| Customer admin → server | SSH/console | Customer-controlled; MFA on the console; host SSH is outside ScopeMail's control |
| ScopeMail support → customer | Remote session, if granted | Written approval, least access, revoke after the session |

---

## 7. Failure modes and recovery

| Failure | Impact | Recovery | Measured? |
|---|---|---|---|
| Host loss | Everything on that host is unavailable | Rebuild from off-site backup + escrowed key per `docs/dr-runbook.md`; target ≤ 4 h | **No** |
| Database loss/corruption | Console/API unavailable; mail may continue briefly | Restore PostgreSQL from backup; target RPO ≤ 24 h | **No** |
| Mail volume loss | Mail history lost | Restore volume from backup | **No** |
| Certificate expiry | HTTPS/submission clients fail | ACME renewal; health warns at 30/7 days | Tooling yes; drill no |
| Queue growth | Delayed delivery | Monitor queue depth; drain/investigate | Alert thresholds documented |
| Redis loss | Sessions/cache/queues reset | Restart; sessions re-login; queued jobs re-run | Partial |
| Compromised console account | Attacker can administer mail | Revoke sessions, rotate tokens, reset MFA, audit export, rebuild if needed | Runbook only |
| Compromised host | Full mail/data compromise | Isolate, preserve evidence, rotate all secrets/DKIM selectors, rebuild | Runbook only |
| Lost backup key | Backups unreadable | Escrowed key is the recovery path; without it, data is lost | Key proof exists |
| DNS/provider outage | Mail delivery and ACME fail | Customer/provider action | Outside ScopeMail control |

**Honest statement:** the recovery path is designed and documented, but the rebuild drill has not
been executed. Until it is, RTO is a target, not a guarantee.

---

## 8. Scaling and availability

- **Vertical only.** A larger VPS (CPU, RAM, disk, IOPS) is the scaling lever.
- **No HA.** No active-active, no failover, no multi-region, no shared-nothing cluster.
- **Capacity is unmeasured.** `provisioning/scripts/capacity_probe.py` exists; it has not been run
  against a production-size staging host.
- **Practical guidance:** size for mailbox count, stored mail and peak concurrent console/IMAP
  users; keep free disk for the mail queue and backups; monitor queue depth and certificate expiry.

If a buyer requires 99.99% availability or an RTO under an hour, the honest answer is that this
architecture does not provide it.

---

## 9. Deployment topologies

| Topology | Description | Status |
|---|---|---|
| **A. Customer VPS** | One VPS in the customer's cloud account; DNS either authoritative on the server or at the customer's provider | Supported |
| **B. Assisted deployment** | Same as A, installed by ScopeMail under a fixed-fee service; access revoked at handover | Supported |
| **C. Managed dedicated** | ScopeMail operates a dedicated VPS for one customer | **Not offerable yet** — needs operations rota, DPA and insurance |
| **D. Air-gapped/on-prem** | Customer hardware, no public inbound port 25 | **Requires scoping** — the documented installer assumes a public VPS |

---

## 10. What a reviewer should verify on the live host

1. `docker compose ps` shows only the expected services; PostgreSQL/Redis are not published.
2. Cloud security group and host firewall agree with the port table.
3. `provisioning/.env` is mode 600 and `BACKUP_ENCRYPT=true`.
4. Off-site target is configured and the last copy's hash verifies.
5. `make backup-key` proof exists and the escrowed key is off the server.
6. System health is green for MFA, off-site backup, backup key, certificate and queue.
7. `manage.py verify_audit_chain` prints `Audit chain intact.`
8. A test mailbox sends and receives; DKIM/SPF/DMARC pass at a external checker.
9. The customer's own monitoring consumes `/api/metrics` or the health endpoint.
10. A restore has been performed on a scratch host, not just assumed.

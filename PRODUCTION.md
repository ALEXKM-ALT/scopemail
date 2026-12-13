# ScopeMail — Production Deployment Runbook

Turn the audited codebase into a live, production-grade mail server. The stack
(Django, Postfix, Dovecot, Rspamd, PostgreSQL, Redis, Celery, certbot, nginx,
firewall) is already written and containerized. This runbook covers the parts
code cannot do for you: the VPS, DNS, SMTP port 25, PTR/reverse DNS, TLS, and
the first paying customers.

## Phase 0 — Before you provision (do not skip)

### 1. Choose your domain
You need a domain you control DNS for (e.g. `scope.example.ke`). Customers will
use `alex@customer.com` on domains *they* verify, but the server itself needs
its own hostname domain for MX, DKIM, DMARC, and TLS.

### 2. VPS requirements
Rent one Ubuntu 22.04+ / Debian 12+ VPS with a **public IPv4 address**.

Minimum (pilot, ~100 mailboxes): 2 vCPU, 4 GB RAM, 80 GB SSD.
Growth: 4 vCPU, 8 GB RAM, 200 GB+ SSD (mail grows fast).

**Critical — confirm with the provider BEFORE paying:**
- [ ] Outbound **SMTP port 25 is unblocked** (many cloud providers block it by default; you must open a ticket).
- [ ] You get a **dedicated IPv4 address** (shared IPs are often blacklisted).
- [ ] You can set **reverse DNS (PTR)** for the IPv4 → `mail.YOURDOMAIN.com`.
- [ ] The provider permits commercial email hosting.

### 3. DNS records you will create (at your registrar)
Once the server is up, provision.sh prints exact values. Add these:

| Type | Name | Value |
|------|------|-------|
| A | `YOURDOMAIN.com` | `<VPS_IPV4>` |
| A | `mail.YOURDOMAIN.com` | `<VPS_IPV4>` |
| MX | `YOURDOMAIN.com` | `10 mail.YOURDOMAIN.com.` |
| TXT | `YOURDOMAIN.com` | `v=spf1 mx -all` |
| TXT | `_dmarc.YOURDOMAIN.com` | `v=DMARC1; p=quarantine; rua=mailto:postmaster@YOURDOMAIN.com` |
| TXT | `default._domainkey.YOURDOMAIN.com` | `v=DKIM1; k=rsa; p=<DKIM public key>` |

If you delegate nameservers to the ScopeMail DNS server (Knot DNS), it generates
MX/SPF/DKIM/DMARC/MTA-STS/autoconfig automatically and you only set glue records
at the registrar: `ns1.mail.YOURDOMAIN.com` and `ns2.mail.YOURDOMAIN.com` → VPS IP.

## Phase 1 — Provision the server

On the VPS (as root or a user with sudo):

```bash
# 1. Install Docker & git (provision.sh expects them)
apt update && apt install -y docker.io docker-compose-plugin git curl

# 2. Clone the repo
git clone <your-fork-or-https-url> /opt/scopemail
cd /opt/scopemail

# 3. Create the runtime env from the production template
cp .env.provisioning .env   # host-level provisioning vars (see provisioning/.env.example)

# 4. Run provisioning
export DOMAIN=YOURDOMAIN.com
export ADMIN_EMAIL=admin@YOURDOMAIN.com
export MAIL_HOSTNAME=mail.YOURDOMAIN.com
DOMAIN="$DOMAIN" MAIL_DOMAIN="$DOMAIN" MAIL_HOSTNAME="$MAIL_HOSTNAME" \
  ADMIN_EMAIL="$ADMIN_EMAIL" provisioning/scripts/provision.sh
```

`provision.sh` will:
- Generate secrets (SECRET_KEY, DB passwords, Redis password, DKIM keys).
- Write `provisioning/.env`.
- Build and start all containers via Docker Compose.
- Print the DKIM public key and admin credentials.

Save the printed admin password and DKIM key somewhere safe.

### 4. Open the required ports
The VPS firewall (and any cloud security group) must allow:

| Port | Service |
|------|---------|
| 22 | SSH (you) |
| 25 | SMTP inbound |
| 465 | SMTPS |
| 587 | Submission |
| 80 | HTTP (certbot challenge + redirect) |
| 443 | HTTPS (console, webmail, API) |
| 53 | DNS (if running the ScopeMail DNS server) |

Do **not** open IMAP/POP3 (110/143/993/995) to the world unless you need them; they default to closed in the firewall page.

## Phase 2 — First sign-in & setup wizard

1. Open `https://mail.YOURDOMAIN.com/accounts/login/`.
2. Sign in with `admin@YOURDOMAIN.com` + the printed password.
3. The setup wizard runs:
   - **Domain** — add `YOURDOMAIN.com` (creates DKIM key, postmaster/abuse aliases, queues TLS cert).
   - **DNS** — connect Cloudflare/Porkbun/DigitalOcean to publish records automatically, or copy the printed records and add them at your registrar.
   - **Account** — creates your own mailbox + administrator login in one step.
4. Change the admin password immediately (the wizard prints it once).

### 5. Verify deliverability (before any customer mail)
Send test emails to Gmail, Outlook, and Yahoo from a mailbox on the server and check:
- [ ] They arrive (not spam).
- [ ] `Authentication-Results` shows `spf=pass`, `dkim=pass`, `dmarc=pass`.
- [ ] Reverse DNS for the VPS IP resolves to `mail.YOURDOMAIN.com`.
- [ ] `mxtoolbox.com` / `google.com/postmaster` shows a clean IP reputation.

If mail lands in spam, fix PTR, SPF, DKIM, DMARC before onboarding customers.

## Phase 3 — Production hardening

- [ ] Set `MFA_ENFORCEMENT=required` for administrator accounts.
- [ ] Enable off-site encrypted backups (`BACKUP_OFFSITE_TARGET`) and store the GPG key **off the server**.
- [ ] Test restoration: `make restore-test` on a fresh VM.
- [ ] Set `SECURE_HSTS_PRELOAD=True` and submit to HSTS preload list.
- [ ] Review `Settings → Security` and `Settings → Network & entry points` in the console.
- [ ] Create terms of service, privacy policy, acceptable-use policy (see `docs/`).
- [ ] Register with Kenya's ODPC (Data Protection Act) before processing customer personal data.

## Phase 4 — Pilot customers (first revenue)

Target: 5–10 pilot businesses, 5–10 developer API users.

For each business customer:
1. Create their organization in the Django Admin or customer dashboard.
2. Verify their domain (add MX/TXT/DKIM records at their DNS host).
3. Create mailboxes (`info@customer.com`, etc.).
4. Migrate existing mail if needed (IMAP sync).
5. Collect payment (M-Pesa / card via the billing integration).
6. Monitor delivery weekly; collect feedback.

For developer API users:
1. Create an API key with `mail.send` scope in Settings → API keys.
2. Provide the sandbox endpoint and docs (`/api/v1/openapi.json`).
3. Start with transactional email (OTP, password resets), capped volumes.
4. Meter usage and bill via prepaid credits.

## Phase 5 — Ongoing operations

Weekly:
- Review System health, threat digest, and email delivery rate.
- Check backup success and off-site copy age.
- Review the mail queue and any deferred/bounced messages.

Monthly:
- Rotate API keys approaching expiry.
- Review billing, churn, and new mailbox counts against the break-even target (~53 paid mailboxes at KSh 299/month covers KSh 11,580 operating cost).
- Test backup restoration.

Quarterly:
- Security review (dependency audit `make lock`, audit trail `make audit-verify`).
- Infrastructure capacity check (CPU, memory, storage, queue length).
- Review ODPC/data-protection compliance.

## Recovery targets (tested, not assumed)

| Metric | Target |
|--------|--------|
| RPO (max data loss) | 24 hours initially; aim for 6 hours |
| RTO (service restore) | 8 hours initially |
| Backup frequency | PostgreSQL every 6h; mail files daily; config on every change |
| Backup storage | Local + off-site encrypted |

## What NOT to do in the first 30 days
- Do not sign annual server contracts until revenue supports them.
- Do not offer unlimited bulk email (start with transactional/OTP only).
- Do not move customers' important business mail until delivery, backups, and recovery are verified.
- Do not hire until you have paying customers and predictable MRR.

## Immediate next command
Run the provisioning script on your VPS with your real domain, then walk the setup wizard and the deliverability checks above.

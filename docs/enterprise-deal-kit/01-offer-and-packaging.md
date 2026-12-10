# 01 — Offer and packaging

**Status:** draft for owner approval · **Owner:** `[SIGNATORY]` · **Last updated:** 2026-12-10

ScopeMail is MIT-licensed software. There is no paid "enterprise edition", no licence key and no
feature gate. A commercial deal therefore sells **services and accountability**, not software
access:

- assisted deployment into the customer's cloud account;
- onboarding, training and upgrade assistance;
- a support retainer with defined response targets;
- managed dedicated hosting (only after operations capacity is approved);
- security-review support, DR-drill facilitation and health checks;
- custom development under a separate statement of work.

Do not describe the free software as a trial, and do not imply that paying customers get a
different binary. They get the same code plus people who answer the phone.

---

## 1. Product in one paragraph

ScopeMail runs a complete mail domain on one Linux VPS: SMTP submission and delivery, IMAP,
spam filtering, DKIM signing, SPF/DMARC/MTA-STS, TLS certificates, authoritative DNS and DNSSEC,
encrypted backups, an administration console, a webmail client and a typed `/api/v1`. The mail
data plane is Postfix, Dovecot and Rspamd; Django provisions accounts and reads metadata but does
not store message bodies. It is designed for teams that want their own domain and their own data
without operating a mail server from scratch.

**Best fit:** 20–2,000 mailboxes, one organisation, one to a few domains, a customer with a cloud
account and basic Linux literacy, and a requirement or preference for self-hosting.

**Poor fit:** a buyer who requires SSO/SCIM on day one, legal hold, multi-region active-active,
99.99% availability, a SOC 2 report, or full Microsoft 365 feature parity.

---

## 2. Deployment models

| Model | Who owns the server and data | What ScopeMail delivers | Availability today |
|---|---|---|---|
| **A. Customer-hosted (default)** | Customer's cloud account, domain and backups | Software, documentation, remote onboarding, optional support | Available |
| **B. Assisted deployment** | Customer's cloud account; ScopeMail has temporary, audited access | ScopeMail installs, configures DNS/backups/MFA, tests mail flow and hands over | Available as a fixed-fee service |
| **C. Managed dedicated instance** | ScopeMail's infrastructure account, dedicated to one customer | Hosting, patching, backups, monitoring, support | **Not offerable yet** — requires an operations rota, a DPA and insurance review |
| **D. Air-gapped / on-premises** | Customer's hardware | Software and offline installation assistance | **Requires scoping** — the documented path assumes a public VPS and outbound port 25 |

For A and B, the customer is the operator. ScopeMail cannot see mail, logs or backups unless the
customer grants access. That is the strongest data-residency story in the kit and the one to lead
with.

### Customer prerequisites (A and B)

- Ubuntu 22.04+ or Debian 12+ VPS with a public IPv4 address, about 2 GB RAM minimum, and outbound
  port 25 unblocked by the provider.
- A domain the customer controls, with the ability to change nameservers or DNS records.
- A backup target reachable over SSH, or acceptance that the off-site copy is not configured.
- Someone who can own the server after handover: updates, DNS, certificates, monitoring.
- A decision on MFA enforcement, backup encryption and retention before go-live.

---

## 3. Service tiers

These are **proposed** tiers. Do not quote response targets or prices until the owner has approved
them and the staffing exists to meet them. The free community tier is real today.

| | **Community** | **Business** | **Enterprise (by agreement)** |
|---|---|---|---|
| Price | Free | `[PRICE]` / year | `[PRICE]` / year |
| Software | MIT, full feature set | Same | Same |
| Support channel | Public issue tracker | `[ENTERPRISE CONTACT]` + private ticket | Named contact + private ticket + scheduled call |
| Hours | Best effort | `[SUPPORT HOURS]`, business days | `[SUPPORT HOURS]`, extended |
| P1 response | No commitment | `[RESPONSE TARGET]` | `[RESPONSE TARGET]` |
| P2 response | No commitment | `[RESPONSE TARGET]` | `[RESPONSE TARGET]` |
| Onboarding | Documentation | Remote onboarding session | Assisted deployment + onboarding + training |
| Upgrades | Self-service | Assisted upgrade window | Assisted upgrade + rollback rehearsal |
| Health check | Self-service | Annual | Quarterly |
| Security questionnaire | This kit | This kit + review call | This kit + review call + evidence walkthrough |
| DR drill facilitation | No | Optional add-on | Included remotely |
| SLA | None | None unless signed | `[SLA CREDIT]` only after approval |

**24/7 is not a tier.** There is no on-call rota. If a buyer requires 24/7, the honest answer is
"not today"; a custom agreement would need a staffed rota, escalation paths and a price that pays
for it.

### Add-ons

| Add-on | Description | Deliverable |
|---|---|---|
| Assisted deployment | Install and configure on the customer's VPS, DNS and backup target | Working stack, test mail flow, handover call |
| Migration assistance | Help moving mailboxes over IMAP; no automated wizard | Migration plan, dry run, cutover support |
| Training | Two remote sessions for administrators and helpdesk | Recording, runbook notes, Q&A |
| Security review support | Complete the questionnaire, walk through evidence, coordinate fixes | Answered questionnaire, evidence index, action list |
| DR drill facilitation | Guide a restore on a scratch host and record the result | Filled drill template in `docs/enterprise-evidence/` |
| Custom development | A feature or integration under a separate SOW | Written scope, acceptance criteria, price |

---

## 4. What is included in the software

- One console for domains, mailboxes, aliases, DNS, certificates, backups, updates, plugins and
  health.
- SMTP submission and delivery, IMAP, webmail and a typed `/api/v1` with scoped keys.
- Spam filtering, DKIM, SPF, DMARC, MTA-STS, TLS-RPT, TLS 1.2+ and DNSSEC where the server is
  authoritative.
- MFA (TOTP), passkeys, recovery codes, roles and named permissions, step-up re-authentication,
  session limits and a hash-chained audit trail.
- Encrypted backups, off-site copy over SSH, key escrow and restore testing.
- Health checks, Prometheus text metrics and a documented DR runbook.
- Plugins that are declarative settings and cannot execute code.

## 5. What is not included

- The VPS, domain, DNS registrar, backup storage, model tokens or any third-party bill.
- Operating-system patching, firewall changes, physical security or network configuration on the
  customer's host, unless a managed or assisted agreement says otherwise.
- Microsoft 365 / Google Workspace feature parity, mobile device management, eDiscovery, legal
  hold, journaling or mailbox-level retention.
- SSO, SCIM/LDAP, domain-scoped administration, HA or multi-region.
- A certification, audit opinion or penetration test.
- Unlimited support, custom features or a response time that has not been staffed.

---

## 6. Qualification checklist

Ask these before writing a proposal. A "must have" in the left column that maps to a "no" in the
right column is a disqualifier or a custom-project trigger.

| Question | Why it matters | If the answer is no / unavailable |
|---|---|---|
| How many mailboxes and domains in year one? | Sizing and support load | Under 20 may not justify a paid tier; over 2,000 needs a capacity plan |
| What is the daily outbound volume, and is any of it bulk? | Default limits: 100/hour per login, 40/hour per login and recipient domain | Bulk senders need a reviewed limit change before launch |
| Where must the data live? | Customer-hosted is the default; backups go where the customer says | A managed offer needs a hosting region and a DPA |
| Is SSO/SCIM a day-one requirement? | Not built | Disqualify or scope custom work; do not promise a date |
| Is legal hold, journaling or per-mailbox retention required? | Not built | Disqualify for regulated deals unless the customer accepts the gap in writing |
| What availability and RTO does the business require? | Single host; RTO target ≤ 4 h is unmeasured | 99.99% or active-active is a disqualifier |
| Who will operate the server after handover? | The customer is the operator in models A/B | No ops capacity → assisted deployment or managed (only when available) |
| Is a SOC 2 report or pen test mandatory? | Neither exists | Offer the readiness mapping and evidence; accept that some buyers will wait |
| What does success look like in 90 days? | Defines the pilot | Vague success criteria produce an endless pilot |
| What is the budget and approval path? | Avoid free pilots for unfunded evaluations | No budget → community tier or a paid pilot |

### Green flags

- The buyer values data ownership or data residency enough to run a server.
- The buyer has a cloud account and at least one Linux-capable administrator.
- The mailbox count and volume fit one host.
- The buyer accepts the current limits and wants a partner for deployment and support.
- The buyer will sign a pilot with measurable success criteria.

### Red flags

- "We need SSO, SCIM, legal hold and 99.99% before we can start."
- "We will decide after a free six-month pilot with production mail."
- "Can you sign our 40-page security addendum today?" without a review.
- "We need you to take over our existing Postfix/Dovecot setup" without a discovery phase.
- "We need a SOC 2 report" and will not accept a readiness mapping.
- A bulk-mail use case that would require lifting the send limits before the first month.

---

## 7. Commercial terms (owner to complete)

| Term | Value |
|---|---|
| Legal entity | `[LEGAL ENTITY]` |
| Contracting contact | `[ENTERPRISE CONTACT]` |
| Currency | `[CURRENCY]` |
| Business support | `[PRICE]` per year |
| Enterprise support | `[PRICE]` per year |
| Assisted deployment | `[PRICE]` one-time |
| Managed dedicated instance | `[PRICE]` per month — **not offerable yet** |
| Pilot | `[PILOT PRICE]` for `[PILOT LENGTH]` |
| Payment terms | `[PAYMENT TERMS]` |
| Taxes | `[TAX TERMS]` |
| Governing law | `[GOVERNING LAW]` |
| Liability cap | `[LIABILITY CAP]` — counsel decision |

The pricing worksheet in `09-pricing-worksheet.md` shows the cost inputs behind these numbers.
Never quote a price that does not cover support hours, backup storage, payment fees and a margin
for the maintainer's time.

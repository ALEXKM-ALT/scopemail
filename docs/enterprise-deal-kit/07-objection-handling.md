# 07 — Objection handling

**Rule:** the answer to every objection is the same shape — what is true today, what the customer
can do about it, and what would have to change. Never trade honesty for a second meeting.

---

## 1. "We need SSO before we can deploy."

**Honest answer:** SSO is not built. Local MFA, passkeys, roles and step-up authentication are. SSO
is deferred until a signed customer requires it because token validation and key rotation are
security-sensitive and no customer has committed yet.

**What to offer:** a scoped OIDC project (authorization-code flow only), with a written estimate and
acceptance criteria. Do not promise SAML or SCIM in the same phase.

**Proof:** `docs/enterprise-readiness-proposal.md` §6 (D4).

**Do not say:** "SSO is on the roadmap for next quarter" unless a funded project exists.

---

## 2. "We need a SOC 2 report."

**Honest answer:** there is no SOC 2 report or certificate. There is a SOC 2-oriented readiness
mapping, a hash-chained audit trail, MFA, encrypted backups, CI gates and a risk register. A report
requires an independent auditor and an observation period.

**What to offer:** the readiness mapping, the security questionnaire and a review call; a customer
audit under the DPA; a pen test if they fund one.

**Proof:** `docs/enterprise-readiness-proposal.md` §9.

**Do not say:** "We are SOC 2 compliant" or "SOC 2 ready" without immediately saying "readiness
mapping only, no report."

---

## 3. "You have no penetration test. That is a blocker."

**Honest answer:** correct. No independent test has been commissioned. The application is
self-assessed at 3.5/5; application security is 3/5 on the internal rubric, with 4/5 reachable only
after an outside test.

**What to offer:** commission a scoped test (console login, MFA/step-up, sessions, invite/setup
tokens, API tokens, CSRF/CSP, DNS/DKIM, backup crypto, headers) and share the report and fixes. Budget
and timing are the customer's decision.

**Do not say:** "Our code is simple, so a pen test is not needed."

---

## 4. "Single host is not resilient enough."

**Honest answer:** correct. ScopeMail is single-host and vertical. Backups, off-site copy, key
escrow and a DR runbook are the recovery path; RTO ≤ 4 h is a target and has not been measured.
There is no HA or multi-region.

**What to offer:** a rebuild drill on a scratch host to measure RTO/RPO before go-live; a customer
RTO/RPO requirement discussion; a second deployment for a separate security domain, not active-active.

**Do not say:** "The VPS is reliable, so HA is not needed."

---

## 5. "We need 99.9% or 99.99% uptime."

**Honest answer:** the internal objective is 99.5% console availability on one host, and there is no
SLA. 99.9%+ needs redundancy, monitoring, an on-call rota and a credit mechanism that do not exist.

**What to offer:** the 99.5% objective with its measurement source; a support tier; a recovery drill.
If 99.9% is contractual, this is not the right architecture today.

**Do not say:** "We can probably meet 99.9%."

---

## 6. "We need legal hold, journaling and seven-year retention."

**Honest answer:** not built. Audit retention is 365 days (minimum 30), telemetry 30 days, backups
30 days. Mailbox deletion leaves mail files for the operator; there is no per-mailbox retention,
legal hold or eDiscovery.

**What to offer:** a scoped project for a separate audited retention/legal-hold job, or a
disqualification if the requirement is immediate. Do not suggest ad-hoc filesystem tricks as a
compliance control.

**Do not say:** "You can just keep the backups for seven years" — the tooling does not support
selective retention or legal hold.

---

## 7. "Can you migrate us from Microsoft 365 / Google Workspace?"

**Honest answer:** mailboxes use standard IMAP/SMTP, so a manual or scripted IMAP migration works.
There is no built-in migration wizard, no directory/calendar/contact migration and no delta-sync
product.

**What to offer:** migration assistance as a service: inventory, test batch, cutover plan, DNS/TTL
plan, rollback plan. Price the hours.

**Do not say:** "Migration is automatic."

---

## 8. "Why is it free? What is the catch?"

**Honest answer:** the software is MIT-licensed. There is no proprietary edition, licence key or
feature gate. Commercial value is in assisted deployment, support, managed hosting and assurance
services. The catch is that the customer operates the server unless it buys those services.

**What to offer:** the service tiers in `01-offer-and-packaging.md`.

**Do not say:** "The free version is limited" — it is not.

---

## 9. "Open source is a security risk / no vendor accountability."

**Honest answer:** the source is public and auditable, dependencies are hash-pinned and audited
weekly, and CI runs tests, types, lint, secret scanning and Compose validation. The trade-off is a
single maintainer and no independent audit yet.

**What to offer:** the evidence index, a code walkthrough, a support contract with response
targets, and a customer audit under the DPA.

**Do not say:** "Open source is inherently more secure."

---

## 10. "We need 24/7 support."

**Honest answer:** not staffed. There is no on-call rota. A 24/7 commitment would need a rota,
escalation paths, monitoring integration and a price that pays for it.

**What to offer:** business-hours support now; a custom 24/7 agreement only after staffing exists.
For a P1 outside hours, the customer's operator follows the runbook; ScopeMail responds at the next
support window.

**Do not say:** "We are always available."

---

## 11. "Can you sign our 40-page security addendum today?"

**Honest answer:** the DPA and security schedule are templates that require counsel review. A
custom addendum needs a redline, an owner review and enough time to verify every commitment.

**What to offer:** a 5-business-day review window, the questionnaire as the factual baseline, and a
list of clauses that are non-negotiable (no certification claim, no 24/7, no unlimited liability).

**Do not say:** "Send it over, we will sign anything."

---

## 12. "We need it in our data centre, air-gapped."

**Honest answer:** the documented installer assumes a public VPS and outbound port 25. Docker
Compose can run on-premises, but offline installation, internal CA, DNS and mail relay design need
scoping and testing.

**What to offer:** a discovery workshop and a paid proof-of-concept. Do not treat it as a standard
deployment.

**Do not say:** "It works anywhere Docker runs."

---

## 13. "Your competitor is cheaper."

**Honest answer:** compare the whole cost: software, server, backup storage, administration time,
support and recovery. ScopeMail's software is free; the paid tiers buy people and accountability,
not a licence.

**What to offer:** a cost worksheet (`09-pricing-worksheet.md` is internal; share a customer version
only after owner approval).

**Do not say:** "We will match their price" before checking the support hours.

---

## 14. "Can we get a discount for a logo/case study?"

**Honest answer:** maybe, but a discount must still cover support hours and a margin. A case study
needs written approval and a factual review; do not promise one before delivery.

**What to offer:** a defined discount in exchange for a named reference after a successful pilot,
with approval from `[SIGNATORY]`.

**Do not say:** "Yes" on the call.

---

## 15. "What happens if you disappear?"

**Honest answer:** the software is MIT-licensed and self-hosted; the customer keeps the source,
data and deployment. The risks are support continuity and security updates. There is no escrow
agreement or guaranteed update commitment beyond the latest release.

**What to offer:** a transition plan, documentation handover, and a support term that matches the
customer's risk tolerance. If they need source escrow or a continuity guarantee, that is a custom
legal discussion.

**Do not say:** "That will never happen."

---

## 16. "Can you just take over our existing mail server?"

**Honest answer:** ScopeMail is an appliance, not a drop-in replacement for an arbitrary
Postfix/Dovecot estate. A discovery phase is needed to map domains, aliases, DNS, TLS, spam policy
and mailboxes.

**What to offer:** a paid discovery and migration plan; a parallel-run period; a rollback plan.

**Do not say:** "It will just work."

---

## Quick reference: forbidden phrases

| Never say | Say instead |
|---|---|
| "SOC 2 compliant" | "SOC 2 readiness mapping; no report" |
| "99.99% uptime" | "99.5% internal objective; no SLA" |
| "24/7 support" | "Business-hours support; 24/7 is not staffed" |
| "SSO coming next quarter" | "SSO is deferred until a funded customer requires it" |
| "Fully encrypted at rest" | "Backups and secrets are encrypted; mail volumes rely on host disk encryption" |
| "HA/failover" | "Single host; backup and restore" |
| "Legal hold supported" | "Not built; requires a scoped project" |
| "Unlimited mailboxes" | "As many as the server can hold; capacity is unmeasured" |
| "Enterprise edition" | "Same MIT software plus services" |
| "Pen tested" | "No independent penetration test yet" |

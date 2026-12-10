# 06 — Deal checklist and pilot plan

**Purpose:** a repeatable path from first call to a signed pilot and a clean handover, with the
questions that disqualify a deal early. **Owner:** `[SIGNATORY]` · **Updated:** 2026-12-10

---

## 1. Stage gates

### Stage 0 — Qualify (30 minutes)

- [ ] Mailbox count, domains and growth for year one.
- [ ] Daily outbound volume; any bulk/newsletter use.
- [ ] Data-residency requirement.
- [ ] Day-one SSO/SCIM, legal hold, journaling or 99.99% requirement.
- [ ] Who operates the server after handover.
- [ ] Budget range and approval path.
- [ ] Security-review process and required artifacts.

**Exit:** fit is clear, or the deal is disqualified with a polite "not today". Do not start a
security review for an unfunded evaluation.

### Stage 1 — Discovery (60 minutes)

- [ ] Current mail provider, pain and migration constraints.
- [ ] Domains, DNS provider, registrar and DNSSEC.
- [ ] Cloud provider, region and VPS size.
- [ ] Backup target and retention requirement.
- [ ] MFA/enforcement policy and identity provider.
- [ ] Support hours and escalation path.
- [ ] Success criteria for the first 90 days.
- [ ] Decision date and signatories.

**Exit:** a one-page discovery summary the customer confirms.

### Stage 2 — NDA and security review

- [ ] NDA signed if the customer requires it.
- [ ] Send `02-security-questionnaire.md` and `03-architecture-and-data-flow.md` after replacing
      placeholders.
- [ ] Book a review call; walk through the "not available" table first.
- [ ] Provide `08-evidence-and-claims.md` and the evidence index.
- [ ] Record every open question and owner.
- [ ] Do not promise a roadmap date for SSO, SCIM, legal hold, HA or a certification.

**Exit:** reviewer confirms the remaining gaps are acceptable or the deal is paused.

### Stage 3 — Demo

- [ ] Use a demo instance with synthetic mail. Never use a customer's production mailbox.
- [ ] Show: sign-in with MFA, mailbox creation, send/receive, DKIM/SPF/DMARC result, DNS page,
      backup/off-site status, audit trail, API key creation, webmail.
- [ ] Show the honest limits: single host, no SSO, no legal hold, no HA.
- [ ] Agree the pilot scope and success criteria in writing.

**Exit:** pilot agreement and success criteria signed.

### Stage 4 — Pilot

Use `§2` below. **Exit:** success criteria met, or a written no-go with lessons.

### Stage 5 — Contract

- [ ] Order form: service tier, term, price, payment terms, currency, taxes.
- [ ] DPA reviewed by counsel (`04`).
- [ ] SLA/support schedule reviewed and staffed (`05`).
- [ ] Security addendum: use the questionnaire, not a custom promise.
- [ ] Liability cap, insurance and governing law agreed.
- [ ] Data-processing locations and subprocessors confirmed.
- [ ] Exit/transition plan: export, deletion, key return.

**Exit:** signed contract and a dated onboarding plan.

### Stage 6 — Onboarding

- [ ] VPS, domain and DNS access confirmed.
- [ ] Installer run; stack healthy.
- [ ] MFA enforced; owner and administrator accounts created.
- [ ] Backup encryption, off-site target and key escrow proven.
- [ ] Mail flow and DKIM/SPF/DMARC/MTA-STS verified externally.
- [ ] Monitoring connected; alert recipient confirmed.
- [ ] Admin training and runbook handover.
- [ ] Restore test on a scratch host (recommended before go-live).
- [ ] Support contacts and severity process confirmed.

**Exit:** handover checklist signed; hypercare window starts.

### Stage 7 — Renewal / expansion

- [ ] Quarterly or annual health check.
- [ ] Review incidents, open risks and capacity.
- [ ] Re-run the security questionnaire if the baseline changed.
- [ ] Discuss new domains/mailboxes and any custom work.
- [ ] Confirm the support tier still matches usage.

---

## 2. Pilot plan

### 2.1 Objective

Prove that ScopeMail can run `[CUSTOMER]`'s mail for a limited group, with the customer operating
it, and that the security and recovery story is acceptable.

### 2.2 Scope

| Item | Default | Customer decision |
|---|---|---|
| Duration | `[PILOT LENGTH]` (suggest 30 days) | |
| Users | 5–25 mailboxes | `[N]` |
| Domains | One test or subdomain; production domain only after mail-flow sign-off | `[DOMAIN]` |
| Mail flow | Start with a subdomain or a small group; expand after DKIM/SPF/DMARC pass | |
| Deployment | Customer VPS (model A) or assisted (model B) | |
| Backup | Local encrypted backup from day one; off-site before production cutover | |
| Support | Business tier or agreed pilot support | |
| Price | `[PILOT PRICE]` | |

### 2.3 Out of scope

- SSO/SCIM, legal hold, journaling, eDiscovery.
- High availability or a 99.99% commitment.
- Migration of every historical mailbox (pilot migrates a sample).
- Custom features or integrations.
- 24/7 support.

### 2.4 Roles

| Role | Customer | ScopeMail |
|---|---|---|
| Executive sponsor | `[NAME]` | `[NAME]` |
| Technical lead | `[NAME]` | `[NAME]` |
| Security reviewer | `[NAME]` | `[NAME]` |
| Day-to-day admin | `[NAME]` | Support |

### 2.5 Success criteria (agree before start)

| # | Criterion | Target | How measured |
|---|---|---|---|
| 1 | Install and handover | ≤ `[N]` business days | Signed handover checklist |
| 2 | Mail flow | Send/receive for all pilot users | Test messages + external DKIM/SPF/DMARC check |
| 3 | Deliverability | No unexplained rejections at major providers | Delivery logs and test seeds |
| 4 | Console | Admins can create/disable mailboxes and read health | Observed task list |
| 5 | Backup | Encrypted local backup + off-site copy verified | Hash/proof output |
| 6 | Restore | One mailbox or file restored on a scratch host | Restore record |
| 7 | Security | MFA enforced; audit chain intact; no critical findings | Console + `verify_audit_chain` |
| 8 | Support | P1/P2 response targets met during the pilot | Ticket log |
| 9 | User feedback | ≥ `[N]`% would recommend / continue | Short survey |
| 10 | Decision | Go/no-go meeting held by `[DATE]` | Signed decision |

### 2.6 Pilot timeline

| Week | Activity |
|---|---|
| 0 | Kickoff, access, success criteria signed |
| 1 | Install, DNS, mail flow, MFA, backup |
| 2 | Pilot users onboard; monitor deliverability |
| 3 | Restore test, security review, admin training |
| 4 | Review metrics, fix issues, go/no-go |

### 2.7 Data handling during the pilot

- Use synthetic or pilot-only mail until the customer approves production cutover.
- Do not copy production mailboxes without a written instruction and a lawful basis.
- Screen sharing: no passwords, keys or message contents.
- ScopeMail access is time-boxed and revoked at handover.
- At the end, export/delete pilot data per the DPA and record it.

### 2.8 Exit criteria

**Go:** success criteria met, security gaps accepted in writing, contract ready.

**No-go:** a hard requirement (SSO, legal hold, HA, certification) cannot be met; the customer is
not ready to operate the host; or the pilot exposes a defect that cannot be fixed in the window.
Record the reason and the trigger that would reopen the deal.

---

## 3. Go/no-go rules

**Go only if:**

- The customer accepts the documented limits in writing.
- The server has an owner and a backup target.
- MFA will be enforced and the backup key will be escrowed off the server.
- The support tier matches the staffing that exists.
- The price covers the support hours and a margin.

**No-go if:**

- SSO/SCIM/legal hold/HA is a day-one contractual requirement and no custom project is funded.
- The buyer requires a SOC 2 report or a pen test before signature.
- The buyer wants a free, indefinite production pilot.
- The buyer requires 24/7 or a 99.99% SLA.
- The buyer will not accept the single-host recovery model.
- The buyer expects Microsoft 365 feature parity.
- The deal would require promising a roadmap date the maintainer cannot control.

---

## 4. Artifact checklist by stage

| Artifact | Stage | Status |
|---|---|---|
| One-page discovery summary | 1 | Template needed |
| NDA | 2 | `[TEMPLATE]` |
| Security questionnaire (`02`) | 2 | Ready, replace placeholders |
| Architecture/data flow (`03`) | 2 | Ready |
| Evidence index (`08`) | 2 | Ready |
| Demo script | 3 | Add per-deal |
| Pilot agreement | 4 | `[TEMPLATE]` |
| Order form | 5 | `[TEMPLATE]` |
| DPA (`04`) | 5 | Template, counsel review |
| SLA/support schedule (`05`) | 5 | Proposed, owner approval |
| Onboarding checklist | 6 | Use §1 Stage 6 |
| Handover sign-off | 6 | Template needed |
| Renewal review | 7 | Template needed |

The missing templates are deliberate placeholders: do not invent legal terms in a sales call.

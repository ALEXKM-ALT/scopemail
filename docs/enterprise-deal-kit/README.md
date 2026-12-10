# ScopeMail enterprise deal kit

**Prepared:** 2026-12-10 · **Product baseline:** release candidate `v0.1.0` (untagged; confirm the deployed
version with `make version`; no public release tag is created by this kit)
**Self-assessed readiness:** **3.5 / 5** — `docs/enterprise-readiness-proposal.md`
**Purpose:** everything a buyer, security reviewer or lawyer asks for in a first enterprise deal,
with the limits stated in the same place as the strengths.

This is a **working kit**, not a certification. It contains the offer, the answers, the legal
templates and the evidence index. Replace every bracketed placeholder before a document leaves the
building.

---

## Read this before talking to a buyer

ScopeMail is a capable, honest single-host mail platform. It is not a finished enterprise SaaS
company. The fastest way to lose a deal is to claim something this repository cannot prove.

**Allowed today (with evidence):**

- Self-hosted mail on a single Linux VPS, operated by the customer or with assisted deployment.
- SMTP/IMAP, spam filtering, DKIM/SPF/DMARC/MTA-STS, TLS, DNS and DNSSEC, encrypted backups,
  off-site backup copy, MFA, passkeys, roles and permissions, hash-chained audit trail, API keys,
  webmail, plugins and a typed `/api/v1`.
- MIT-licensed source, hashed production dependencies, weekly dependency audit, secret scanning,
  CSP, CI lint/type/test gates.
- A written security policy, SLO document, risk register, secrets map and DR runbook.

**Not available today — say so plainly:**

| Buyer asks for | Current answer |
|---|---|
| SOC 2 or ISO 27001 report | **No.** There is a SOC 2-oriented readiness mapping, not a report. |
| Independent penetration test | **No.** Never commissioned. A test is the route from self-assessed 4 to 5. |
| SSO / OIDC / SAML | **No.** Deferred until a signed customer requires it. Local MFA and roles exist. |
| SCIM or LDAP directory sync | **No.** Deferred. |
| Domain-scoped administration | **No.** Console roles are global to the deployment. |
| Mail retention, legal hold, per-user erasure | **No.** Audit/telemetry/backup retention exist; mailbox-level policy does not. |
| High availability / multi-region | **No.** Single host, vertical scaling. Backups and a runbook are the recovery path. |
| 99.9% / 99.99% uptime SLA | **No.** The internal objective is 99.5% console availability on one host, and there is no SLA unless one is signed. |
| 24/7 support | **Not staffed.** Do not offer it until an on-call rotation exists. |
| Measured RTO and capacity | **No.** Targets exist (RTO ≤ 4 h, RPO ≤ 24 h); the drill and load test have not run. |
| Built-in migration wizard from Microsoft 365 / Gmail | **No.** IMAP clients and manual migration work; a wizard does not exist. |
| Signed images / SBOM | **No.** Deferred until there is a registry and consumer. |

**Claim ladder:** 3.5 is the current self-assessment. 4.0 is allowed only after the rebuild drill
and capacity test are recorded in `docs/enterprise-evidence/`. 4.5 requires an independent
penetration test and an independent DR/backup or SOC 2 readiness review. Do not skip a rung in a
slide, an email or a call.

---

## How to use the kit in a deal

| Stage | Use | Exit criterion |
|---|---|---|
| 1. Qualify | `01-offer-and-packaging.md`, `06-deal-checklist-and-pilot.md` | Fit is clear; the buyer knows the limits. |
| 2. NDA and discovery | `01`, `03-architecture-and-data-flow.md` | Deployment model, data residency and success criteria agreed. |
| 3. Security review | `02-security-questionnaire.md`, `08-evidence-and-claims.md`, `docs/enterprise-evidence/` | Reviewer has answers and knows which evidence is missing. |
| 4. Demo or pilot | `06-deal-checklist-and-pilot.md` | Pilot success criteria signed. |
| 5. Contract | `04-dpa-and-subprocessors.md`, `05-sla-and-support-options.md`, `09-pricing-worksheet.md` | Counsel has reviewed; support level matches staffing. |
| 6. Onboarding | `03`, `05`, runbooks | DNS, backups, MFA, monitoring and training are complete. |

---

## Files

| File | What it is | Who may send it |
|---|---|---|
| `01-offer-and-packaging.md` | Deployment models, service tiers, inclusions, exclusions, qualification | Sales, with owner approval on price |
| `02-security-questionnaire.md` | Pre-answered security questionnaire with evidence and caveats | Solutions engineer / founder |
| `03-architecture-and-data-flow.md` | Components, ports, data stores, trust boundaries, failure modes | Solutions engineer |
| `04-dpa-and-subprocessors.md` | DPA template and subprocessor schedule | **Counsel only**, after review |
| `05-sla-and-support-options.md` | Proposed support tiers, SLOs, severity model, exclusions | Sales, after staffing approval |
| `06-deal-checklist-and-pilot.md` | Stage gates, pilot plan, red flags, go/no-go | Sales / delivery |
| `07-objection-handling.md` | Honest answers to the objections that kill deals | Anyone customer-facing |
| `08-evidence-and-claims.md` | Claims register, evidence status, verification commands | Anyone customer-facing |
| `09-pricing-worksheet.md` | Internal cost and price model; **not customer-facing** | Owner / finance |

Standing evidence lives in `docs/enterprise-evidence/`, `docs/enterprise-slo.md`,
`docs/risk-register.md`, `docs/secrets-map.md`, `docs/dr-runbook.md` and `SECURITY.md`.

---

## Placeholders to replace

Search the kit for `[` before sending anything.

| Placeholder | Meaning |
|---|---|
| `[ENTERPRISE CONTACT]` | Named person, email and phone for commercial and security enquiries |
| `[LEGAL ENTITY]` | Contracting company, registration number, address, VAT/tax ID |
| `[SIGNATORY]` | Person authorised to sign |
| `[PRICE]`, `[CURRENCY]`, `[PAYMENT TERMS]` | Commercial terms |
| `[SUPPORT HOURS]`, `[RESPONSE TARGET]`, `[SLA CREDIT]` | Support and SLA terms |
| `[HOSTING PROVIDER]`, `[BACKUP TARGET]`, `[MODEL PROVIDER]`, `[PAYMENT PROCESSOR]` | Subprocessors |
| `[DPA REVIEW]`, `[GOVERNING LAW]`, `[LIABILITY CAP]` | Counsel decisions |
| `[PILOT LENGTH]`, `[PILOT PRICE]` | Pilot terms |

---

## Rules that apply to every document

1. **No bracket survives a send.** A draft with `[ENTERPRISE CONTACT]` looks unfinished and is a
   security-review red flag.
2. **No certification claim without a report.** "SOC 2 ready" is allowed only as "readiness
   mapping, no report"; prefer the latter.
3. **No SLA without staffing.** A signed 99.9% commitment on a single host with no on-call is a
   liability, not a sales win.
4. **No customer mail in the sales process.** Demo with synthetic mail. Support access to a
   customer host requires written approval and the least access needed.
5. **Security answers are traceable.** Every "yes" in `02` points to a document, test or command.
6. **Legal templates are templates.** `04` and `05` require counsel and owner approval before use.
7. **The product is MIT-licensed.** Commercial value is in deployment, support, managed operations
   and assurance services, not in a proprietary licence key. Do not describe it otherwise.
8. **Refresh the baseline.** Re-run the checks in `08` after every release and update the date and
   numbers; stale evidence is worse than missing evidence.

---

## Current technical baseline (local verification, 2026-12-10)

| Check | Result |
|---|---|
| Test suite | **2,277 passed, 64 skipped**; **85.52%** coverage (`pytest --reuse-db -n auto -q --cov=backend`) |
| Ruff lint | Clean across 746 backend files |
| Ruff format | Clean |
| Strict mypy (API and storage scope) | Clean |
| Django deploy check | Exit 0; five warnings under the test settings (HSTS, SSL redirect, test secret key, secure cookies) that production settings address |
| Webmail production build | Succeeds; assets written to `frontend/static/webmail/` |

CI additionally runs `pip-audit`, gitleaks, Compose validation and shellcheck. Those jobs were not
executed locally for this baseline; read the first CI run before quoting them.

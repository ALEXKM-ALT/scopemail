# 04 — Data processing agreement and subprocessors

> **Template only — not legal advice.** This document must be reviewed by qualified counsel in the
> customer's and ScopeMail's jurisdictions before it is signed. Replace every bracketed field and
> delete clauses that do not match the actual service. Do not send this file to a customer as-is.

**Customer:** `[CUSTOMER]` · **ScopeMail entity:** `[LEGAL ENTITY]` · **Effective date:** `[DATE]`

---

## 1. Parties

This Data Processing Agreement ("DPA") is between:

- `[CUSTOMER LEGAL NAME]`, `[ADDRESS]`, registration `[NUMBER]` ("Controller"); and
- `[LEGAL ENTITY]`, `[ADDRESS]`, registration `[NUMBER]` ("Processor").

It forms part of the agreement for the services described in the applicable order ("Agreement").

## 2. Roles and scope

| Service model | Controller | Processor | Notes |
|---|---|---|---|
| **A. Customer-hosted software** | Customer | ScopeMail does **not** process mail data | ScopeMail supplies software and, if purchased, remote support. Support access is transient and controlled by the customer. |
| **B. Assisted deployment** | Customer | ScopeMail processes configuration data during deployment only | Access is granted for the deployment window and revoked at handover. |
| **C. Managed dedicated instance** | Customer | ScopeMail processes mail metadata and may process message bodies as operator | **Not offered until the operations, DPA and insurance reviews are complete.** |
| **D. Air-gapped/on-premises** | Customer | ScopeMail does not process production data | Scoping required. |

This DPA applies to the extent ScopeMail processes Personal Data on the Controller's behalf. In the
self-hosted model, the Controller operates the server and selects its hosting, backup and model
providers; those providers are the Controller's subprocessors, not ScopeMail's.

## 3. Details of processing

| Item | Description |
|---|---|
| Subject matter | Provision, operate and support the ScopeMail mail platform |
| Duration | Term of the Agreement plus the deletion period in §11 |
| Nature and purpose | Mail delivery and storage, account administration, DNS/certificate management, backups, monitoring, support |
| Data categories | Account/contact metadata, message bodies and attachments, mail headers and logs, audit events, telemetry, backup data; support artifacts the Controller chooses to share |
| Data subjects | Controller's employees, contractors, mailbox users and correspondents |
| Special categories | Not intended. The Controller must not use the service for special-category data without a separate written agreement. |
| Processing locations | `[HOSTING LOCATION]` (customer-selected); support locations `[SUPPORT LOCATIONS]` |

## 4. Processor obligations

The Processor shall:

1. Process Personal Data only on documented instructions from the Controller, including transfers,
   unless required by law (and then inform the Controller unless prohibited).
2. Ensure persons authorised to process Personal Data are bound by confidentiality.
3. Implement the technical and organisational measures in Schedule A.
4. Assist the Controller with data-subject requests, security, breach notification and impact
   assessments, taking into account the nature of the processing.
5. Not engage a subprocessor without the authorisation and notice described in §6.
6. Notify the Controller without undue delay after becoming aware of a Personal Data breach.
7. Make available the information needed to demonstrate compliance and allow audits under §10.
8. Return or delete Personal Data at the end of the service under §11.
9. Not sell Personal Data, use it for advertising, or use it to train a model.

## 5. Controller obligations

The Controller shall:

1. Provide lawful instructions and ensure it has a lawful basis for the processing.
2. Configure the platform appropriately: MFA, encrypted backups, off-site copies, retention and
   access controls.
3. Keep its host, cloud account, DNS, registrar and backup target secure.
4. Not use the service for prohibited data without a separate agreement.
5. Notify the Processor promptly of suspected incidents and provide the information needed to
   investigate.

## 6. Subprocessors

### 6.1 Authorisation

The Controller authorises the subprocessors listed in Schedule B. The Processor will give
`[NOTICE PERIOD]` days' notice of a new subprocessor and the Controller may object on reasonable
data-protection grounds. If the parties cannot resolve the objection, the Controller may terminate
the affected service.

### 6.2 Flow-down

The Processor imposes data-protection obligations on each subprocessor that are no less protective
than this DPA, and remains liable for their performance.

### 6.3 Self-hosted model

In model A, the Controller's cloud provider, backup target and optional model provider are selected
and contracted by the Controller. They are not ScopeMail subprocessors. ScopeMail may need a support
tool (screen sharing, ticket system) to provide support; any such tool is listed in Schedule B.

## 7. International transfers

The Processor shall not transfer Personal Data outside `[REGION]` without the Controller's written
authorisation and an appropriate transfer mechanism. For transfers from the EEA/UK, the parties
will rely on `[SCCs / UK ADDENDUM / ADEQUACY DECISION]` and complete the required annexes.

## 8. Data-subject requests

The Processor will promptly inform the Controller if it receives a request and will not respond
directly unless legally required. The Controller is responsible for verifying the requester's
identity. Assistance is provided through the console, audit export and support, subject to the
limitations in Schedule C.

## 9. Personal Data breach

The Processor will notify the Controller at `[SECURITY CONTACT]` without undue delay and in any
event within `[BREACH NOTIFICATION HOURS]` hours of becoming aware. The notice will describe, to the
extent known:

- the nature of the breach and the categories/approximate volume of data affected;
- the likely consequences;
- the measures taken or proposed;
- a contact point for follow-up.

The Processor will not notify regulators or data subjects on the Controller's behalf unless
instructed. The Controller is responsible for its own regulatory notifications.

## 10. Audit rights

The Processor will make available:

- this DPA, the security questionnaire (`02-security-questionnaire.md`), the SLO document, the
  risk register and the secrets map;
- the audit-chain verification result and a sample audit export;
- the most recent test/CI results;
- a completed security questionnaire annually.

On-site audits require `[AUDIT NOTICE]` days' notice, a written scope, confidentiality obligations
and reasonable limits (no access to other customers' data; no penetration testing without written
authorisation). Audit costs are borne by the Controller unless the audit reveals a material breach.

## 11. Return and deletion

At termination, the Processor will return or delete Personal Data within `[DELETION PERIOD]` days,
except where law requires retention. The Controller may export audit data and mail data before
termination.

**Known limitations (must be disclosed):**

- Deleting a mailbox removes the account, login and aliases, but **mail files on disk are left for
  the operator to remove**.
- Backups are retained for 30 days by default and age out; there is no per-backup selective erasure.
- There is no legal-hold, journaling or mailbox-level retention feature.
- Audit data is retained for 365 days by default (minimum 30) and is hash-chained; deleting audit
  rows breaks verifiability.

## 12. Liability and indemnity

`[LIABILITY CAP]` · `[INDEMNITY TERMS]` · `[INSURANCE REQUIREMENTS]` — counsel decision. The
software is provided under the MIT licence without warranty; the DPA does not change the software
warranty unless the Agreement expressly says so.

## 13. Term and termination

This DPA remains in force while the Processor processes Personal Data. Termination of the Agreement
terminates this DPA, subject to §11 and any surviving confidentiality/liability clauses.

## 14. Governing law and disputes

`[GOVERNING LAW]` · `[DISPUTE RESOLUTION]` — counsel decision.

## 15. Signatures

| Controller | Processor |
|---|---|
| Name: `[NAME]` | Name: `[NAME]` |
| Title: `[TITLE]` | Title: `[TITLE]` |
| Signature: | Signature: |
| Date: | Date: |

---

## Schedule A — Technical and organisational measures

| Control | Measure |
|---|---|
| Access control | Named console roles and permissions; MFA for new installs; step-up re-authentication; session limits; API scopes |
| Encryption in transit | TLS 1.2+ for SMTP/IMAP/HTTPS; HSTS in production; secure cookies |
| Encryption at rest | Encrypted backups; encrypted secrets (TOTP, DNS credentials, OAuth tokens, model key). **Mail volumes and DKIM keys rely on host disk protection** |
| Backups | Daily encrypted backup; optional off-site copy over SSH with hash verification; key escrow; restore-test tooling |
| Audit | Hash-chained administrative audit, 365-day retention, JSONL/CSV export, daily verification |
| Network | Entry-point firewall rules; PostgreSQL/Redis not published; rate limits |
| SDLC | CI lint/type/tests/coverage; hashed dependencies; weekly `pip-audit`; gitleaks; CSP |
| Incident response | Security reporting targets; recovery runbook; audit export; no 24/7 on-call |
| Physical/environmental | Customer's cloud provider in model A; `[HOSTING PROVIDER]` in model C |

## Schedule B — Subprocessors

| Subprocessor | Purpose | Location | Data categories | Contract |
|---|---|---|---|---|
| `[HOSTING PROVIDER]` | Managed hosting (model C only) | `[REGION]` | All hosted data | `[DPA LINK]` |
| `[BACKUP TARGET]` | Off-site backup storage (if ScopeMail operates it) | `[REGION]` | Encrypted backups | `[DPA LINK]` |
| `[SUPPORT TOOL]` | Ticketing/screen sharing | `[REGION]` | Support artifacts | `[DPA LINK]` |
| `[MODEL PROVIDER]` | Optional assistant | `[REGION]` | Question and check results only | `[DPA LINK]` |
| `[PAYMENT PROCESSOR]` | Invoicing/payments | `[REGION]` | Billing contact data | `[DPA LINK]` |

**Self-hosted model A:** no ScopeMail subprocessor processes mail data. Delete or mark N/A the rows
that do not apply.

## Schedule C — Retention and deletion limitations

| Data | Default retention | Deletion |
|---|---|---|
| Mailbox messages | Customer-controlled | Mailbox deletion leaves files; operator removes them |
| Account/domain metadata | Life of deployment | Deleted with the account/domain |
| Audit events | 365 days (min 30) | Age-based purge only; row deletion breaks the chain |
| Telemetry | 30 days | Age-based purge |
| Backups | 30 days | Age-based expiry; no selective erase |
| Container logs | Host configuration | Host rotation |
| Support tickets | `[SUPPORT RETENTION]` | `[SUPPORT DELETION]` |

If the Controller requires legal hold, journaling, per-mailbox retention or certified erasure, the
service does not provide it today. That requirement must be scoped as a separate project before
signature.

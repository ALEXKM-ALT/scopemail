# 02 — Security questionnaire

**Customer:** `[CUSTOMER]` · **Prepared:** 2026-12-10 · **Product baseline:** release candidate `v0.1.0` (untagged)
**Answer key:** **Yes** = implemented and testable · **Partial** = exists with the stated gap ·
**No** = not available today · **N/A** = not applicable to this deployment model

> This is a self-assessment with evidence pointers, not a certification, audit opinion or
> penetration-test report. Answers describe the repository baseline; confirm the deployed version
> with `make version` and re-run the checks in `08-evidence-and-claims.md`.

---

## A. Company and product

| # | Question | Answer | Detail / evidence |
|---|---|---|---|
| A1 | Legal entity and address | `[LEGAL ENTITY]` | `[REGISTRATION NUMBER]`, `[ADDRESS]` |
| A2 | What is the product? | Yes | Self-hosted mail platform: SMTP/IMAP, spam filtering, DKIM/SPF/DMARC/MTA-STS, TLS, DNS/DNSSEC, backups, console, webmail and `/api/v1`. |
| A3 | Version under review | Yes | Release candidate `v0.1.0`, untagged; confirm `make version`. There is no public release tag yet. |
| A4 | Hosting model | Yes | Customer-hosted by default. ScopeMail does not receive mail data unless the customer grants support access. |
| A5 | Multi-tenant? | No | One deployment serves one organisation. There is no tenant-isolation layer. |
| A6 | Licence | Yes | MIT. Source is public; no proprietary edition or licence key. |
| A7 | SOC 2 / ISO 27001 | No | No report or certificate. A SOC 2-oriented readiness mapping exists in `docs/enterprise-readiness-proposal.md` §9. |
| A8 | Independent penetration test | No | Never commissioned. Stated as the main application-security evidence gap. |
| A9 | Cyber-insurance | `[PLACEHOLDER]` | Do not claim coverage until the policy is confirmed. |
| A10 | Financial viability | `[PLACEHOLDER]` | Owner to decide what is disclosed. |

## B. Architecture and data handling

| # | Question | Answer | Detail / evidence |
|---|---|---|---|
| B1 | Architecture | Yes | Nginx → Django console/API; Postfix/Dovecot/Rspamd mail data plane; PostgreSQL; Redis; Docker Compose. See `03-architecture-and-data-flow.md`. |
| B2 | Does Django store message bodies? | No | Django provisions accounts and reads metadata; message bodies live on the mail volume. |
| B3 | Where is customer data stored? | Yes | On the customer's server and the backup target the customer chooses. ScopeMail has no default copy. |
| B4 | Data categories | Yes | Account and domain metadata, message bodies and attachments, mail logs, audit events, telemetry, backups, optional assistant queries. |
| B5 | Subprocessors | Yes | None for self-hosted mail data. Assisted/managed services add the parties listed in `04-dpa-and-subprocessors.md`. |
| B6 | Data residency | Yes | Customer-selected region/provider. No ScopeMail-controlled region. |
| B7 | Cross-border transfers by ScopeMail | No | None in the self-hosted model. Customer's hosting/backup/provider choices may create transfers. |
| B8 | Retention policy | Partial | Audit 365 days (minimum 30), telemetry 30 days, backups 30 days. No per-mailbox retention or legal hold. |
| B9 | Deletion | Partial | Deleting a mailbox removes the account, login and aliases; **mail files on disk are deliberately left for the operator to remove**. No certified erasure across backups. |
| B10 | Backup encryption | Partial | GPG-encrypted backups. New installs set `BACKUP_ENCRYPT=true`; an existing install must be checked. |
| B11 | Off-site backup | Partial | Built over SSH with far-side hash verification; the operator must configure a target. Health warns until it is set. |
| B12 | Backup key escrow | Yes | `make backup-key` exports the key and proves it against the newest backup. Health warns until exported. |
| B13 | Restore testing | Partial | Weekly restore test tooling exists; results are only as good as the operator's schedule. |
| B14 | RPO | Partial | Target ≤ 24 h (daily backup). Not independently measured. |
| B15 | RTO | Partial | Target ≤ 4 h via `docs/dr-runbook.md`; **the rebuild drill has not run**, so this is a target, not a measurement. |
| B16 | Encryption at rest — mail | No | Not application-encrypted. Use the cloud provider's encrypted volumes or LUKS; that is the operator's responsibility. |
| B17 | Encryption at rest — secrets | Partial | TOTP secrets, DNS credentials, OAuth tokens and model API keys are encrypted with keys derived from `SECRET_KEY`. DKIM private keys are plaintext by design (accepted risk F8). |
| B18 | Password storage | Yes | Django's salted password hasher for console accounts; SHA512-CRYPT for Dovecot mailboxes. |
| B19 | Encryption in transit | Yes | TLS 1.2+ for SMTP, IMAP and HTTPS. Submission refuses unencrypted authentication. |
| B20 | HSTS | Yes (production) | `SECURE_HSTS_SECONDS=31536000`, include-subdomains and preload enabled by default in production settings. |
| B21 | Email authentication | Yes | DKIM per domain, SPF, DMARC, MTA-STS, TLS-RPT; DNSSEC where the server is authoritative. |
| B22 | Certificate management | Yes | ACME/Let's Encrypt with health checks at 30/7 days before expiry. |

## C. Identity and access

| # | Question | Answer | Detail / evidence |
|---|---|---|---|
| C1 | Console authentication | Yes | Email/password plus a second factor. First administrator must change the printed password. |
| C2 | MFA methods | Yes | TOTP authenticator apps, passkeys (WebAuthn), single-use recovery codes. |
| C3 | MFA enforced | Partial | New installs set `MFA_ENFORCEMENT=required`; an existing install stays `optional` until the operator switches it, with a health warning. |
| C4 | Passkeys | Yes | Passwordless and second-step WebAuthn ceremonies; user verification required; clone/counter checks. |
| C5 | Session lifetime | Yes | 12-hour absolute lifetime; 30-minute idle timeout; browser-close expiry; `Secure`, `HttpOnly`, `SameSite=Lax` cookies in production. |
| C6 | Session revocation | Yes | Administrators can kill sessions from the console. |
| C7 | RBAC | Yes | Three seeded roles: Owner (all permissions, including role grants), Administrator (all except role grants), Support (read-only triage); named permissions are enforced. Roles are seeded, not user-created. |
| C8 | Domain-scoped roles | No | Roles are global to the deployment. A domain administrator sees the whole instance. |
| C9 | SSO / OIDC / SAML | No | Deferred until a signed customer requires it. No token-validation code exists. |
| C10 | SCIM / LDAP sync | No | Deferred. Mailboxes are managed in the console/API. |
| C11 | Step-up authentication | Yes | Password re-confirmation, rate limited and audited, for role grants, admin rights, token creation and mailbox deletion. |
| C12 | Break-glass | Yes | `reset_mfa` management command for a locked-out administrator; requires host access and is audited. |
| C13 | Login rate limiting | Yes | 10 attempts per 5 minutes per login path; failures are audited. |
| C14 | API authentication | Yes | Bearer `ifm.<prefix>.<secret>`; SHA-256 hash stored; constant-time comparison; scoped keys; plaintext shown once. |
| C15 | API token lifetime | Yes | Maximum 90 days; rotation with an optional overlap of up to 7 days; immediate revoke. |
| C16 | Mailbox authentication | Yes | Dovecot; TLS required for submission; per-login sender restrictions. |
| C17 | Least privilege | Partial | Roles and scopes are enforced; there is no per-domain delegation or per-mailbox administrative boundary. |
| C18 | ScopeMail access to customer data | Yes (none by default) | No remote access is configured by the software. Support access requires the customer to grant it. |

## D. Application security

| # | Question | Answer | Detail / evidence |
|---|---|---|---|
| D1 | Secure development lifecycle | Partial | CI gates, tests, type checks, lint, dependency audit and secret scan. One maintainer; no independent code review or formal threat model. |
| D2 | CI gates | Yes | `ruff check`, `ruff format --check`, strict `mypy` on the API/storage scope, `pytest` with a 70% coverage floor, `pip-audit`, gitleaks, Compose validation, shellcheck. |
| D3 | Dependency pinning | Yes | Production dependencies pinned with SHA-256 hashes and installed with `--require-hashes`. |
| D4 | Vulnerability scanning | Partial | Python dependencies via `pip-audit` weekly and on change. No container/OS image scanner. |
| D5 | Secret scanning | Yes | gitleaks runs in CI. |
| D6 | SBOM / signed images | No | Deferred until there is a registry and a consumer. |
| D7 | CSP | Yes | Enforced by default; no inline scripts; `CSP_REPORT_ONLY=true` is the emergency switch. |
| D8 | CSRF | Yes | Django CSRF middleware; cookies are `Secure` in production. |
| D9 | XSS / SQL injection | Yes | Django templates auto-escape; ORM parameterisation; CSP reduces script injection impact. |
| D10 | SSRF | Partial | Connected-account and outbound host checks block loopback/metadata targets; review custom integrations separately. |
| D11 | File uploads | Partial | Uploads go through the storage service with key validation; photos are re-encoded. No antivirus scanner. |
| D12 | Webhook signing | Yes | Webhook deliveries are signed; delivery attempts and failures are recorded. |
| D13 | Abuse / send limits | Yes | 100 messages/hour per login and 40/hour per login and recipient domain by default; API daily caps; campaigns have separate pacing and bounce guards. |
| D14 | Penetration test | No | Not commissioned. |
| D15 | Bug bounty | No | No paid bounty. |
| D16 | Vulnerability disclosure | Yes | Private GitHub reporting; targets in `SECURITY.md`: acknowledge 3 working days, assess 7 days, critical fix 7 days, high fix 30 days. |
| D17 | Supported versions | Partial | Only the latest release receives fixes. There is no long-term-support branch. |
| D18 | Security headers | Yes | HSTS, CSP, referrer policy, cross-origin opener policy, secure cookies in production. |
| D19 | Admin interface | Partial | Django admin is staff-only and behind the console session/MFA middleware; it is not a separate public authentication path. |

## E. Operations, resilience and logging

| # | Question | Answer | Detail / evidence |
|---|---|---|---|
| E1 | Deployment unit | Yes | Docker Compose on one Linux VPS. |
| E2 | OS hardening | Partial | The installer applies baseline entry-point rules and a firewall health check; OS patching and cloud security groups remain the customer's responsibility. |
| E3 | Network exposure | Yes | Inbound 25 (SMTP), 80/443 (HTTP/HTTPS), 465/587 (submission), 993 (IMAPS), and optionally 110/143/995 (POP3/IMAP). DNS 53 where authoritative. Prefer closing legacy ports that are not used; System health reports entry-point drift. |
| E4 | Application updates | Yes | `make update` takes a database snapshot, pulls the release, migrates, restarts and rolls back on failure. |
| E5 | Rollback | Yes | Automatic on a failed update; documented manual path. |
| E6 | Monitoring | Partial | System health, health-check metrics, `/api/metrics` Prometheus text, audit-chain verification. No built-in paging or SIEM connector. |
| E7 | Logging | Partial | Container logs, mail/delivery logs and audit events. Retention of container logs depends on the host's configuration. |
| E8 | Audit trail | Yes | Administrative actions recorded with actor, action, detail, severity and timestamp; 365-day retention. |
| E9 | Audit integrity | Partial | SHA-256 hash chain with daily verification and `verify_audit_chain`; detects row edits/removals. It is tamper-evident, not immutable storage. |
| E10 | Audit export | Yes | JSONL/CSV export from the database with the chain head; `audit.view` API scope. |
| E11 | Alerting | Partial | Health checks and metrics expose the signals; the customer must connect paging/monitoring. |
| E12 | On-call | No | No 24/7 rota. |
| E13 | Incident response | Partial | Security reporting targets and an operational recovery runbook; no formal customer-facing IR plan or status page. |
| E14 | Breach notification | `[DPA TERM]` | To be agreed in the DPA; no 24/7 capability. |
| E15 | Forensics | Partial | Audit export, application logs and host access; the customer controls the host and must preserve evidence. |
| E16 | Capacity | Partial | Vertical scaling only; `capacity_probe.py` exists but **no production-size measurement has run**. |
| E17 | High availability | No | Single host. No active-active, failover or multi-region. |
| E18 | DR runbook | Yes | `docs/dr-runbook.md`. |
| E19 | DR drill | No | Not run. The RTO target is unmeasured. |
| E20 | Backup restore test | Partial | Weekly restore-test tooling; execution depends on the operator. |

## F. Compliance and privacy

| # | Question | Answer | Detail / evidence |
|---|---|---|---|
| F1 | GDPR role | Partial | Customer is controller; ScopeMail is not a processor in the self-hosted model. Assisted/managed services change this. DPA template in `04`. |
| F2 | DPA available | Partial | Template only; counsel review required. |
| F3 | SCCs / UK addendum | `[DPA TERM]` | Counsel decision. |
| F4 | HIPAA / BAA | No | Not offered. Do not accept PHI without a separate review. |
| F5 | PCI DSS | N/A | The application does not handle card data. Any payment processing is through `[PAYMENT PROCESSOR]`. |
| F6 | SOC 2 report | No | Readiness mapping only. |
| F7 | ISO 27001 | No | No certificate. |
| F8 | Export controls | `[PLACEHOLDER]` | Not assessed. |
| F9 | Accessibility | `[PLACEHOLDER]` | Not assessed against WCAG. |
| F10 | Records retention | Partial | Audit/telemetry/backup retention as in B8; no mailbox-level policy. |
| F11 | Legal hold / eDiscovery | No | Not built. |
| F12 | Data-subject requests | Partial | Administrators can delete accounts and export audit data; no automated subject-access or erasure workflow across mail and backups. |
| F13 | Data processing locations | Yes | Customer-selected; no ScopeMail default. |

## G. Supply chain and assurance

| # | Question | Answer | Detail / evidence |
|---|---|---|---|
| G1 | Open source | Yes | MIT; public source; upstream `ifinsta/ifinmail` credited. |
| G2 | Build reproducibility | Partial | Hashed dependency lock and container build; no reproducible-build attestation. |
| G3 | CI/CD | Yes | GitHub Actions: backend tests, audit, type/lint, Compose, gitleaks, shellcheck. Branch protection is **unverified** (repository setting). |
| G4 | Secrets in CI | Partial | No secrets committed; gitleaks runs. Release/publishing credentials, if any, are repository secrets. |
| G5 | Third-party code review | No | No independent security review of the full codebase. |
| G6 | Pen test remediation | No | No test, therefore no remediation report. |
| G7 | Evidence pack | Partial | `docs/enterprise-evidence/` contains templates; drill, capacity and pentest records are missing. |

---

## H. Deferred features — do not promise

| Feature | Status | Trigger to build |
|---|---|---|
| SSO/OIDC/SAML | Deferred | A signed customer requires it |
| SCIM/LDAP sync | Deferred | Customer with ~50+ mailboxes and an IdP |
| Domain-scoped roles | Deferred | Multi-domain customer with delegated administration |
| Mail retention / legal hold / erasure | Deferred | Regulated customer; needs a separate audited job |
| Automatic suspension on anomaly | Deferred | Repeated abuse despite rate limits |
| DANE/TLSA | Deferred | Receiver adoption changes |
| SBOM / signed images | Deferred | Registry and consumers exist |
| HA / multi-region | Deferred | Annual review; not a single-VPS feature |
| 24/7 support | Not staffed | On-call rota and pricing exist |

## I. Evidence index

| Claim | Evidence |
|---|---|
| Test suite | `pytest` output in `08-evidence-and-claims.md`; CI workflow `.github/workflows/ci.yml` |
| Lint/format/types | `ruff`, `mypy`; CI steps |
| Dependency audit | `requirements/prod.lock`, `pip-audit` CI step |
| Secret scan | gitleaks CI job |
| MFA, roles, sessions, step-up | `backend/apps/accounts/` tests and services |
| Audit chain | `manage.py verify_audit_chain`; audit tests |
| Backup encryption / off-site / key escrow | `provisioning/scripts/backup_*.sh`; `docs/enterprise-slo.md` |
| DR runbook | `docs/dr-runbook.md` |
| Risk register | `docs/risk-register.md` |
| Secrets map | `docs/secrets-map.md` |
| SOC 2 mapping | `docs/enterprise-readiness-proposal.md` §9 |
| Known gaps | `docs/enterprise-readiness-proposal.md` §§3–6 |

## J. Attestation

Prepared by: `[SIGNATORY]` · Date: 2026-12-10
This questionnaire is accurate to the best of the maintainer's knowledge for the stated baseline.
It is not a warranty. Any statement that differs from this document requires a written update and
owner approval.

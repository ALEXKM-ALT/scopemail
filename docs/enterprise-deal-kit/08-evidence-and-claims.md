# 08 — Evidence and claims

**Purpose:** make every customer-facing claim traceable, and make the gaps impossible to forget.
**Baseline:** release candidate `v0.1.0` (untagged) · **Verified locally:** 2026-12-10 · **Owner:** `[SIGNATORY]`

> A claim without a command, a document or a dated record is marketing. This file is how ScopeMail
> keeps the difference.

---

## 1. Claim ladder

| Level | Wording allowed | Requirement |
|---|---|---|
| **3.5 / 5** | "Self-assessed at 3.5/5 against the rubric in the readiness proposal" | Current state |
| **4.0 / 5** | "Self-assessed at 4.0/5" | Rebuild drill **and** capacity statement recorded in `docs/enterprise-evidence/` |
| **4.5 / 5** | "Self-assessed at 4.5/5 with independent review" | Pen test **and** independent DR/backup or SOC 2 readiness review, with fixes filed |
| **Certified** | "SOC 2 / ISO 27001 certified" | An actual report/certificate from an accredited auditor |

Do not round up. "Almost 4" is 3.5. "Enterprise-grade" is not a level.

---

## 2. Claims register

| Claim | Status | Evidence | Allowed wording |
|---|---|---|---|
| Self-hosted mail platform | **Yes** | Compose stack, README, live install | "Runs on one Linux VPS you control" |
| SMTP/IMAP, spam filtering, DKIM/SPF/DMARC/MTA-STS | **Yes** | Postfix/Dovecot/Rspamd configs, tests | List the protocols; do not add "full Microsoft 365 parity" |
| TLS 1.2+ and HSTS in production | **Yes** | `production.py`, security page | "TLS 1.2+; HSTS enabled in production" |
| DNSSEC where authoritative | **Yes** | DNS service, health checks | "DNSSEC when the server runs DNS" |
| MFA (TOTP), passkeys, recovery codes | **Yes** | Accounts services/tests | "MFA and passkeys are built in" |
| MFA enforced | **Conditional** | `MFA_ENFORCEMENT`; new installs set `required` | "Required on new installs; existing installs must switch it on" |
| RBAC | **Yes (global)** | Three seeded roles + permissions | "Three roles; global to the deployment" |
| SSO / SCIM / LDAP | **No** | Deferred register | "Not available today" |
| Hash-chained audit trail | **Yes** | Audit service, `verify_audit_chain`, tests | "Tamper-evident audit chain; not immutable storage" |
| Audit retention 365 days | **Yes (default)** | `AUDIT_RETENTION_DAYS` | "365 days by default, minimum 30" |
| Encrypted backups | **Conditional** | GPG scripts; new installs `BACKUP_ENCRYPT=true` | "Encrypted backups on new installs; verify existing installs" |
| Off-site backup | **Conditional** | SSH script, health check | "Built in; the operator must configure a target" |
| Backup key escrow | **Yes** | `make backup-key`, proof | "Exported and proven; keep it off the server" |
| Restore tested | **Partial** | Weekly restore tooling | "Tooling exists; the operator's schedule determines the evidence" |
| RPO ≤ 24 h | **Target** | Daily backup | "Target RPO ≤ 24 h" |
| RTO ≤ 4 h | **Target, unmeasured** | DR runbook | "Target RTO ≤ 4 h; the drill has not run" |
| 99.5% console availability | **Internal objective** | `enterprise-slo.md` | "Internal objective, not an SLA" |
| HA / multi-region | **No** | Architecture | "Single host; no HA" |
| Capacity statement | **No** | Probe exists | "Not measured" |
| SOC 2 | **No report** | Readiness mapping | "SOC 2-oriented readiness mapping; no report" |
| ISO 27001 | **No** | — | "No certificate" |
| Penetration test | **No** | — | "Not commissioned" |
| GDPR DPA | **Template** | `04-dpa-and-subprocessors.md` | "DPA template; counsel review required" |
| HIPAA/BAA | **No** | — | "Not offered" |
| PCI DSS | **N/A** | No card data in app | "No card data; payments via processor" |
| Legal hold / journaling | **No** | Deferred | "Not built" |
| Mailbox-level retention | **No** | Deferred | "Not built" |
| Built-in migration wizard | **No** | — | "IMAP migration assistance, no wizard" |
| 24/7 support | **No** | No rota | "Business-hours support; 24/7 not staffed" |
| MIT licence | **Yes** | `LICENSE` | "MIT" |
| Hashed dependencies | **Yes** | `requirements/prod.lock` | "SHA-256 pinned" |
| Weekly dependency audit | **Yes** | CI schedule | "Weekly `pip-audit` in CI" |
| Secret scan | **Yes** | gitleaks CI job | "gitleaks in CI" |
| CI green | **Local only** | See §3 | "Local checks pass; GitHub CI has not run for this baseline" |
| Production-proven at scale | **No** | No capacity measurement | "Release candidate for single-host deployments" |

---

## 3. Evidence status (2026-12-10)

| Check | Result | Where |
|---|---|---|
| Test suite | **2,277 passed, 64 skipped** in 684 s | Local `pytest --reuse-db -n auto -q --cov=backend` |
| Coverage gate | **70% required**; measured **85.52%** on 2026-12-10 | `pyproject.toml`; local run and CI step |
| Ruff lint | **Clean** (746 backend files) | Local + CI |
| Ruff format | **Clean** | Local + CI |
| Strict mypy | **Clean** (API/storage scope) | Local + CI |
| Django deploy check | **Exit 0**, 5 warnings under `testing` settings | Local + CI |
| Webmail build | **Succeeds** | Local `npm run build` |
| `pip-audit` | **Not run locally** | CI on change + weekly |
| gitleaks | **Not run locally** | CI |
| Compose validation | **Not run locally** (no Docker) | CI |
| shellcheck | **Not run locally** | CI |
| Rebuild drill | **Missing** | `docs/enterprise-evidence/` |
| Capacity statement | **Missing** | `docs/enterprise-evidence/` |
| Penetration test | **Missing** | `docs/enterprise-evidence/` |
| SOC 2 / ISO report | **Missing** | — |
| Branch protection requires CI | **Unverified** | GitHub settings |
| Public release tag | **None** | Git |
| `ifinsta/scopemail` GitHub repository | **Did not exist at last check (404)** | GitHub API |
| Git history | **Initial commit created** (2026-12-10) | Local repository |

### Release blockers that are not code

1. **The install URLs point at `ifinsta/scopemail`, which does not exist.** The README one-liners
   and `UPDATE_REPO` default will 404 until the repository is created and pushed.
2. **No release tag.** The initial commit exists locally, but no `v0.1.0` tag is created; a release
   cannot be reproduced from a tag until the repository is pushed and tagged.
3. **CI has never run on GitHub.** Local green is necessary, not sufficient.
4. **DR drill, capacity test and pen test are external.** They need a second host, a staging host
   and an auditor.

---

## 4. Verification commands

Run these from the repository root on the release candidate.

### Backend

```bash
python -m pytest -q --cov=backend --cov-report=term
ruff check backend/
ruff format --check backend/
mypy
DJANGO_SETTINGS_MODULE=backend.config.settings.testing python manage.py check --deploy
python manage.py verify_audit_chain
```

On Windows, use `.venv\Scripts\python.exe` and the equivalent PowerShell commands; the results must
be the same.

### Supply chain and packaging

```bash
pip-audit -r requirements/prod.lock --disable-pip
gitleaks detect --source . --no-banner
docker compose --env-file provisioning/.env -f provisioning/docker/docker-compose.yml config --quiet
shellcheck -S warning provisioning/scripts/*.sh provisioning/docker/*/entrypoint.sh provisioning/docker/*/*.sh
```

### Deployment evidence

```bash
make version
make backup-key          # export + prove the key
make offsite-check       # verify the far-side copy
make audit-verify        # chain intact
```

Record the output and date in `docs/enterprise-evidence/release-<version>.md`.

---

## 5. Forbidden claims

| Never say | Why |
|---|---|
| "SOC 2 compliant / certified" | No report |
| "ISO 27001 certified" | No certificate |
| "Pen tested" | No independent test |
| "99.99% uptime" | No HA, no SLA |
| "24/7 support" | No rota |
| "Fully encrypted at rest" | Mail volumes and DKIM keys rely on host disk protection |
| "Enterprise-grade security" | Vague; use the specific control and its evidence |
| "Unlimited scale" | Capacity unmeasured; single host |
| "SSO included" | Not built |
| "Legal hold included" | Not built |
| "GDPR certified" | No such certification; DPA template only |
| "Zero downtime updates" | Updates restart services; rollback exists |
| "Production-proven at 1,000+ mailboxes" | No capacity statement |
| "We will never have a breach" | No system can promise this |

---

## 6. Refresh process

| When | What |
|---|---|
| Every release | Re-run §4; update §3, the date and the test/coverage numbers |
| After a security fix | Re-check the claims register; update the questionnaire and risk register |
| After the DR drill | Update RTO/RPO wording; move 3.5 → 4.0 only when both drill and capacity are filed |
| After a pen test | File the report and fixes; update the application-security claim |
| After a new subprocessor | Update `04` Schedule B before processing starts |
| Quarterly | Re-read this file; delete claims that no longer have evidence |

**Rule:** if a claim cannot be refreshed in 15 minutes, it is too vague or too strong. Rewrite it.

---

## 7. Approval

| Role | Name | Date |
|---|---|---|
| Maintainer / signatory | `[SIGNATORY]` | `[DATE]` |
| Security reviewer (internal) | `[NAME]` | `[DATE]` |
| Counsel (DPA/SLA) | `[NAME]` | `[DATE]` |

This register is the single source of truth for what may be said about the baseline. A slide, email
or proposal that contradicts it must be corrected before it is sent.

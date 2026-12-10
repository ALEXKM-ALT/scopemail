# Release checklist

**Use for every ScopeMail release.** A release is not "done" because the tests pass locally; it is
done when the artifact is tagged, CI has run, the deploy is verified and the evidence is filed.

**Current release:** `v0.1.0` · **Prepared:** 2026-12-10 · **Owner:** `[SIGNATORY]`

---

## 0. Current blockers (2026-12-10)

These must be closed before calling `v0.1.0` public:

- [ ] Create the `ifinsta/scopemail` GitHub repository. It returned 404 at the last check, but the
      README install one-liners and `UPDATE_REPO` point at it.
- [ ] Add the repository as `origin` and push `main`.
- [ ] Let GitHub Actions run the full CI workflow and make it green.
- [ ] Create and push the `v0.1.0` tag.
- [ ] Verify branch protection requires the CI workflow before merge.
- [ ] Deploy to a staging host and run the smoke tests in §4.
- [ ] File the release evidence in `docs/enterprise-evidence/release-v0.1.0.md`.

DR drill, capacity test and penetration test remain external blockers for the 4.0/4.5 claims; they
do not block a 3.5 self-assessed release, but they do block enterprise claims above 3.5.

---

## 1. Before the commit

- [ ] `CHANGELOG.md` has a dated entry for the release.
- [ ] `make version` reports the intended version.
- [ ] `LICENSE` is present and matches the README.
- [ ] No `.env`, key, token or customer data is staged (`git status`, `git diff --cached`).
- [ ] `docs/enterprise-deal-kit/` placeholders are intentional; no bracket is in a customer-facing
      file that is about to be sent.
- [ ] Migration files are committed; no model change lacks a migration.

## 2. Local quality gates

Run from a clean environment:

```bash
python manage.py check
DJANGO_SETTINGS_MODULE=backend.config.settings.testing python manage.py check --deploy
python -m pytest --reuse-db -n auto -q
python -m pytest --reuse-db -n auto -q --cov=backend --cov-report=term   # gate: fail_under = 70
ruff check backend/
ruff format --check backend/
mypy
```

On PowerShell, set the variable first:
`$env:DJANGO_SETTINGS_MODULE='backend.config.settings.testing'`.

- [ ] All pass.
- [ ] Webmail builds: `cd modules/webmail && npm run build`.
- [ ] No new warnings that indicate a real problem (the five `check --deploy` warnings under the
      `testing` settings are expected; production settings set HSTS, SSL redirect and secure
      cookies).
- [ ] On the deployed host, run the deploy check inside the API container with production settings:
      `docker compose exec api python manage.py check --deploy`. It should report no issues.

## 3. Supply chain and packaging

```bash
pip-audit -r requirements/prod.lock --disable-pip
gitleaks detect --source . --no-banner
docker compose --env-file provisioning/.env -f provisioning/docker/docker-compose.yml config --quiet
shellcheck -S warning provisioning/scripts/*.sh provisioning/docker/*/entrypoint.sh provisioning/docker/*/*.sh
```

- [ ] No known critical/high vulnerability without a documented exception.
- [ ] No secret detected.
- [ ] Compose config valid.
- [ ] Shell scripts clean.

## 4. Staging smoke test

- [ ] Install from the release artifact on a fresh host (not the dev machine).
- [ ] `make version` matches the tag.
- [ ] System health: MFA, off-site backup, backup key, certificate, queue.
- [ ] Send and receive a test message; check DKIM/SPF/DMARC/MTA-STS externally.
- [ ] Create/disable a mailbox; confirm the login stops working.
- [ ] `make audit-verify` prints `Audit chain intact.`
- [ ] `make backup-key` proves the escrowed key.
- [ ] `make offsite-check` verifies the far-side copy.
- [ ] Restore one mailbox or file on a scratch host; record the time.
- [ ] `make rollback` path is documented and, if safe, tested on staging.

## 5. Git and CI

- [ ] Commit with a clear message.
- [ ] Push `main`.
- [ ] CI backend job green (tests, coverage, audit, mypy, ruff, format).
- [ ] CI compose, secrets and shell jobs green.
- [ ] Tag `v0.1.0` and push the tag.
- [ ] Draft release notes from `CHANGELOG.md`; do not overclaim.
- [ ] Branch protection requires CI; no direct pushes to `main` for release changes.

## 6. Deploy

- [ ] Take a database snapshot and verify the latest backup.
- [ ] Run `make update`.
- [ ] Verify `make version`, System health and mail flow.
- [ ] Verify the audit chain.
- [ ] Watch logs and queue for 30 minutes.
- [ ] If health is not green, roll back and file the reason.

## 7. After the release

- [ ] File `docs/enterprise-evidence/release-v0.1.0.md` with the commands, dates and results.
- [ ] Update `docs/enterprise-deal-kit/08-evidence-and-claims.md` with the release number, CI run
      and coverage.
- [ ] Update the public changelog if the site reads `CHANGELOG.md` (it does).
- [ ] Announce only the claims allowed in `08`.
- [ ] Schedule the next dependency-audit review and the quarterly drill.

## 8. Rollback criteria

Roll back if any of these is true after deploy:

- Mail cannot be sent or received for a test domain.
- The console is unavailable for more than five minutes.
- A migration fails or the audit chain does not verify.
- Certificate or DNS health is critical.
- A security regression is suspected.

The update script rolls back automatically on a failed migration/restart; a manual rollback follows
the runbook. Record the incident and the fix before retrying.

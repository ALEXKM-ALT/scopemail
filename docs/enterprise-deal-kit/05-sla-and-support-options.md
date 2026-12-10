# 05 — SLA and support options

> **Proposed terms — not yet approved.** Today the product is community-supported with **no SLA**.
> Everything in the "Business" and "Enterprise" columns is an option for the owner to approve and
> staff, not a current commitment. Do not quote a response target or a credit until the owner signs
> off and the rota exists.

**Prepared:** 2026-12-10 · **Owner:** `[SIGNATORY]`

---

## 1. The honest baseline

- Community support is best effort through the public issue tracker.
- Security reports have targets in `SECURITY.md`: acknowledge in 3 working days, assess in 7, fix
  critical in 7, fix high in 30.
- The internal availability objective is **99.5% console availability per month on a single host**.
  It is not a contractual SLA.
- There is no 24/7 on-call, no status page and no guaranteed restoration time.
- RPO target ≤ 24 h; RTO target ≤ 4 h. **Neither has been measured** in a rebuild drill.

## 2. Support tiers

| | Community | Business (proposed) | Enterprise (proposed) |
|---|---|---|---|
| Price | Free | `[PRICE]` / year | `[PRICE]` / year |
| Channel | Public issues | `[ENTERPRISE CONTACT]` + private ticket | Named contact + private ticket + scheduled call |
| Hours | Best effort | `[SUPPORT HOURS]`, business days | `[SUPPORT HOURS]`, extended |
| P1 first response | None | `[RESPONSE TARGET]` | `[RESPONSE TARGET]` |
| P2 first response | None | `[RESPONSE TARGET]` | `[RESPONSE TARGET]` |
| P3 first response | None | `[RESPONSE TARGET]` | `[RESPONSE TARGET]` |
| Onboarding | Docs | Remote session | Assisted deployment + training |
| Upgrade help | Self-service | Assisted window | Assisted + rollback rehearsal |
| Health check | Self-service | Annual | Quarterly |
| Security questionnaire | This kit | Review call | Evidence walkthrough |
| DR drill facilitation | No | Add-on | Remote facilitation included |
| SLA credits | No | No | `[SLA CREDIT]` after approval |

**Not offered:** 24/7 support, a dedicated account team, a 15-minute P1 response, or a guarantee
that a single-host failure restores within an hour. If a buyer needs those, the deal requires a
different operating model, not a discount.

## 3. Service-level objectives (internal, from `docs/enterprise-slo.md`)

| Signal | Objective | Alert |
|---|---|---|
| Console availability (single host) | ≥ 99.5% monthly | Health check failing > 5 min |
| RPO (daily encrypted backup) | ≤ 24 h | Backup age > 25 h = CRITICAL |
| Off-site copy | Verified copy ≤ 30 h old | System health "Off-site backup" error |
| Backup key | Exported and proven | Health warns until `make backup-key` |
| RTO (manual rebuild) | ≤ 4 h **target, unmeasured** | Drill not run |
| Certificate expiry | Renew > 30 days before expiry | < 30 d WARN, < 7 d CRITICAL |
| Queue depth | Drain < 15 min | > 50 WARN, > 200 CRITICAL |

These are objectives, not guarantees. A contractual SLA would need a measurement source, an
exclusion list, a credit mechanism and a person on call. Only the first two exist.

## 4. Severity definitions

| Severity | Definition | Examples |
|---|---|---|
| **P1 — Critical** | Mail flow or console is down for the customer; data loss or a security incident is suspected | Inbound mail rejected for all users; console unavailable; suspected compromise; backup key lost |
| **P2 — High** | A major function is degraded; a workaround exists | One domain cannot send; MFA enrollment broken; off-site backup failing; certificate expiring |
| **P3 — Normal** | A non-critical defect or question | UI issue; a single mailbox problem; documentation question |
| **P4 — Low** | Enhancement request or cosmetic issue | Feature request; wording; minor styling |

Severity is set by the responder using impact and urgency, not by the requester's label. A P1
requires a reproducible symptom or a credible security report.

## 5. Support scope

**Included:**

- Defects in the supported release.
- Configuration guidance for the documented stack.
- Upgrade assistance and rollback guidance.
- Security-questionnaire support and evidence walkthrough.
- Backup/restore and DR-drill facilitation (tier-dependent).

**Excluded:**

- Operating-system, cloud, network, DNS registrar and provider issues.
- Custom code, integrations or plugins outside the documented extension points.
- Data recovery from a lost backup key or a host with no backup.
- Mailbox content recovery, legal hold, eDiscovery or forensic analysis.
- Bulk-sender limit increases without a review.
- Unsupported versions or modified deployments.
- Training beyond the purchased sessions.
- Anything requiring 24/7 coverage.

## 6. Customer responsibilities

To receive support, the customer must:

1. Run a supported release and provide `make version`.
2. Provide a clear description, timeline, affected users/domains and relevant non-secret logs.
3. Grant remote access only through an approved method, for a defined window, with least privilege.
4. Keep the host, cloud account, DNS and backup target under its control.
5. Not send passwords, API keys, private keys or message contents in a ticket.
6. Apply critical security updates within the agreed window.

## 7. Escalation

| Step | Business | Enterprise |
|---|---|---|
| 1 | `[ENTERPRISE CONTACT]` ticket | Named contact ticket |
| 2 | `[ESCALATION CONTACT]` after `[TIME]` | `[ESCALATION CONTACT]` after `[TIME]` |
| 3 | Owner review | Owner review + scheduled call |

Escalation does not change the severity or create a 24/7 obligation unless the contract says so.

## 8. Maintenance and changes

- Planned maintenance is announced `[NOTICE]` days ahead where practical.
- Security updates may be applied with shorter notice.
- The customer chooses its update window in the self-hosted model.
- ScopeMail may change the supported version policy with `[NOTICE]` days' notice.

## 9. Reporting

Business and Enterprise support include `[REPORT FREQUENCY]` reporting:

- tickets opened/closed by severity;
- response and resolution times against targets;
- availability and backup/off-site status (from the customer's health data, if shared);
- open risks and recommended actions.

## 10. Service credits (Enterprise only, if approved)

| Monthly availability | Credit |
|---|---|
| < 99.5% | `[CREDIT]` |
| < 99.0% | `[CREDIT]` |
| < 98.0% | `[CREDIT]` |

Credits require an approved measurement method, a claim window and exclusions. **Do not publish this
table until the owner and counsel approve it.** Credits are the exclusive remedy for missed
availability.

## 11. Exclusions from any SLA

- Customer infrastructure, cloud provider, DNS registrar, network or port-25 blocking.
- Force majeure, internet-wide outages, DDoS beyond the host's capacity.
- Customer modifications, unsupported versions, third-party plugins or integrations.
- Failure of the customer's backup target, model provider or other third party.
- Scheduled maintenance within the agreed window.
- Data loss caused by a lost backup key or a missing off-site copy.
- Incidents caused by the customer's failure to apply a critical update or follow the runbook.

## 12. Approval block

| Decision | Owner | Date |
|---|---|---|
| Business tier response targets | `[SIGNATORY]` | `[DATE]` |
| Enterprise tier response targets | `[SIGNATORY]` | `[DATE]` |
| 24/7 staffing (yes/no) | `[SIGNATORY]` | `[DATE]` |
| SLA credits and exclusions | `[SIGNATORY]` + counsel | `[DATE]` |
| Insurance covering the commitment | `[SIGNATORY]` | `[DATE]` |

Until this block is complete, the only support commitment ScopeMail can make is the community
best-effort policy in `SECURITY.md`.

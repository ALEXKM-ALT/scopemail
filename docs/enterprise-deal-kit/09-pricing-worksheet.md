# 09 — Pricing worksheet

> **Internal only. Do not send this file to a customer.** It contains cost assumptions and margin
> rules, not an offer. Share a customer-facing quote only after the owner approves it.

**Owner:** `[SIGNATORY]` · **Updated:** 2026-12-10 · **Currency:** `[CURRENCY]`

---

## 1. What is being priced

The software is MIT-licensed and free. A paid deal sells:

- assisted deployment and onboarding;
- a support retainer with response targets;
- managed operations (only when the rota exists);
- training, migration assistance, DR-drill facilitation and security-review support;
- custom development under a separate SOW.

Never price "the enterprise edition" — there is no different binary.

---

## 2. Cost inputs

Fill these in before quoting. If a number is unknown, use a conservative range and mark it.

| Cost | Monthly / annual | Notes |
|---|---|---|
| VPS (production) | `[COST]` | Customer-paid in model A; ScopeMail-paid in model C |
| Backup storage / off-site target | `[COST]` | Customer-paid in model A |
| Domain / DNS | `[COST]` | Customer-paid |
| Monitoring / paging | `[COST]` | Customer-paid or ScopeMail-paid |
| Payment processing fee | `[PERCENT]` + `[FIXED]` | Per transaction |
| Accounting / invoicing | `[COST]` | |
| Insurance | `[COST]` | Required before any SLA |
| Legal review (DPA/SLA) | `[COST]` | One-time, amortise over deals |
| Support hours | `[HOURS]` × `[RATE]` | The biggest variable |
| Onboarding hours | `[HOURS]` × `[RATE]` | Per deal |
| Contingency | `[PERCENT]` | Recommend 15–25% |
| Tax | `[PERCENT]` | Jurisdiction-specific |

---

## 3. Capacity model

One support person cannot cover an unlimited number of customers. Set a hard ceiling before selling.

| Tier | Accounts per support person | Assumption |
|---|---|---|
| Community | Unlimited (best effort) | No response commitment |
| Business | `[N]` | Business-hours, routine questions |
| Enterprise | `[N]` | Named contact, scheduled calls, quarterly health checks |
| 24/7 | `[N]` | Requires a rota of at least `[N]` people; not available today |

If a deal would exceed the ceiling, either hire/contract or decline the tier. Do not sell past the
ceiling and hope.

---

## 4. Price book (owner to complete)

| Item | List price | Floor | Unit |
|---|---|---|---|
| Business support | `[PRICE]` | `[FLOOR]` | per year |
| Enterprise support | `[PRICE]` | `[FLOOR]` | per year |
| Assisted deployment | `[PRICE]` | `[FLOOR]` | one-time |
| Onboarding + training | `[PRICE]` | `[FLOOR]` | one-time |
| Migration assistance | `[PRICE]` | `[FLOOR]` | per project |
| DR-drill facilitation | `[PRICE]` | `[FLOOR]` | per drill |
| Health check | `[PRICE]` | `[FLOOR]` | per review |
| Custom development | `[RATE]` | `[RATE]` | per day |
| Managed dedicated instance | `[PRICE]` | `[FLOOR]` | per month — **not offerable yet** |
| Pilot | `[PRICE]` | `[FLOOR]` | per `[PILOT LENGTH]` |

---

## 5. Margin formula

```
Annual revenue
  − infrastructure and third-party costs
  − support hours × loaded hourly cost
  − onboarding hours × loaded hourly cost
  − payment fees
  − insurance/legal allocation
  − contingency
  = gross margin

Gross margin % = gross margin / annual revenue
```

**Minimums (recommended, owner to confirm):**

- Business tier: ≥ `[MARGIN]`% gross margin in year one.
- Enterprise tier: ≥ `[MARGIN]`% after the named-contact time.
- Assisted deployment: ≥ `[MARGIN]`% and priced by estimated hours, not a flat guess.
- Custom development: never below `[RATE]` per day; scope creep is billed.

A deal below the floor needs the owner's written approval and a reason (reference, case study,
strategic account). "They asked" is not a reason.

---

## 6. Worked example (symbolic)

| Line | Value |
|---|---|
| Business support price | `[PRICE]` |
| Support hours used | `[HOURS]` |
| Loaded hourly cost | `[RATE]` |
| Infrastructure/third-party | `[COST]` |
| Payment/insurance/legal allocation | `[COST]` |
| Gross margin | `[PRICE] − ([HOURS] × [RATE]) − [COST]` |
| Margin % | `[MARGIN]%` |

If the result is below the floor, reduce scope (fewer calls, no annual health check), raise the
price, or decline the tier. Do not silently absorb the hours.

---

## 7. Deal desk rules

1. **Discounts** require owner approval; the floor is in §4.
2. **Multi-year** deals may discount `[PERCENT]` for a 2-year term and `[PERCENT]` for 3 years, paid
   annually in advance.
3. **Payment terms** default to `[PAYMENT TERMS]`; late payment pauses support, not mail.
4. **Pilots** are paid unless the owner approves a free pilot with a written end date and success
   criteria.
5. **Scope** is written down. "Help with migration" is a deliverable with hours, not an infinite
   promise.
6. **24/7** is not sold until the rota exists.
7. **SLA credits** are not offered until counsel approves the mechanism and insurance covers it.
8. **Taxes** are added per jurisdiction; do not quote a gross figure without stating tax treatment.
9. **Currency** is stated on every quote; FX risk is the seller's unless the contract says otherwise.
10. **Reference/case study** rights are optional and require written customer approval.

---

## 8. Common pricing mistakes

| Mistake | Consequence | Fix |
|---|---|---|
| Pricing support at an hourly rate without counting triage/context switching | Margin disappears | Use loaded cost × 1.5–2 for retainer capacity |
| Free unlimited pilots | Endless evaluation, no decision | Paid pilot with success criteria and an end date |
| Flat assisted deployment without a discovery call | Scope creep on DNS/migration | Estimate hours after discovery; change order for extras |
| Discounting to match a hosted provider | Support burden exceeds revenue | Compare total cost, not sticker price |
| Selling 24/7 without a rota | Burnout, missed commitments | Decline or staff it |
| Ignoring payment/insurance/legal costs | False margin | Include them in §2 |
| Quoting before qualification | Wrong tier, wrong scope | Use `01` and `06` first |

---

## 9. Review

Review this worksheet quarterly and after every deal:

- actual support hours vs. estimate;
- actual onboarding hours vs. estimate;
- incidents and credits;
- margin by tier;
- capacity ceiling.

Update the price book and floors with evidence, not optimism.

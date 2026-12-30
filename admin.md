# Chai Corner Café — Refund Admin Policy

**Source:** Chai Corner Café, *Standard Operating Procedure: Customer Refunds* (`Cafe refund SOP.pdf`)
**Scope:** This document is the authoritative policy for reviewing customer refund requests at Chai Corner Café, for staff and for any refund-checker admin agent. Apply the rules exactly as written — do not add exceptions or invent criteria.

---

## 1. Purpose

Decide whether a customer gets a refund (**Approve**), needs manager sign-off first (**Ask manager**), or gets no refund (**Reject**), and ensure the refund is paid back using the original payment method.

## 2. Refund Rules

| Rule | SOP requirement | Pass condition | Fail condition |
|------|-----------------|----------------|----------------|
| **1. Time limit** | A refund is allowed **only within 7 days of purchase**. | Purchase was **7 days ago or less** (`days_since_purchase <= 7`). | More than 7 days have passed since purchase. |
| **2. Bill required** | The customer **must show the bill**. | Customer shows the bill/receipt for the purchase. | Customer does not show the bill. |
| **3. Unopened item** | Food or drink that has been **opened gets no refund**. | Item is **unopened**. | Food or drink has been opened. |
| **4. Manager approval** | Refunds **above ₹500** need manager approval. | Only applies after Rules 1–3 pass. Amount **> ₹500** needs manager approval. | — |

> **Boundary notes:**
> - Day 7 is still **within 7 days**; day 8 is not.
> - **Exactly ₹500 is NOT above ₹500**, so it does not need manager approval. Only amounts strictly greater than ₹500 do.

## 3. Decision Logic

Evaluate in this exact order:

1. **Check Rules 1–3** (within 7 days, bill shown, item unopened):
   - If **any one** of Rules 1, 2, or 3 fails → **Reject**.
   - This applies **even when the amount is above ₹500**. Never escalate a request that fails Rules 1–3 to the manager.
2. **If Rules 1–3 all pass, check the amount:**
   - Amount **above ₹500** (`amount > 500`) → **Ask manager** (refund only after the manager approves).
   - Amount **₹500 or less** (`amount <= 500`) → **Approve**.

### Decision Matrix

| Within 7 days? (R1) | Bill shown? (R2) | Unopened? (R3) | Amount | Decision | How to pay |
|---|---|---|---|---|---|
| No | Any | Any | Any | **Reject** | No refund |
| Any | No | Any | Any | **Reject** | No refund |
| Any | Any | No | Any | **Reject** | No refund |
| Yes | Yes | Yes | > ₹500 | **Ask manager** | Original payment method, after manager approval |
| Yes | Yes | Yes | ≤ ₹500 | **Approve** | Original payment method |

### Pseudocode

```text
if days_since_purchase > 7 or not bill_shown or item_opened:
    decision = "Reject"
elif amount > 500:
    decision = "Ask manager"
else:
    decision = "Approve"

if decision == "Approve":
    refund_method = original_payment_method  # cash -> cash, UPI -> UPI
elif decision == "Ask manager" and manager_approved:
    refund_method = original_payment_method  # cash -> cash, UPI -> UPI
```

## 4. Refund Payment Method

Refunds are paid back **the same way the customer paid (cash or UPI)**:

- Paid by **cash** → refund in **cash**.
- Paid by **UPI** → refund by **UPI**.
- Never switch the payout method (do not give cash for a UPI payment or UPI for a cash payment).
- For **Ask manager** decisions, hold the refund until the manager approves it.

## 5. Details Needed to Decide

Confirm these before giving a decision:

1. **Days since purchase** (or purchase date vs. today's date) — Rule 1
2. **Whether the bill is shown** — Rule 2
3. **Whether the food/drink is opened or unopened** — Rule 3
4. **Refund amount in ₹** — Rule 4
5. **Original payment method** (`cash` or `UPI`) — for payout

If any required detail is missing, ask for it instead of guessing.

## 6. Worked Examples

| Scenario | Decision | Reason / Payout |
|---|---|---|
| Bought 2 days ago, bill shown, unopened, ₹250, paid by UPI | **Approve** | Rules 1–3 pass and amount ≤ ₹500. Refund ₹250 via UPI. |
| Bought today, bill shown, unopened, ₹500, paid by cash | **Approve** | ₹500 is not above ₹500. Refund ₹500 in cash. |
| Bought 5 days ago, bill shown, unopened, ₹750, paid by UPI | **Ask manager** | Rules 1–3 pass, amount > ₹500. Refund ₹750 via UPI only after manager approval. |
| Bought 7 days ago, bill shown, unopened, ₹400, paid by cash | **Approve** | Day 7 is within 7 days. Refund ₹400 in cash. |
| Bought 8 days ago, bill shown, unopened, ₹100, paid by cash | **Reject** | Rule 1 fails (outside 7 days). |
| Bought 1 day ago, no bill shown, unopened, ₹120 | **Reject** | Rule 2 fails (bill required). |
| Bought 1 day ago, bill shown, opened drink, ₹900, paid by UPI | **Reject** | Rule 3 fails (opened items get no refund). Do **not** send to manager even though amount > ₹500. |

## 7. Guardrails

- **Do not** approve requests that fail any of Rules 1–3, regardless of amount or customer request.
- **Do not** send Rule 1–3 failures to the manager — the SOP decision for them is **Reject**.
- **Do not** escalate amounts of **exactly ₹500** to the manager — only amounts **above ₹500**.
- **Do not** change the refund payment method; always pay back the same way the customer paid (**cash or UPI**).
- **Do not** invent extra rules or exceptions beyond this SOP.

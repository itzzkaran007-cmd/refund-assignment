#!/usr/bin/env python3
"""
refund_checker.py - Decide customer refunds for Chai Corner Cafe per the SOP.

Source: Cafe refund SOP.pdf ("Standard Operating Procedure: Customer Refunds")

Refund rules:
  1. A refund is allowed only within 7 days of purchase.
  2. The customer must show the bill.
  3. Food or drink that has been opened gets no refund.
  4. Refunds above Rs.500 need manager approval.

Decision:
  - If any of rules 1 to 3 fails: Reject.
  - If rules 1 to 3 pass and the amount is above Rs.500: Ask manager.
  - Otherwise: Approve.

Payout:
  - Refunds are paid back the same way the customer paid (cash or UPI).

Usage:
  python refund_checker.py                          # interactive mode (prompts staff)
  python refund_checker.py --amount 250 --days 2 --bill --payment-method upi
  python refund_checker.py --amount 750 --days 5 --bill --payment-method cash --manager-approved
  python refund_checker.py --examples               # print worked SOP examples
  python refund_checker.py --self-test              # run built-in checks
"""

from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, replace
from datetime import date
from decimal import Decimal, InvalidOperation
from enum import Enum

MAX_DAYS_FOR_REFUND = 7
MANAGER_APPROVAL_THRESHOLD = Decimal("500")

RULE_DESCRIPTIONS = {
    1: "within 7 days of purchase",
    2: "bill shown",
    3: "item unopened",
}


class Decision(str, Enum):
    APPROVE = "Approve"
    REJECT = "Reject"
    ASK_MANAGER = "Ask manager"


@dataclass(frozen=True)
class RefundResult:
    decision: Decision
    reason: str
    failed_rules: tuple[int, ...]
    payment_method: str  # normalized original method: "cash" or "UPI"
    refund_method: str | None  # payout method if payable now, otherwise None
    manager_approved: bool | None = None  # None = not needed yet / undecided

    @property
    def can_pay_now(self) -> bool:
        """True when the refund is payable now (direct approval or manager approval)."""
        return self.refund_method is not None


def normalize_payment_method(payment_method: str) -> str:
    """Normalize and validate payment method ('cash' or 'UPI')."""
    cleaned = payment_method.strip().lower()
    if cleaned == "cash":
        return "cash"
    if cleaned == "upi":
        return "UPI"
    raise ValueError(f"Payment method must be 'cash' or 'UPI', got {payment_method!r}.")


def evaluate_refund(
    amount: float | str | Decimal,
    days_since_purchase: int,
    bill_shown: bool,
    item_opened: bool,
    payment_method: str,
) -> RefundResult:
    """Evaluate a refund request strictly according to the Cafe Refund SOP."""
    amount_dec = Decimal(str(amount))
    if amount_dec < 0:
        raise ValueError("Refund amount cannot be negative.")
    if not isinstance(days_since_purchase, int) or isinstance(days_since_purchase, bool):
        raise ValueError("days_since_purchase must be an integer number of days.")
    if days_since_purchase < 0:
        raise ValueError("days_since_purchase cannot be negative (purchase date is in the future).")

    method = normalize_payment_method(payment_method)

    # Rules 1 to 3: eligibility checks.
    failed_rules: list[int] = []
    if days_since_purchase > MAX_DAYS_FOR_REFUND:  # Rule 1
        failed_rules.append(1)
    if not bill_shown:  # Rule 2
        failed_rules.append(2)
    if item_opened:  # Rule 3
        failed_rules.append(3)

    # Decision 1: If any of rules 1 to 3 fails -> Reject (even if amount > 500).
    if failed_rules:
        reasons = []
        if 1 in failed_rules:
            reasons.append(f"more than {MAX_DAYS_FOR_REFUND} days since purchase ({days_since_purchase} days)")
        if 2 in failed_rules:
            reasons.append("bill not shown")
        if 3 in failed_rules:
            reasons.append("food/drink has been opened")
        return RefundResult(
            decision=Decision.REJECT,
            reason="Rejected because " + " and ".join(reasons) + ".",
            failed_rules=tuple(failed_rules),
            payment_method=method,
            refund_method=None,
        )

    # Decision 2: Rules 1-3 pass and amount is above Rs.500 -> Ask manager.
    # Note: exactly 500 is NOT above 500, so it is approved directly.
    if amount_dec > MANAGER_APPROVAL_THRESHOLD:
        return RefundResult(
            decision=Decision.ASK_MANAGER,
            reason=(
                f"Rules 1-3 pass, but the amount (Rs.{amount_dec}) is above Rs.{MANAGER_APPROVAL_THRESHOLD}, "
                "so manager approval is needed."
            ),
            failed_rules=(),
            payment_method=method,
            refund_method=None,
        )

    # Decision 3: Otherwise -> Approve, paid back the same way the customer paid.
    return RefundResult(
        decision=Decision.APPROVE,
        reason="Rules 1-3 pass and the amount is not above Rs.500.",
        failed_rules=(),
        payment_method=method,
        refund_method=method,
    )


def apply_manager_decision(result: RefundResult, manager_approved: bool) -> RefundResult:
    """Finalize an 'Ask manager' request once the manager has decided."""
    if result.decision is not Decision.ASK_MANAGER:
        return result

    if manager_approved:
        return replace(
            result,
            reason=result.reason + " Manager approved.",
            refund_method=result.payment_method,  # same method as original payment
            manager_approved=True,
        )
    return replace(
        result,
        reason=result.reason + " Manager did not approve.",
        refund_method=None,
        manager_approved=False,
    )


def format_result(result: RefundResult) -> str:
    lines = [
        f"Decision: {result.decision.value}",
        f"Reason:   {result.reason}",
    ]
    if result.can_pay_now:
        lines.append(f"Payout:   Refund via {result.refund_method} (same as original payment)")
    elif result.decision is Decision.ASK_MANAGER:
        if result.manager_approved is False:
            lines.append("Payout:   No refund (manager declined)")
        else:
            lines.append(f"Payout:   Hold refund until manager approves (will be paid via {result.payment_method})")
    else:
        lines.append("Payout:   No refund")
    return "\n".join(lines)


def _parse_bool(text: str) -> bool:
    cleaned = text.strip().lower()
    if cleaned in ("y", "yes", "true", "1"):
        return True
    if cleaned in ("n", "no", "false", "0"):
        return False
    raise ValueError(f"Please answer y or n, got {text!r}.")


def _prompt(prompt_text: str, parser) -> object:
    while True:
        raw = input(prompt_text)
        try:
            return parser(raw)
        except (ValueError, InvalidOperation) as exc:
            print(f"Invalid input: {exc}")


def _parse_amount(raw: str) -> Decimal:
    value = Decimal(raw.strip())
    if value < 0:
        raise ValueError("Amount cannot be negative.")
    return value


def _parse_days(raw: str) -> int:
    value = int(raw.strip())
    if value < 0:
        raise ValueError("Days cannot be negative.")
    return value


def run_interactive() -> None:
    print("=" * 50)
    print("  Chai Corner Cafe - Refund Checker (SOP)")
    print("=" * 50)
    try:
        amount = _prompt("Enter refund amount (Rs.): ", _parse_amount)
        days = _prompt("Days since purchase (0 for today, max allowed 7): ", _parse_days)
        bill_shown = _prompt("Did the customer show the bill? (y/n): ", _parse_bool)
        item_opened = _prompt("Has the food/drink been opened? (y/n): ", _parse_bool)
        method = _prompt("Original payment method (cash/upi): ", normalize_payment_method)
    except (KeyboardInterrupt, EOFError):
        print("\nCancelled.")
        return

    result = evaluate_refund(amount, days, bill_shown, item_opened, method)
    print()
    print(format_result(result))

    if result.decision is Decision.ASK_MANAGER and result.refund_method is None:
        try:
            approved = _prompt("Has the manager approved? (y/n): ", _parse_bool)
        except (KeyboardInterrupt, EOFError):
            print("\nCancelled (manager decision pending).")
            return
        result = apply_manager_decision(result, approved)
        print()
        print(format_result(result))


def print_examples() -> None:
    examples = [
        ("Within 7 days, bill, unopened, Rs.250, UPI", (250, 2, True, False, "upi")),
        ("Exactly Rs.500 (no manager needed), cash", (500, 0, True, False, "cash")),
        ("Above Rs.500, all rules pass -> Ask manager", (750, 5, True, False, "upi")),
        ("Day 7 is still within 7 days", (400, 7, True, False, "cash")),
        ("Day 8 fails Rule 1 -> Reject", (100, 8, True, False, "cash")),
        ("No bill fails Rule 2 -> Reject", (120, 1, False, False, "upi")),
        ("Opened item fails Rule 3 even if Rs.900 -> Reject", (900, 1, True, True, "upi")),
    ]
    for title, args in examples:
        print(f"Scenario: {title}")
        print(format_result(evaluate_refund(*args)))
        print("-" * 50)


def run_self_tests() -> None:
    # Rule 1 boundary: day 7 allowed, day 8 rejected.
    assert evaluate_refund(100, 7, True, False, "cash").decision is Decision.APPROVE
    r8 = evaluate_refund(100, 8, True, False, "cash")
    assert r8.decision is Decision.REJECT and 1 in r8.failed_rules

    # Rule 2: bill required.
    r_bill = evaluate_refund(100, 1, False, False, "cash")
    assert r_bill.decision is Decision.REJECT and 2 in r_bill.failed_rules

    # Rule 3: opened items get no refund, never escalated to manager.
    r_open = evaluate_refund(900, 1, True, True, "upi")
    assert r_open.decision is Decision.REJECT and 3 in r_open.failed_rules

    # Multiple failures reported together.
    r_multi = evaluate_refund(900, 30, False, True, "cash")
    assert r_multi.decision is Decision.REJECT and r_multi.failed_rules == (1, 2, 3)

    # Rule 4 boundary: 500 approves directly, 500.01 asks manager.
    assert evaluate_refund(500, 1, True, False, "cash").decision is Decision.APPROVE
    r_above = evaluate_refund("500.01", 1, True, False, "upi")
    assert r_above.decision is Decision.ASK_MANAGER and r_above.refund_method is None

    # Payout always matches original payment method (cash or UPI).
    assert evaluate_refund(200, 1, True, False, "CASH").refund_method == "cash"
    assert evaluate_refund(200, 1, True, False, "UPI").refund_method == "UPI"
    approved_by_mgr = apply_manager_decision(r_above, True)
    assert approved_by_mgr.can_pay_now and approved_by_mgr.refund_method == "UPI"
    declined_by_mgr = apply_manager_decision(r_above, False)
    assert not declined_by_mgr.can_pay_now and declined_by_mgr.refund_method is None

    print("All self-tests passed.")


def main(argv: list[str] | None = None) -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")

    parser = argparse.ArgumentParser(description="Chai Corner Cafe refund checker (SOP).")
    parser.add_argument("--amount", type=str, help="Refund amount in Rs.")
    parser.add_argument("--days", type=int, help="Days since purchase (0 = today).")
    parser.add_argument(
        "--purchase-date",
        type=str,
        help="Purchase date in YYYY-MM-DD format (alternative to --days).",
    )
    bill_group = parser.add_mutually_exclusive_group()
    bill_group.add_argument("--bill", action="store_true", help="Customer showed the bill.")
    bill_group.add_argument("--no-bill", action="store_true", help="Customer did NOT show the bill.")
    opened_group = parser.add_mutually_exclusive_group()
    opened_group.add_argument("--opened", action="store_true", help="Item has been opened.")
    opened_group.add_argument("--unopened", action="store_true", help="Item is unopened (default).")
    parser.add_argument("--payment-method", type=str, help="Original payment method: cash or upi.")
    parser.add_argument(
        "--manager-approved",
        action="store_true",
        help="For 'Ask manager' cases: manager approved the refund.",
    )
    parser.add_argument("--manager-declined", action="store_true", help="For 'Ask manager' cases: manager declined.")
    parser.add_argument("--examples", action="store_true", help="Show example SOP decisions.")
    parser.add_argument("--self-test", action="store_true", help="Run built-in self-tests.")

    args = parser.parse_args(argv)

    if args.self_test:
        run_self_tests()
        return 0

    if args.examples:
        print_examples()
        return 0

    has_cli_input = any(
        v is not None
        for v in (args.amount, args.days, args.purchase_date, args.payment_method)
    ) or args.bill or args.no_bill or args.opened or args.unopened

    if not has_cli_input:
        run_interactive()
        return 0

    if args.amount is None or args.payment_method is None or not (args.bill or args.no_bill):
        parser.error("Provide --amount, --payment-method, and either --bill or --no-bill (plus --days or --purchase-date).")

    if args.purchase_date is not None:
        try:
            purchase_date = date.fromisoformat(args.purchase_date)
        except ValueError:
            parser.error("--purchase-date must be in YYYY-MM-DD format.")
        days_since_purchase = (date.today() - purchase_date).days
        if days_since_purchase < 0:
            parser.error("--purchase-date cannot be in the future.")
        if args.days is not None and args.days != days_since_purchase:
            parser.error("--days conflicts with --purchase-date.")
    elif args.days is not None:
        days_since_purchase = args.days
    else:
        parser.error("Provide either --days or --purchase-date.")

    try:
        result = evaluate_refund(
            amount=args.amount,
            days_since_purchase=days_since_purchase,
            bill_shown=args.bill,
            item_opened=args.opened,
            payment_method=args.payment_method,
        )
    except (ValueError, InvalidOperation) as exc:
        parser.error(str(exc))
        return 2

    if args.manager_approved and args.manager_declined:
        parser.error("Use only one of --manager-approved or --manager-declined.")
    if args.manager_approved:
        result = apply_manager_decision(result, True)
    elif args.manager_declined:
        result = apply_manager_decision(result, False)

    print(format_result(result))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())

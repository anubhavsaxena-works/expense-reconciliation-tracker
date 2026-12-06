"""Reconcile a card statement against expense report lines.

Usage: python reconcile.py data/card_statement.csv data/expense_reports.csv
Matching rule: same merchant, date within 2 days, amount equal within INR 1.
Everything that does not match is listed for follow-up, in the order a
finance reviewer would chase it.
"""
import csv
import sys
from datetime import date

TOLERANCE_INR = 1.0
DATE_WINDOW_DAYS = 2


def load(path):
    with open(path, newline="") as f:
        return list(csv.DictReader(f))


def day(s):
    y, m, d = (int(x) for x in s.split("-"))
    return date(y, m, d)


def same_merchant(a, b):
    return a.strip().lower() == b.strip().lower()


def reconcile(card, lines):
    free = list(range(len(lines)))
    matched, amount_diff, missing_report = [], [], []
    for c in card:
        hit = None
        for i in free:
            l = lines[i]
            if not same_merchant(c["merchant"], l["merchant"]):
                continue
            if abs((day(c["date"]) - day(l["date"])).days) > DATE_WINDOW_DAYS:
                continue
            hit = i
            break
        if hit is None:
            missing_report.append(c)
            continue
        free.remove(hit)
        l = lines[hit]
        diff = float(l["amount_inr"]) - float(c["amount_inr"])
        if abs(diff) <= TOLERANCE_INR:
            matched.append((c, l))
        else:
            amount_diff.append((c, l, diff))
    no_card = [lines[i] for i in free]
    return matched, amount_diff, missing_report, no_card


def inr(x):
    return f"INR {float(x):,.2f}"


def report(card, lines):
    matched, amount_diff, missing_report, no_card = reconcile(card, lines)
    total_card = sum(float(c["amount_inr"]) for c in card)
    out = ["# Reconciliation report (sample data)", ""]
    out.append(f"Card transactions: {len(card)} ({inr(total_card)})")
    out.append(f"Expense report lines: {len(lines)}")
    out.append(f"Matched: {len(matched)}")
    out.append(f"Reconciled share of card spend: "
               f"{sum(float(c['amount_inr']) for c, _ in matched) / total_card:.0%}")
    out += ["", "## 1. Card charge with no expense line (chase the cardholder)", ""]
    out += [f"- {c['date']} {c['merchant']} {inr(c['amount_inr'])} ({c['txn_id']})"
            for c in missing_report] or ["- none"]
    out += ["", "## 2. Amount differs from the card (correct the report)", ""]
    out += [f"- {c['merchant']} on {c['date']}: card {inr(c['amount_inr'])}, "
            f"report {inr(l['amount_inr'])}, difference {inr(d)} "
            f"({l['report_id']}/{l['line_id']})"
            for c, l, d in amount_diff] or ["- none"]
    out += ["", "## 3. Expense line with no card charge (check receipt or cash claim)", ""]
    out += [f"- {l['date']} {l['merchant']} {inr(l['amount_inr'])} "
            f"({l['report_id']}/{l['line_id']})" for l in no_card] or ["- none"]
    return "\n".join(out) + "\n"


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    print(report(load(sys.argv[1]), load(sys.argv[2])))

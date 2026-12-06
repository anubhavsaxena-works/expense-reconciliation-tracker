# Expense Reconciliation Tracker

Matches a corporate card statement against expense report lines and lists what needs chasing: card charges with no expense line, amounts that differ, and expense lines with no card charge. It is the monthly reconciliation an executive office runs for its leaders, turned into a small script.

All data is fictional (sample data).

## Run it

```
python reconcile.py data/card_statement.csv data/expense_reports.csv
```

No packages needed, Python 3 only. The output of the sample run is in sample_output.md.

## Matching rule

Same merchant, date within 2 days, amount equal within INR 1. Anything outside that is listed for follow-up, in the order a finance reviewer would chase it.

## What the sample shows

14 card transactions, 11 expense lines: 9 matched, 4 card charges with no expense line, 1 amount mismatch (INR 8) and 1 expense line with no card charge.

## Where it fits

Built from the monthly routine of reconciling card statements against expense system reports (Rydoo, Oracle Fusion expenses) so that no report is rejected for a missing or mismatched line.

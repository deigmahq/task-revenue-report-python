# Revenue report

The daily load that turns the payment processor's event feed into the revenue report, and the
ledger export finance imports from the same warehouse.

## Daily revenue is too high on days with a late copy of a payment

Finance ticket #3307. Finance reconciled the first four days of March against the payment
processor's own statements:

| Day | Report | Processor | Difference |
|---|---|---|---|
| 2026-03-01 | 3,560.00 | 2,645.00 | 915.00 |
| 2026-03-02 | 4,000.00 | 2,500.00 | 1,500.00 |

Each difference is exactly one payment: `pay_1003` on the 1st, `pay_1005` on the 2nd. Both show up
in two batch files, the one for their own day and a later one. The processor delivers at least
once, so a payment can come again after its day was loaded. The same happens on other days and
for other payments.

Expected: every payment is counted once, on the day it happened.

## What to send back

About 30-45 minutes. Open a pull request on your copy of this repository, as you would at work, with
a short description of what you changed and anything you noticed along the way.

## Running it

Python 3.10 or newer: `python3 --version` says which you have (the one in Apple's Command Line Tools,
and Debian 11's, is 3.9: too old). From the repository root:

```
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python -m pytest
.venv/bin/python -m pipeline.cli samples/feed
```

The last command loads the sample batches in `samples/feed` and prints the report.

On Debian or Ubuntu, if the first command says `ensurepip` is not available, run
`sudo apt install python3-venv` and try again.

## Layout

- `pipeline/` loads a batch (`load.py`), reads the feed (`feed.py`) and builds the report
  (`report.py`); the SQL it runs is in `sql/`.
- `finance/export.py` makes the ledger lines finance imports.
- Day arithmetic is in `pipeline/dates.py`. The platform team's `latedays` package is not installed
  here.

# Two markets nobody had looked at: KOSDAQ and TPEX (test 5)

`PLAN.md` was saved on GitHub before any price or result was seen. No price data is stored here, only scripts and results.

| Script | What it does |
|---|---|
| `prices.py` | Joined-up prices for every company in South Korea and Taiwan from the two archives in `PLAN.md`, vanished ones included |
| `orders.py` | Every setup, with the unchanged dip engine of `../vanished/engine.py` |
| `check_old.py` | Compares them with the plan's old orders: 98% found, filled the same, same results |
| `ranking.py` | **The test:** the five strongest against five random picks |
| `recheck.py` | The main number worked out a second time without `ranking.py` |
| `dips.py` | Do the dips themselves make money on the two boards? |
| `mainboards.py` | The plan's Korean and Taiwanese lists against every company on those boards |
| `account.py`, `account.csv` | The whole plan with the complete lists, with the two boards added, and with other ways to pick the five |
| `oldlists.py`, `extra.py` | Extras thought of after the result: the ranking market by market |

Order: `prices.py` three times (`kr`, `tw`, `twchart`), `orders.py`, then the rest. Run from this folder.

Known gaps: the Taiwanese archive lacks nine Saturdays on which the exchange was open (2014-18), and for capital cuts without a printed reference price the first price of the day is used instead.

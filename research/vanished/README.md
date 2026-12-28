# The US dips with the vanished companies put back (test 4)

`PLAN.md` was saved before any result was seen. No price data is stored here, only scripts and results.

| Script | What it does |
|---|---|
| `prep.py` | Price tables adjusted for splits, every S&P 500 member since 2003 |
| `engine.py` | The dip rules of `backtest/dips_any.pine`, and the borrowed days for companies with closing prices only |
| `match.py` | Checks that the engine repeats the old test's orders: 99% of setups found, same results |
| `versions.py`, `report.py`, `doubt.py` | Versions A, B and C, the averages, and how sure they are |
| `trick.py` | Tries the borrowed days on companies where the truth is known |
| `second.py` | Prices the 2010-17 trades again from a second source |
| `small.py` | Step two: S&P 400 and 600 as of January 2021, trades from 2022 |
| `account.py`, `account2.py`, `account2.csv` | The whole plan as one account with the new US orders |
| `account3.py`, `account3.csv` | The same with orders that really stay unfilled, and the S&P 500 apart from the smaller companies |
| `headline.py`, `headline2.py`, `headline3.py`, `headline.json` | Every headline number on the website, old lists against complete ones |
| `rank.py` | Which five to buy on a busy day |

Sources: https://github.com/Johnbrick123/sp500-data (release "data"), https://github.com/eliangcs/pystock-data, the daily list of every US stock used in `research/uss_*.py`, and Wikipedia's S&P 400 and 600 pages as they stood in January 2021 (revisions 997955186 and 998224546). The scripts expect the downloads in `/home/claude/surv`.

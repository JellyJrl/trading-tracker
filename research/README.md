# Research code that runs without TradingView

`node plan.js` replays the whole plan as one account from `plan_orders.txt` (the 25 strongest dip setups a day on busy days, with what each order would have done) and `plan_legs.txt` (daily results of the coin and gold parts). It gives the same 86% and 53% a year as `backtest/account_sim.js`. `combo.js` shows how to add another strategy's daily results to it: a JSON file of day number (since 1 Jan 1990) to that day's change.

Outside data, downloaded next to the scripts and not kept here:

- Futures prices to March 2024: https://github.com/robcarver17/pysystemtrade (folder `data/futures`), used by `fut.py`, `don2.py`, `cfd.py`, `idx.py`, `vix.py`
- Coin prices, sizes and volumes to May 2026: https://github.com/coinmetrics/data, used by the `coin` scripts (`coins_panel.py` first)
- Every US stock every day since February 2021, vanished companies included: the full history of https://github.com/rreichel3/US-Stock-Symbols, used by the `uss` scripts (`uss_build.py`, then `uss_panel.py`, first)

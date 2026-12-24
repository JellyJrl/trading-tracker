# Research code that runs without TradingView

`MORE=new_markets_orders.txt node improved.js` compares the live plan with the improved version of 24 Dec 2026, first as single runs, then 60 times each with a random fifth of the setups missing. `new_markets_orders.txt` holds what every dip order in South Korea, Taiwan, Thailand and South Africa would have done, `leg_tv16.json` the daily results of the 16-market trend basket (sized to move 15% a year).

`node plan.js` replays the whole plan as one account from `plan_orders.txt` (the 25 strongest dip setups a day on busy days, with what each order would have done) and `plan_legs.txt` (daily results of the coin and gold parts). It gives the same 86% and 53% a year as `backtest/account_sim.js`. `combo.js` shows how to add another strategy's daily results to it: a JSON file of day number (since 1 Jan 1990) to that day's change.

Outside data, downloaded next to the scripts and not kept here:

- Futures prices to March 2024: https://github.com/robcarver17/pysystemtrade (folder `data/futures`), used by `fut.py`, `don2.py`, `cfd.py`, `idx.py`, `vix.py`
- Coin prices, sizes and volumes to May 2026: https://github.com/coinmetrics/data, used by the `coin` scripts (`coins_panel.py` first)
- Every US stock every day since February 2021, vanished companies included: the full history of https://github.com/rreichel3/US-Stock-Symbols, used by the `uss` scripts (`uss_build.py`, then `uss_panel.py`, first)

Added on 24 Dec 2026:

- `tvfut.py`, `tvbook.py`, `tv_robust.py`, `small_basket.py`, `margin.py`, `contracts.py`, `export_basket.py`, `combo10.js`: the trend basket on TradingView's futures. The prices themselves are not kept here. Export them again with `backtest/daily_export.pine` in "ticks" mode and `tools/test_runner.js`, and join the pieces with `pull_parts.py`.
- `robust.js`, `robust4.js`, `world3.js`, `world4.js`, `strict.js`, `stress.js`, `pace.js`: account runs with other countries, limits and costs.
- `halves.py`, `ranks.py`, `tbtest.py`: which markets, which stocks and which days the dips work on.
- `carry1.py`: what futures earn from being held.

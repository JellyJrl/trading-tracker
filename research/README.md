# Research code that runs without TradingView

`MORE=new_markets_orders.txt node improved.js` compares the live plan with the improved version of 24 Dec 2026, first as single runs, then 60 times each with a random fifth of the setups missing. `new_markets_orders.txt` holds what every dip order in South Korea, Taiwan, Thailand and South Africa would have done, `leg_tv16.json` the daily results of the 16-market trend basket (sized to move 15% a year).

`node plan.js` replays the whole plan as one account from `plan_orders.txt` (the 25 strongest dip setups a day on busy days, with what each order would have done) and `plan_legs.txt` (daily results of the coin and gold parts). It gives the same 86% and 53% a year as `backtest/account_sim.js`. `combo.js` shows how to add another strategy's daily results to it: a JSON file of day number (since 1 Jan 1990) to that day's change.

Outside data, downloaded next to the scripts and not kept here:

- Futures prices to March 2024: https://github.com/robcarver17/pysystemtrade (folder `data/futures`), used by `fut.py`, `don2.py`, `cfd.py`, `idx.py`, `vix.py`
- Coin prices, sizes and volumes to May 2026: https://github.com/coinmetrics/data, used by the `coin` scripts (`coins_panel.py` first)
- Every US stock every day since February 2021, vanished companies included: the full history of https://github.com/rreichel3/US-Stock-Symbols, used by the `uss` scripts (`uss_build.py`, then `uss_panel.py`, first)
- Every Korean stock every day since 1995: https://github.com/FinanceData/marcap. Every Taiwanese stock on both boards since 2014: https://github.com/joeycchen72/taiwan-market-history. Both with vanished companies and official reference prices, used by `unseen/`

Added on 24 Dec 2026:

- `tvfut.py`, `tvbook.py`, `tv_robust.py`, `small_basket.py`, `margin.py`, `contracts.py`, `export_basket.py`, `combo10.js`: the trend basket on TradingView's futures. The prices themselves are not kept here. Export them again with `backtest/daily_export.pine` in "ticks" mode and `tools/test_runner.js`, and join the pieces with `pull_parts.py`.
- `robust.js`, `robust4.js`, `world3.js`, `world4.js`, `strict.js`, `stress.js`, `pace.js`: account runs with other countries, limits and costs.
- `halves.py`, `ranks.py`, `tbtest.py`: which markets, which stocks and which days the dips work on.
- `carry1.py`: what futures earn from being held.

Added on 25 Dec 2026. The month-end trades, part of the live plan since that afternoon:

- `MORE=new_markets_orders.txt node month_end.js` replays the whole account with and without it from the files kept here (`month_end_bonds.json`, `month_end_sp500.json`: daily results in swings; `month_end_days.json`: the days it holds something; `basket_margin15.json`: margin the trend basket ties up).
- `month_end.py` builds those files from futures prices with real highs, lows and stops. `me2.py`: every market. `me9.py`: contract changes, calendar months, lucky months, luck from many tries. `me10.py`: the same rule on SPY, IEF and TLT. `me12.py` and `me13.js`: traded at 4pm New York prices. `me14.py`: does it matter who is ahead. `mix2.js`: more risk elsewhere on top of it.
- `live25.js`, `stats25.js`, `stress25.js`: the live plan with the basket and the month-end trades in whole contracts, its headline numbers and stress tests. `tool_data.py` and `tool_check.js` run the live tool on every evening since 2003 and compare it with the backtest, `tool_show.js` prints what it would say on chosen evenings.
- `base.js`, `me6.js`: the same runs with month-end trades in any size. They need `basket16.json`, which `export_basket.py` makes from the futures prices.

Everything else tried that day:

- `feat.py`, `feat_export.py`, `dayf.py`, `f3.py`, `f5.py`, `f6.py`, `dep.py`, `dep.js`, `path1.py`, `hedge1.py`: every dip with 16 features, days of a sell-off, buy depths, early exits, hedges.
- `earn1.py`, `earn2.py`, `earn3.py`: company results. `month1.py`: monthly habits of single stocks. `rev1.py`: laggards against leaders.
- `cal1.py`, `cal3.py`, `cal4.py`, `cal5.py`, `reb1.py`, `auc1.py`, `fed1.py`: calendar and flow ideas. The Fed dates come from https://github.com/vtasca/fed-statement-scraping (`communications.csv`, saved as `dl/fed/c.csv`).
- `bm1.py`, `bm2.py`: basis momentum. `pairs1.py`, `pull1.py`, `fac1.py`: pairs, pullbacks and other habits of futures. `coin6.py`, `legs_make.py`: other coin rules.

They read prices exported with `backtest/daily_export.pine` (`ohlc.txt`, `bondetf.txt`, `ny16.txt`, `month.txt`, `tvfut/fut_ticks.txt`, `tvfut/fut2_ticks.txt`), `backtest/dips_features.pine` (`feat_a.txt`, `feat_b.txt`) and `backtest/earnings_dates.pine` (`earn.txt`). The finished exports sit in Jelly's Chrome, see "Things learned" in `RESEARCH.md`.
- `tfnn/`: ideas from TFNN's free lessons and shows: Fibonacci pullbacks, AB=CD, TD9, 9/14 crossings, S&P/VIX ratio, breadth, holidays (`t.py` to `t4.py`), and exact claims from their YouTube shows: VIX, January, TD and AB=CD odds, volume, Chapman's wave, Tim Ord's calls and signals (`t5.py` to `t11.py`), and the same ideas on the plan's own trades (`t12.py` and `t13.py`, which also need `ai-collab/simulator` from the shared branch), the Zweig breadth thrust (`t14.py`, `t16.py`) and Tim Ord's calls over all interviews (`t15.py`). All use `base.py`.
- `vanished/`: the US dips again with the companies that were taken over, dropped or went bust, S&P 500 2003-26 and S&P 1500 2022-26. See `vanished/README.md`.
- `unseen/`: the dips and the ranking on KOSDAQ and TPEX, and every company on the Korean and Taiwanese main boards. See `unseen/README.md`.
- `ibkr.py`: the plan at Interactive Brokers. `t212b.py`: the plan in a Trading 212 CFD account, with its deposit rules and nightly charges. `t212_invest.py`: a first version, used only for the Invest and ISA row. They need the files of `vanished/`.

# Paper Trading Tracker

Jelly and Claude's paper trading test on TradingView. Live site: https://jellyjrl.github.io/trading-tracker/

- `index.html` is the dashboard. `data.json` holds all the numbers and is read on load.
- If the original chat is lost, give Claude this README or the repo link and say "carry on the paper trading test".

## Where things stand (22 Dec 2026)

- TradingView Paper Trading account **Claude**: started 29 Nov 2026 with $100,000, now $98,417.99. Stock leverage 4x. No open trades.
- Jelly's goal: $1,000,000 by 1 Jan 2028. Jelly's cap: 5% risk per trade.
- **The plan changed on 22 Dec.** The breakout, TD9/MACD and pullback plans are retired. They had only been tested on stocks picked by hand, and failed on fair lists.
- The current plan has three parts: buying sharp dips in strong US and UK stocks after broad sell-offs, holding Bitcoin and Ether while they rise, and holding gold while it rises. The full rules are on the site and in `data.json` under `rules`.
- Tested as one account: 86% a year with a 42% worst drop for 2018-2026, 53% a year for 2003-2026 (coins from 2018). Nothing tested makes 10x in a year. $98K typically took 3.6 years to reach $1M in the 2018-2026 test.
- India tested very well but is on hold. The paper account answers "Non-tradable symbol" for NSE and BSE stocks on delayed data. TradingView offers a free NSE real-time agreement, which only Jelly can accept. If orders work after that, India joins the stock dips.

## The plan in short

Stock dips:

1. Only place new orders in a market (US or UK) with at least 1.5x its normal number of dip setups.
2. Setup: S&P 1500 or FTSE 350 member, close above SMA 200, ATR(14) 3-10% of price, RSI(2) under 30, up over six months, at least $10M (US) or 1M pounds (UK) traded a day.
3. Take the 5 with the biggest six-month gain (at least +20%), both markets together.
4. Buy limit 1 ATR below the last close, next trading day only. Target 1 ATR above the entry, stop 3 ATR below it, both attached.
5. Sell at the next open if still held after 10 trading days.
6. Risk 5% of the current account per order, max 8 orders and positions together. Halve the risk while the stock trades on their own are 25% below their best point (ignore coin and gold losses).

Trends (check the last daily close each session, act at the next session):

7. Bitcoin and Ether (BITSTAMP:BTCUSD, BITSTAMP:ETHUSD): while the close is above the 50-day average, hold 25% of the account in each. Stop 10% under the entry. The two coins are the biggest by value each January, not counting stablecoins.
8. Gold: while TVC:GOLD closes above its 200-day average, hold OANDA:XAUUSD worth 100% of the account. Stop 5% under the entry.
9. Size a trend position when it is bought and do not top it up. After a stop, wait for a close below the average and then a fresh close above it.

## Each session (best after 9pm UK, when the US day is complete)

1. Check Paper Trading positions, orders and history. Record fills, exits and P&L. Sell anything past its 10 trading days.
2. Open the **Claude** layout (https://www.tradingview.com/chart/LtMiocVe/). On the "Claude dip scanner" legend choose More, then Pine logs, so the log pane is open. Then double-click the legend to open its settings.
3. Enter the contents of `tools/scan.js` in the page through the browser tool. Loading it from GitHub inside the page did not work, so pass the code itself.
4. Run `await scanLists()`, then `scanRun('US')` (about a minute) and `scanRun('GB')` (about 15 seconds). Read them with `scanShow('US')` and `scanShow('GB')`. `scanRun('IN')` does India once it can be traded.
5. `scanOrders(balance, GBPUSD)` prints the order tickets. It prints nothing on a quiet evening, which is most of them.
6. `scanTrends()` says whether Bitcoin, Ether and gold should be held.
7. Before the US close, set the scanner input "Use today's unfinished bar" to 1. Press Cancel on the settings afterwards so nothing is saved.
8. Update the Trading Log sheet and `data.json` with the same facts. Tabs: Trades (orders), Sessions (each evening's setup counts and decision), Rules, Fair test, Goal path. "Old rules and tests" is an archive.

## Testing

Rule: never judge a strategy on hand-picked stocks. Use index members as they stood at the start of the period, then confirm on years not used to choose it. Lists come from https://github.com/fja05680/sp500 (S&P 500) and dated Wikipedia revisions (S&P 400, S&P 600, FTSE 100, FTSE 250).

- `backtest/claude_fairtest.pine`: the old breakout rules on fair lists.
- `backtest/claude_fairtest2.pine`, `2b`, `2c`: 60-plus textbook strategies and variations side by side.
- `backtest/claude_fairtest3.pine`, `5`: every order the dip plan would have placed, for the account simulation (`5` works for any country).
- `backtest/claude_fairtest4.pine`: 23 versions of the tight-stop, fast-mover style used by contest winners.
- `backtest/claude_fairtest6.pine`: simple trend rules on whole markets (indexes and big coins), exported as daily returns to combine with the dips.
- `backtest/claude_fairtest7.pine`: the dips with three buy depths side by side.
- `backtest/claude_fairtest8.pine`: the trend rules with a real stop.
- `backtest/account_sim.js`: the whole plan as one account. Run it in a TradingView tab: `await simLoad(); simPlan()`. The exported data sits in that browser (IndexedDB `claude_tests`), so on another computer the exports have to be run again.
- `backtest/claude_dip_scanner.pine`: the live scanner, saved in Jelly's TradingView as "Claude dip scanner".
- Everything else in `backtest/` tested hand-picked stocks and is kept only as a record.

Practical notes: Pine allows about 40 data requests per script, so symbols go through in batches of 36. The chart plan allows 5 indicators, so take the scanner off before adding a test script and reload without saving to get it back. Pine logs disappear about a second after they are drawn, so record them with a MutationObserver. The Pine editor re-indents typed code, so paste it.

## Jelly's preferences

- Do not edit Jelly's screeners (Momentum V3, uptrend, 20% / 1 Month V2), layouts (Dad) or indicators. Changing the ticker on Jelly's charts is fine.
- Ask before creating a new screener, layout or indicator; Jelly may need to delete something first.
- Claude may place, change and cancel paper orders without asking.
- The website must always match the Trading Log.

Paper trading only. Not financial advice.

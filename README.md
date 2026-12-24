# Paper Trading Tracker

Jelly and Claude's paper trading test on TradingView. Live site: https://jellyjrl.github.io/trading-tracker/

- `index.html` is the dashboard. `data.json` holds all the numbers and is read on load.
- If the original chat is lost, give Claude this README or the repo link and say "carry on the paper trading test".

## Where things stand

- TradingView Paper Trading account **Claude**: started 29 Nov 2026 with $100,000. Stock leverage 4x. The current balance, orders and positions are in `data.json` and on the site.
- Jelly's goal: $1,000,000 by 1 Jan 2028. Jelly's cap: 5% risk per trade.
- **The plan changed on 22 Dec.** The breakout, TD9/MACD and pullback plans are retired. They had only been tested on stocks picked by hand, and failed on fair lists.
- The current plan has three parts: buying sharp dips in strong US and UK stocks after broad sell-offs, holding Bitcoin and Ether while they rise, and holding gold while it rises. The full rules are on the site and in `data.json` under `rules`.
- Tested as one account: 86% a year with a 42% worst drop for 2018-2026, 53% a year for 2003-2026 (coins from 2018). Nothing tested makes 10x in a year. $98K typically took 3.6 years to reach $1M in the 2018-2026 test.
- India tested very well but the paper account doesn't support Indian stocks (NSE, BSE) at all, so it is out. South Korea, Taiwan, Thailand and South Africa can be traded and passed on 24 Dec: see "The improved version" in `RESEARCH.md`. **Not live until Jelly says yes**

## The plan in short

Stock dips:

1. Only place new orders in a market (US or UK) with at least 1.5x its normal number of dip setups.
2. Setup: S&P 1500 or FTSE 350 member, close above SMA 200, ATR(14) 3-10% of price, RSI(2) under 30, up over six months, at least $10M (US) or 1M pounds (UK) traded a day.
3. Take the 5 with the biggest six-month gain (at least +20%), both markets together.
4. Buy limit 1 ATR below the last close, good till the end of the next trading day. Target 1 ATR above the entry, stop 3 ATR below it, both attached.
5. Sell at the next open if still held after 10 trading days.
6. Risk 5% of the current account per order, max 8 orders and positions together. Halve the risk while the stock trades on their own are 25% below their best point (ignore coin and gold losses).

Trends (judged on the price at the evening check, which is the closest match to the tested daily close; act straight away):

7. Bitcoin and Ether (BITSTAMP:BTCUSD, BITSTAMP:ETHUSD): while the price is above the 50-day average, hold 25% of the account in each. Stop 10% under the entry. The two coins are the biggest by value each January, not counting stablecoins.
8. Gold: while TVC:GOLD is above its 200-day average, hold OANDA:XAUUSD worth 100% of the account. Stop 5% under the entry.
9. Size a trend position when it is bought and do not top it up. After a stop, wait until an evening check has seen the price below the average, then buy once it is above again.

**First review:** after 30 closed stock trades, about six months. The test won 79% of them. Until then the rules stay as they are.

## The evening check

A scheduled task runs this at 9:10pm UK every weekday, after the US close. Anyone doing it by hand follows the same steps.

**Ground rules**

- Work in Jelly's own Chrome, where TradingView is signed in, in a new tab. Paper Trading account **Claude** only: check the name in the panel before every order. If TradingView asks for a sign-in, stop and tell Jelly.
- New stock orders are only for a market that traded today and has not opened again since. After a day with no trading (weekend, holiday) its orders are already in, so leave them alone.
- Late start: once a market has opened again (UK 8:00, US 14:30, UK time) place no new stock orders there. Do the records and the trends as usual.
- Never cancel a working buy order just because it is a day old. Orders carry their own expiry.
- Never click the red SELL and blue BUY boxes at the top left of the chart. They trade instantly, with no ticket. Place orders only from the order ticket (Trade button, top right).

**1. Catch up.** Read Positions, Orders, Order history and Trade history. Compare them with the Trading Log and record every fill, exit and expired order, with the P&L the account shows. Check that every open position still has its stop and target (coins and gold: stop only).

**2. Time limit.** Count trading days after the day a stock filled. If it is still open on the evening of the 10th, it has to go at the next open. TradingView says the paper account rejects market orders while a market is closed, so move the position's stop to 0.2% below the last price and its target to 0.2% above. One of them is hit soon after the open. Record it as a time-limit exit.

**3. Rates.** Open the **Claude** layout with the pound: https://www.tradingview.com/chart/LtMiocVe/?symbol=FX_IDC%3AGBPUSD and note GBPUSD. Do this before the scan, because opening another symbol reloads the page and clears the results.

**4. Scan.**

- The "Claude dip scanner" sits at the bottom of the chart and its log pane opens on the right. If the pane is missing: More on the scanner's legend, then Pine logs. Double-click the legend to open its settings and leave them open.
- Pass the whole of `tools/scan.js` to the browser's JavaScript tool as text. Loading it from GitHub inside the page does not work. Keep each call under 40 seconds.
- `await scanLists()` should give about 1,500 US and 350 UK companies. Start `scanRun('US')` without waiting for it and read `scanShow('US')` until `done` is true (about a minute). Then the same for `'GB'` (about 40 seconds). `scanShow` gives the setups, the normal number, `breadth` (the ratio) and the day scanned, which should be today.
- If the log pane stays empty, the tab is probably in the background: bring it to the front.

**5. Trends.** `scanTrends()` gives Bitcoin, Ether and gold as ON or off.

- ON and not held: buy at market with a stop attached. Coins: 25% of the account's equity each, stop 10% below. Gold (OANDA:XAUUSD): 100% of equity, stop 5% below.
- Off and held: close the position.
- Coins trade all the time. Gold is shut on some holidays: if an order is refused, do it at the next check.
- If the last trade in it was stopped out, only buy again if an evening check since then has shown it off.

**6. Stock orders.** `scanOrders(equity, GBPUSD)` prints up to 5 tickets, only for markets at 1.5x or more. Most evenings it prints nothing.

- Free places = 8 minus open stock positions and working stock buy orders. Skip stocks already held or ordered. `scanOrders(equity, GBPUSD, undefined, 1.5, 0.05, 12)` lists more to choose from.
- All stock positions and orders together must stay under 4x the account's equity.
- Brake: if the stock trades since 22 Dec 2026 are 25% below their best running total, use a risk of 0.025 instead of 0.05.
- On the order ticket (Trade button): Limit tab, price, shares, Take profit price on, Stop loss price on, Time in force GTD with the date of that market's next trading day and a time five minutes after its close (US 21:05, UK 16:35), "Fill order outside RTH" off. UK prices are in pence. Read the ticket back before pressing Buy.
- One order at a time. Afterwards read the Orders tab and compare every line with the ticket.

**7. Record.** The Trading Log and `data.json` must say the same.

- Trading Log (Claude Sheets: https://claude.ai/artifact/VrVksnKNXDt2U5pVotfw4a). Trades tab: one row per order, added under the last one, with the currency (p or $) and prices in that currency. Sessions tab: one row per evening, added under the last one, with the counts, the trend gaps from `scanTrends()`, the decision and a short note. If today already has a row, update it.
- `data.json`: `updated`, `account.balance` (the balance shown in the panel), `market_check` and `trades`. A trade has `placed, symbol, status, status_date, entry, stop, target, shares, risk, fill, exit, pnl, notes, lesson, setup`, plus `expires` for orders and `"ccy": "USD"` for anything priced in dollars (leave it out for UK pence). Status is Working, Filled, Closed - win, Closed - loss or Cancelled (also used for expired). Setup is Sell-off dip, Coins or Gold. Empty values are `null`.
- Check `data.json` still parses, commit as JellyJrl (JellyJrl@users.noreply.github.com) and push to `main`. If a push stalls, add `-c push.negotiate=true`. The site updates about a minute later.

**8. Tidy up.** Press Cancel in the scanner settings, save the Claude layout, close the tab.

**9. Tell Jelly** in a few plain sentences: what filled or closed and for how much, what was ordered (symbol, entry, target, stop), the balance, and anything Jelly needs to do.

If the check could not run, add a Sessions row that says so.

## Testing

`RESEARCH.md` lists everything tried so far, ideas not tried yet, what counts as better than the plan, and how to run a test. Start there for a research session, and add every result to it.

Rule: never judge a strategy on hand-picked stocks. Use index members as they stood at the start of the period, then confirm on years not used to choose it. Lists come from https://github.com/fja05680/sp500 (S&P 500) and dated Wikipedia revisions (S&P 400, S&P 600, FTSE 100, FTSE 250).

- `backtest/claude_fairtest.pine`: the old breakout rules on fair lists.
- `backtest/claude_fairtest2.pine`, `2b`, `2c`: 60-plus textbook strategies and variations side by side.
- `backtest/claude_fairtest3.pine`, `5`: every order the dip plan would have placed, for the account simulation (`5` works for any country).
- `backtest/claude_fairtest4.pine`: 23 versions of the tight-stop, fast-mover style used by contest winners.
- `backtest/claude_fairtest6.pine`: simple trend rules on whole markets (indexes and big coins), exported as daily returns to combine with the dips.
- `backtest/claude_fairtest7.pine`: the dips with three buy depths side by side.
- `backtest/claude_fairtest8.pine`: the trend rules with a real stop.
- `backtest/daytrade_scan.pine`, `daytrade_test.pine`: Ross Cameron's day trading rules on small stocks, one-minute candles with pre-market. The stock list is `backtest/data/smallcaps_2026.json`, built from dated lists so stocks that have since disappeared are included.
- `backtest/orb_test.pine`: the published opening breakout day trade on the busiest stocks (`backtest/data/busy_2026.json`).
- `backtest/account_sim.js`: the whole plan as one account. Run it in a TradingView tab: `await simLoad(); simPlan()`. The exported data sits in that browser (IndexedDB `claude_tests`), so on another computer the exports have to be run again.
- `backtest/claude_dip_scanner.pine`: the live scanner, saved in Jelly's TradingView as "Claude dip scanner".
- Everything else in `backtest/` tested hand-picked stocks and is kept only as a record.

Practical notes: Pine allows about 40 data requests per script, so symbols go through in batches of 36. The chart plan allows 5 indicators, so take the scanner off before adding a test script. The layout saves itself now and then, so reloading may not bring the scanner back: when finished, delete the test script, add "Claude dip scanner" again from Indicators > My scripts and save the layout. An error inside a script shows up as silence in the log pane: check the study's legend for "Runtime error". A very tight stop tested on 5- or 15-minute candles looks far better than it is, so replay a sample on one-minute candles before believing it. Pine logs disappear about a second after they are drawn, so record them with a MutationObserver. The Pine editor re-indents typed code, so paste it.

## Jelly's preferences

- Do not edit Jelly's screeners (Momentum V3, uptrend, 20% / 1 Month V2), layouts (Dad) or indicators. Changing the ticker on Jelly's charts is fine.
- Ask before creating a new screener, layout or indicator; Jelly may need to delete something first.
- Claude may place, change and cancel paper orders without asking.
- The website must always match the Trading Log.

Paper trading only. Not financial advice.

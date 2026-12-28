# Paper Trading Tracker

Jelly and Claude's paper trading test on TradingView. Live site: https://jellyjrl.github.io/trading-tracker/

- `index.html` is the dashboard. `data.json` holds all the numbers and is read on load.
- If the original chat is lost, give Claude this README or the repo link and say "carry on the paper trading test".

## Where things stand

- TradingView Paper Trading account **Claude**: started 29 Nov 2026 with $100,000. Stock leverage 4x. The current balance, orders and positions are in `data.json` and on the site.
- Jelly's goal: $1,000,000 by 1 Jan 2028. Jelly's cap: 5% risk per trade, on every trade of every part. Risk is what the trade loses if its stop is hit, as a share of the account.
- **The plan changed on 22 Dec.** The breakout, TD9/MACD and pullback plans are retired. They had only been tested on stocks picked by hand, and failed on fair lists.
- **It was extended on 24 Dec** with four more countries and a trend basket, **and on 25 Dec** with the month-end trades, each after beating the version before it in testing and a yes from Jelly. The month-end trades start at the check on Monday 28 December 2026.
- The current plan has five parts: buying sharp dips in strong stocks in six countries after broad sell-offs, holding Bitcoin and Ether while they rise, holding gold while it rises, a basket of 16 trends in futures, and two trades over the last five trading days of every month (US bonds, and the S&P 500 against its lead over bonds). The full rules are on the site and in `data.json` under `rules`.
- Tested as one account, with nearly all US companies that have since vanished included (28 December 2026): 170% a year with a 41% worst drop for 2018-2026, 108% a year for 2003-2026. With a random fifth of the stock orders never filled: 152% a year with a 36% worst drop for 2018-2026. If every part keeps only half its edge live: about 53% with a 48% worst drop. $98K typically took 2.2 years to reach $1M in the 2018-2026 test. It got there within a year on only 4 of 2,912 possible start days. Vanished UK and foreign companies are still missing. The old figures, before 28 December: 183% with 33%, and 163% with 34%.
- The paper account doesn't support Indian stocks (NSE, BSE).

## The plan in short

Stock dips:

1. Only place new orders in a market that has sold off, counted in dip setups against its normal number: at least 1.5x in the US, UK and South Africa, at least 4x in South Korea, Taiwan and Thailand.
2. Setup: S&P 1500 or FTSE 350 member, or on the main board in Seoul, Taipei, Bangkok or Johannesburg. Close above SMA 200, ATR(14) 3-10% of price, RSI(2) under 30, up over six months. Daily turnover of at least $10M (US), 1M pounds (UK), $5M (South Korea, Taiwan), $3M (Thailand) or $1M (South Africa).
3. Take the 5 with the biggest six-month gain (at least +20%), all markets together.
4. Buy limit 1 ATR below the last close, good till the end of that market's next trading day. Target 1 ATR above the entry, stop 3 ATR below it, both attached.
5. Sell at the next open if still held after 10 trading days.
6. Risk 5% of the current account per order, max 8 orders and positions together. Halve the risk while the stock trades on their own are 25% below their best point (ignore coin, gold and basket losses).

Coins and gold (judged on the price at the evening check, which is the closest match to the tested daily close; act straight away):

7. Bitcoin and Ether (BITSTAMP:BTCUSD, BITSTAMP:ETHUSD): while the price is above the 50-day average, hold 25% of the account in each. Stop 10% under the entry. The two coins are the biggest by value each January, not counting stablecoins.
8. Gold: while TVC:GOLD is above its 200-day average, hold OANDA:XAUUSD worth 100% of the account. Stop 5% under the entry.
9. Size a coin or gold position when it is bought and do not top it up. After a stop, wait until an evening check has seen the price below the average, then buy once it is above again.

Trend basket (judged on completed daily closes, so usually yesterday's; the test did just as well a day late):

10. 16 markets: S&P 500, Nasdaq, Nikkei, US 2, 10 and 30-year bonds, euro, yen, Australian dollar, Mexican peso, gold, copper, oil, natural gas, corn, soybeans. After the highest close in 200 days buy it, after the lowest sell it short, after a close back past the middle of that range get out.
11. `scanBasket` gives the contract, the number and the stop. The stop sits two normal days beyond the exit level, as a safety net for missed evenings. Sizes aim for the whole basket to move about 15% a year and are never changed while a contract is open. The tool cuts a size that would put more than 5% of the account at risk, for a new position and at every move into the next contract (Jelly's yes, 28 December). After a stop, open the position again at the same evening check if the signal is still on: the tool says so. The basket's gold position and the gold rule above are separate. Follow both, even when they disagree.
12. Basket positions don't count towards the 8 stock places.

Month end (judged on the price at the evening check):

13. Over the last five New York trading days of every month hold US 10-year and 30-year bond futures, half each. Open them at the check the evening before those five days, close them at the check on the last one.
14. In the same days trade the S&P 500 future against its lead. Add up this month's daily moves of the S&P 500 and of the 10-year bond, each divided by its own usual daily move. S&P ahead by 1 or more: be short of it. Behind by 1 or more: hold it. In between: nothing. Look again every evening, it can change.
15. One usual day's move is worth 1.25% of the account in each of the two trades, with stops up to four usual days away, so never more than 5% at risk in either. A contract that hits its stop is done until next month. These positions don't count towards the 8 stock places either.

**The live test (Jelly's yes, 27 December 2026):** the trading rules are fixed as of commit `1ea25f6`, and the count starts with the check on Monday 28 December 2026. (First fixed at `0ee141b`. Jelly added the 5% limit at contract changes on 28 December, before the first check, so nothing had to start again.)

- Judge the plan after 100 closed stock trades, which will probably take over a year. 30 is too few: luck alone could hide whether the edge is real. Anything that looks broken is fixed or reported straight away.
- One closed stock trade is one stock position that was opened and fully closed, however many part fills it took. An order that never filled doesn't count. Buying the same stock again later is a new trade. Only sell-off dip trades placed from 28 December on count towards the 100.
- The starting line is the account value and the price of every open position at the start of the check on 28 December, before any new order. Results are measured from there. Anything that closed before that reading belongs to the time before the test.
- Compare the account with the simulator over the same dates (`ai-collab/simulator` on the `ai-collaboration-setup` branch), not with a yearly average from the old tests.
- The rules change only with Jelly's yes, and a change to how the plan trades starts the count again.
- **One idea waits for the review (Jelly's yes to waiting, 27 December). It is not part of the plan, so place no order for it.** It is listed in `live_test.waiting` in `data.json`, with the test in `RESEARCH.md`:
  - Zweig signal: half the account in the S&P 500 for up to six months after a Zweig breadth thrust, stop 10% below. If it fires, note the date and price (step 7).

## The evening check

A scheduled task runs this at 9:10pm UK every weekday, after the US close. Anyone doing it by hand follows the same steps.

**Ground rules**

- Work in Jelly's own Chrome, where TradingView is signed in, in a new tab. Paper Trading account **Claude** only: check the name in the panel before every order. If TradingView asks for a sign-in, stop and tell Jelly.
- New stock orders are only for a market that traded today and has not opened again since. After a day with no trading (weekend, holiday) its orders are already in, so leave them alone.
- Late start: once a market has opened again (South Korea midnight, Taiwan 1:00, Thailand 3:00, South Africa 7:00, UK 8:00, US 14:30, in UK winter time) place no new stock orders there. Do the records, the coins, gold and the basket as usual.
- Never cancel a working buy order just because it is a day old. Orders carry their own expiry.
- Never click the red SELL and blue BUY boxes at the top left of the chart. They trade instantly, with no ticket. Place orders only from the order ticket (Trade button, top right).

**1. Catch up.** Read Positions, Orders, Order history and Trade history. Compare them with the Trading Log and record every fill, exit and expired order, with the P&L the account shows. Check that every open position still has its stop and target (coins, gold, the basket and the month-end trades: stop only).

**2. Time limit.** Count trading days after the day a stock filled. If it is still open on the evening of the 10th, it has to go at the next open. TradingView says the paper account rejects market orders while a market is closed, so move the position's stop to 0.2% below the last price and its target to 0.2% above. One of them is hit soon after the open. Record it as a time-limit exit.

**3. Load the tool.** Open the **Claude** layout in a new tab: https://www.tradingview.com/chart/LtMiocVe/

- TradingView may show a sale pop-up: close it with its X, never open the offer.
- The "Claude dip scanner" sits at the bottom of the chart and its log pane opens on the right. If the pane is missing: More on the scanner's legend, then Pine logs. Double-click the legend to open its settings and leave them open.
- Load `tools/scan.js` by running this in the browser's JavaScript tool. Changing the symbol through the API below keeps it loaded, reloading the page or opening another chart address loses it.

```js
const t = await (await fetch('https://raw.githubusercontent.com/JellyJrl/trading-tracker/main/tools/scan.js', { cache: 'no-store' })).text(); await new Promise((ok, no) => { const s = document.createElement('script'); s.src = URL.createObjectURL(new Blob([t], { type: 'text/javascript' })); s.onload = ok; s.onerror = () => no(new Error('could not load')); document.head.append(s); }); typeof scanLists
```

- Keep every call under 40 seconds. If the fetch is blocked, pass the whole file to the JavaScript tool as text instead.

**4. Scan the stocks.**

- `await scanLists()` should give about 1,500 US, 350 UK, 270 Korean, 400 Taiwanese, 100 Thai and 90 South African companies, and the exchange rates.
- Start all six without waiting for them: `(async () => { for (const m of ['US', 'GB', 'KR', 'TW', 'TH', 'ZA']) await scanRun(m); })(); 'started'`. Then poll `Object.keys(scanRes).map(m => [m, scanShow(m)])` until `ZA` is done, about five minutes. If the log pane stays empty, the tab is probably in the background: bring it to the front.
- `scanShow` gives the setups, the normal number, `breadth` (the ratio), the decision and the day scanned. The day should be today. A market that was shut today shows an older day: place no new orders there.

**5. Coins and gold.** `scanTrends()` gives Bitcoin, Ether and gold as ON or off.

- ON and not held: buy at market with a stop attached. Coins: 25% of the account's equity each, stop 10% below. Gold (OANDA:XAUUSD): 100% of equity, stop 5% below.
- Off and held: close the position.
- Coins trade all the time. Gold is shut on some holidays: if an order is refused, do it at the next check.
- If the last trade in it was stopped out, only buy again if an evening check since then has shown it off.

**6a. Stock orders.** `scanOrders(equity)` (the equity shown in the Paper Trading panel) prints up to 5 tickets, only for markets that sold off enough. Most evenings it prints nothing.

- Free places = 8 minus open stock positions and working stock buy orders (the basket doesn't count). Skip stocks already held or ordered. `scanOrders(equity, { max: 12 })` lists more to choose from.
- All stock positions and orders together must stay under 4x the account's equity, and the account's available margin must cover them. If it doesn't, place fewer orders, best ones first.
- Brake: if the stock trades since 22 Dec 2026 are 25% below their best running total, use `scanOrders(equity, { risk: 0.025 })`.
- On the order ticket (Trade button): Limit tab, price, shares, Take profit price on, Stop loss price on, Time in force GTD with the date and time the tool prints, "Fill order outside RTH" off. The tool's time is five minutes after the close in the US and UK, and half an hour after it where prices are delayed. It knows weekends but not holidays: if that market is shut on the printed day, use its next trading day (over New Year: all six are shut on 25 December except Thailand, the UK also on 28 December, South Korea and Thailand on 31 December, and all on 1 January). UK prices are in pence, South African ones in cents. Read the ticket back before pressing Buy.
- One order at a time. Afterwards read the Orders tab and compare every line with the ticket.

**6b. Trend basket.** `await scanFutures()` fetches the prices (30 of 30 symbols). `scanBasket(equity)` lists the 16 markets. Then give it the open futures positions, minus for shorts, for example `scanDo({ ZTH2027: -1, MTNH2027: -4 })`. It skips the month-end contracts. It answers "basket: nothing to do" or what to open, close or roll. Most evenings it is nothing.

- OPEN: load the contract it names (`TradingViewApi.activeChart().setSymbol('CBOT:ZTH2027')`), open the ticket, choose Sell or Buy, then the **Market** tab (the ticket jumps back to Limit with every new symbol), the number of units, and Stop loss price on. No target. Bond prices are typed like 102'25'2, which is how the tool prints them. Read the ticket back before pressing the button.
- CLOSE: the cross on that row of the Positions tab. Check afterwards that its stop order is gone too.
- ROLL: close the old contract and open the number the tool gives in the new one, with the stop it prints. That is the same number, or fewer when the new stop would risk more than 5% of the account. If it says CLOSE and don't roll, only close. Log it as one closed and one new trade. The Positions tab shows an expiration date: anything within 7 days of it has to be rolled even if the tool doesn't say so, with no more contracts than 5% of the account allows at the new stop.
- If that market is shut (corn and soybeans stop at 7:20pm UK, there are holidays and half days, and all of these futures pause from 9pm to 10pm UK while New York is only four hours behind, in 2027 from 15 to 26 March and 1 to 5 November): to close, put the position's stop and target 0.2% either side of the last price, one of them is hit soon after the open. To open, place a limit order 0.3% through the last price (lower for a sale, higher for a purchase), good till the end of the next trading day, with the same stop.
- Every basket position must have its stop. Never change a size, except at a ROLL as above.

**6c. Month end.** Straight after 6b, because it uses the same prices: `scanMonth(equity, { ZTH2027: -1, MTNH2027: -4 })`, with the same list of open futures positions (it skips the basket's contracts). If a month-end contract hit its stop this month, say so: `scanMonth(equity, held, { stopped: ['MES'] })`. The first line says how many trading days the month has left and which way the S&P goes, the others what to open or close. Outside the last week of a month it is nothing.

- It starts on Monday 28 December 2026 and says so before that.
- OPEN and CLOSE work as in 6b: Market tab, stop price on, no target, and the same way round when the market is shut. Prices are typed like 105'28'5 for ZN and 105'23 for ZB.
- Use exactly the contracts it names: ZN, ZB and MES. The basket trades others (MTN, MWN, SPX500USD), so the two never mix, even when one is long of bonds and the other short. That is meant to happen.
- When it says CLOSE and OPEN for the S&P on the same evening, close first.
- Nothing of this stays open after the check on the last trading day. If that check was missed, the tool says CLOSE at the next one.
- Each contract is its own trade in the log.
- A fill a little away from the last price can put the risk slightly over 5% (5.1% on 28 December). Jelly is fine with that: leave the size and stop as the tool gave them, and don't raise it. The tool still sizes to 5%, and anything clearly over that is reported.

**7. Record.** The Trading Log and `data.json` must say the same.

- Trading Log (Claude Sheets: https://claude.ai/artifact/VrVksnKNXDt2U5pVotfw4a). Trades tab: one row per order, added under the last one, with the currency (p, $, KRW, TWD, THB, ZAc, or pts for futures) and prices in that currency. For shorts write the size as a minus number. Leave Take profit and R:R empty for the basket and the month-end trades. Sessions tab: one row per evening, added under the last one, with the US and UK counts, the gaps from `scanTrends()`, the decision, a short note, then the ratios of the four other countries and the number of basket positions (month-end trades go in the note). Then the live test columns: Balance, Open profit or loss, Account value (a formula, balance plus open profit or loss), Stock signals, Orders placed, Fills, and Stops, targets and misses. If today already has a row, update it.
- `data.json`: `updated`, `account.balance` (the balance shown in the panel), `market_check` (six rows: US (S&P 1500), UK (FTSE 350), South Korea, Taiwan, Thailand, South Africa, each with setups, normal, ratio and decision, then the three trends) and `trades`. A trade has `placed, symbol, status, status_date, entry, stop, target, shares, risk, fill, exit, pnl, notes, lesson, setup`, plus `expires` for orders, `fill_date` (the day it filled, added when it fills and kept after it closes), `"side": "short"` for shorts, and `ccy`: `"USD"` for anything priced in dollars, `"pts"` for futures and index CFDs, `"KRW"`, `"TWD"`, `"THB"` or `"ZAc"` for the other countries (leave it out for UK pence). `risk` and `pnl` are always in dollars. Status is Working, Filled, Closed - win, Closed - loss or Cancelled (also used for expired). Setup is Sell-off dip, Coins, Gold, Trend basket or Month end. Empty values are `null`.
- **Live test record, every evening, also when nothing happened.** Read the balance and the open profit or loss from the Paper Trading panel at the start of the check, before placing anything. In `data.json` add one row to `live_test.days`, the same facts as the Sessions row:
  - `date`, `balance`, `open_pnl`, `equity` (balance plus open_pnl, the account value, which must match the equity in the panel)
  - `signals`: tickets `scanOrders` printed tonight, before leaving any out. In words if some were not placed, with the reason
  - `orders`: orders placed tonight, every part of the plan
  - `fills`: what filled since the last check, partial fills with how much
  - `events`: stops, targets, time limits, expired, rejected, rolled. A basket trade that is stopped and opened again is two events
  - `note`: anything unusual, such as a price far from the order price or a fee the account charged
  - A missed check still gets a row, with `null` for what isn't known. Never guess or fill in later from memory
- Every fill keeps the order price in `entry` and the real price in `fill`, so the slippage can be measured. If an order filled in more than one part, give the trade a `fills` list with `shares`, `price` and `time` (UK time) for each part, as the History or Orders tab shows them, put the average price in `fill`, and list the parts in the Notes column of the Trades tab too.
- **Once only, at the start of the check on 28 December 2026** (or the first check that works after it, if that one is missed): before placing, closing or rolling anything, fill in the starting line. In `data.json`, `live_test.baseline`: `date`, `time`, `balance`, `open_pnl`, `equity`, and for each open position `price` and `open_pnl` from the Positions tab. In the Trading Log, the same figures in the tab "Live test start". Correct the list if a position closed since 25 December. Never change it afterwards.
- **Zweig signal, a note only and never an order.** On Thursday 31 December 2026, then every Friday, do one web search: has a Zweig breadth thrust fired since the last look? It fires when the 10-day average share of rising issues on the NYSE goes from under 40% to 61.5% or more within ten trading days. Only the reading for all NYSE issues counts (thetrading.tools shows it as the classic one). Sites that count only common stocks or other lists show other numbers. The window open now ends on 30 December. If a source with a date says it fired, add `{"date": "2026-12-30", "sp500": 1234.5}` with the real date and that day's S&P 500 close (SP:SPX) to `seen` of the Zweig signal in `live_test.waiting`, write it in that evening's note, and tell Jelly it was noted without an order. If it hasn't fired, or the sources disagree, write nothing but say so in the note if it's close. If there's no time or the search fails, skip it and look the next evening.
- **At a real broker (Jelly's yes, 28 December).** The site also shows what the same trades would make at IBKR and at Trading 212. It works itself out from `trades` and `live_test`, nothing to type in `data.json`. Only on evenings when a trade has closed: run `node tools/brokers.js data.json` after updating `data.json`, and copy each newly closed trade's charges and results into the last four columns of the Trades tab: "Trading 212 charges (USD)", "On Trading 212 (USD)", "IBKR charges (USD)" and "On IBKR (USD)". Where it says "Not there", leave the charges empty and write that text in the result column. The totals at the top of that tab add up by themselves. This never changes what is traded.
- Check `data.json` still parses, commit as JellyJrl (JellyJrl@users.noreply.github.com) and push to `main`. If a push stalls, add `-c push.negotiate=true`. The site updates about a minute later.

**8. Watchlist and tidy up.** Jelly made a TradingView watchlist called **Claude** to show what Claude trades. Keep it in step: every open position and working buy order on it, closed and expired ones off, and BITSTAMP:BTCUSD, BITSTAMP:ETHUSD and OANDA:XAUUSD always there, as the ones waiting for a signal. Leave Jelly's other watchlists alone.

- It shares the right-hand pane with the Pine logs, so do it after the scans: top icon on the right edge, and check that the name above the list is Claude.
- Add: the + above the list, type the symbols with commas between them, Enter. Remove: the bin at the end of a row, which shows when the pointer is on it. The rows move up after each one, so read the name before every click.

Then close the order ticket, press Cancel in the scanner settings, set the chart back to BITSTAMP:BTCUSD, check the scanner is still on it, save the Claude layout, close the tab.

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
- `backtest/claude_dip_scanner.pine`: the live scanner, saved in Jelly's TradingView as "Claude dip scanner". With country FUT it hands over futures prices for the basket and the month-end trades.
- `backtest/dips_any.pine`, `daily_export.pine`: the dips on any list of stocks, and daily prices of anything. See `RESEARCH.md`.
- Everything else in `backtest/` tested hand-picked stocks and is kept only as a record.

Practical notes: Pine allows about 40 data requests per script, so symbols go through in batches of 36. The chart plan allows 5 indicators, so take the scanner off before adding a test script. The layout saves itself now and then, so reloading may not bring the scanner back: when finished, delete the test script, add "Claude dip scanner" again from Indicators > My scripts and save the layout. An error inside a script shows up as silence in the log pane: check the study's legend for "Runtime error". A very tight stop tested on 5- or 15-minute candles looks far better than it is, so replay a sample on one-minute candles before believing it. Pine logs disappear about a second after they are drawn, so record them with a MutationObserver. The Pine editor re-indents typed code, so paste it.

## Jelly's preferences

- Do not edit Jelly's screeners (Momentum V3, uptrend, 20% / 1 Month V2), layouts (Dad) or indicators. Changing the ticker on Jelly's charts is fine.
- Ask before creating a new screener, layout or indicator; Jelly may need to delete something first.
- Claude may place, change and cancel paper orders without asking.
- The website must always match the Trading Log.

Paper trading only. Not financial advice.

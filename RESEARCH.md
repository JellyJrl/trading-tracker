# Research notes

**The question:** what is the best way to make $1,000,000 a year starting from $100,000?

**Where it stands (24 Dec 2026):** nothing tested makes 10x in a year reliably. The bar to beat is the live plan: 86% a year with a 42% worst drop for 2018-2026, and 53% a year for 2003-2026. Its best 12 months made 6.7x, a typical 12 months 1.8x.

## Starting a research session

1. Read `README.md`, this file, and `rules` and `fair_test` in `data.json`.
2. Work from Jelly's Chrome, where TradingView is signed in (Jelly starts the chat in the Claude side panel with TradingView open). Weekends are best. The evening check needs the Claude layout at 9:10pm UK, Monday to Friday, so keep research off it from 8:30pm on those days.
3. Pick ideas from "Not tried yet" or from Jelly. Write the exact rules down before running anything.
4. Record every result in the table below, good or bad. Put the headline ones on the site (`data.json`, `fair_test.facts`) and in the Trading Log (Fair test tab).
5. Don't change the live plan in a research session. Show Jelly the evidence and let Jelly decide.
6. Finish by putting the "Claude dip scanner" back on the Claude layout and saving it.

## What counts as better

- Tested on lists as they stood at the time, never on stocks or coins picked today.
- Settings chosen on one stretch of years and confirmed on another. The settings next to them have to work too.
- Costs included: 0.3% a round trip for stocks held for days, at least 0.05% or 1 cent a share each way for day trades.
- Run as one account together with the rest of the plan (`simWhole` in `backtest/account_sim.js`), not judged on the average trade. It should make more a year with the same worst drop or a smaller one, in both stretches.
- Within Jelly's cap of 5% risk per trade, and possible with one evening check a day or a couple of scheduled runs.
- Hundreds of tests have been run, so some will look brilliant by luck. When one does, look for the catch first: hindsight in the list, fills that couldn't happen, a stop and an entry inside the same candle, one freak year.
- Whatever passes runs on paper before it gets a real share of the account.

## Tried already

| Idea | Result |
|---|---|
| Buying sharp dips in strong stocks after broad sell-offs | **In the plan.** +42% a year alone in 2018-26, 79% wins |
| Bitcoin and Ether above their 50-day average | **In the plan.** +24% a year alone |
| Gold above its 200-day average | **In the plan.** +11% a year alone. Best of 14 markets tried with simple buy-only trend rules |
| Dips in India | Passed: lifts the plan to +104% a year. On hold because the paper account refuses Indian stocks |
| Dips in Canada, Australia, Japan and Europe | Made money in 7 of 8 groups, but about half as strong as the US. Adding them made the account worse |
| Dip variations: RSI levels, how lively the stock is, six-month gain, market filters, three buy depths, brackets or exit on a bounce | The live version was the best at account level |
| Grading stocks 3% to 5% | +80% a year against +86%, same worst drop |
| 10% risk per stock | 131% a year in 2018-26, but only 5% of 12-month stretches reached $1M. Over Jelly's cap |
| Coins at 100% and 200% of the account each | Reached $1M in 11% and 17% of 12-month stretches, with worst drops of 83% and 99% |
| 52-week-high breakouts | Lost 50% in 2015-20 and 93% in 2021-26 at 5% risk on fair lists. Looked great on hand-picked stocks |
| Contest-winner style: tight bases, flags, news gaps, tight stops | 23 versions, lost in 5 of 6 groups |
| 52-week highs, 12-month momentum held a month, one shorting rule | No reliable edge beyond the market itself (judged per trade) |
| Gap-ups on heavy volume, held 10 to 60 days | 10 versions tried. Not used in the plan |
| Jelly's TD9 + MACD | About breakeven |
| Ross Cameron's first pullback on small stocks | 929 trades, 33% wins, -0.3% a trade before costs, -0.8% after 1 cent a share each way |
| Opening breakout on the 20 busiest stocks | Breakeven before costs at a speed Claude can manage, -0.1% a trade after them |
| Trend basket: 24 to 48 currencies, bonds, commodities and stock indexes, 200-day breakouts up and down | **Best lead so far, not finished.** On futures prices to March 2024 it lifts the plan from 44% to 68% a year (2003 on) and from 64% to 93% (2018 on) with about the same worst drop. The rule made money in every decade since 1984. On prices without the roll, which is what a paper account sees on CFDs, the gain shrinks to between 6 and 18 points. Since April 2024 currencies were about flat and oil and gas lost, so it still has to pass on 2024-26 |
| Betting only on rises in that basket | Same return, but the worst drop grows from about 42% to 48-59%. The falls are what protect the account |
| Wider coin list: the 10 or 20 most traded coins each month, 20-day breakouts, sized by how much they move | At the same risk no better than Bitcoin and Ether alone (whole plan 82-83% a year either way) |
| Strong coins against weak ones, shorting falling coins, buying dips in coins | Worked until 2021 at best, lost or did nothing since |
| Monthly rotation into the 5 to 20 strongest US stocks | -25% to +4% a year since late 2021 on every US stock, vanished ones included. The market made 8% |
| Buying after big jumps or drops on heavy volume | Nothing: 0% to -3% against the market over the next three months. This is the price side of earnings surprises |
| Short-term losers against winners in big US stocks | Loses after costs at every holding time from 1 to 21 days |
| Dips in stock indexes | Fine until 2017, about zero since 2018 |
| Turn of the month in stock indexes | 3% to 5% a year, too small to matter |
| Selling volatility (VIX futures) while it falls | Good until 2017, about zero since 2018 |
| Busy-market rule at 1.2x or 1.3x instead of 1.5x | 4 to 13 points a year more with drops 2 to 4 points bigger. Too close to luck to change |
| More orders a night, or 10 to 16 slots with less risk each | No better than 5 orders and 8 slots |

## A check on the live plan

The TradingView test is missing about a quarter of the companies on its lists, mostly ones that were taken over or went bust. On a separate list of every US stock since 2021 (13,000 names, 6,000 of them since gone) the dip setups still beat the average stock: +0.56% over the next five days on busy days, +0.19% on quiet days, +0.04% for any strong stock. The vanished companies did no worse than the rest, so the missing ones do not flatter the plan.

## Not tried yet

- **Unlock India.** The biggest known improvement, and it only needs Jelly: open NSE:RELIANCE in TradingView, choose "Get real-time", accept the free agreement, then see if a paper order goes through.
- **Finish the trend basket.** Test it to today on symbols the paper account can trade. See first whether it takes real futures (they include the roll) or only CFDs and ETFs. `backtest/daily_export.pine` is ready for this.
- **Dips in other fast-moving markets like India.** Taiwan, South Korea, Brazil, Turkey, Thailand, Poland, Israel. Check that the paper account can trade them before testing.
- **Earnings surprises with the actual figures.** Beat by a lot against the forecast, using `request.earnings`. The price reaction alone showed nothing, so expect little.
- **Overnight holds.** Buy near the close and sell at the next open. Costs are the likely problem.

Tempting but not real: betting against small stocks that spike. The day's biggest gainer at the opening bell was lower by 11am on 67% of 271 days, but brokers rarely have those shares to lend, and the worst one went up another 149% in that time. A paper account would hide both problems.

## Things learned about testing in TradingView

- The plan keeps about 10,000 candles per symbol inside a day: one-minute data goes back about 5 weeks for busy stocks (up to a year for quiet ones), 5-minute about 6 months, 15-minute about 18 months. Daily data goes back decades.
- Volume inside the day comes from one exchange, about 5% of the real total. Compare it only with itself.
- `request.security_lower_tf('={"session":"extended","symbol":"NASDAQ:XXX"}', "1", f())` gives pre-market candles. Run it on a daily chart of BITSTAMP:BTCUSD so every day has a bar.
- A symbol TradingView doesn't know comes back as `na`, so check `not na(a)` before using the array.
- To run a script over a long list, change the symbols in its settings first and a tag second, and only read log lines carrying that tag.
- A stop much smaller than the candle looks far better in a test than it is. Replay a sample on one-minute candles.
- Finished results are kept in Jelly's Chrome (IndexedDB `claude_tests`, store `kv`): `r7`, `r5`, `coins`, `idx`, `stops` for the plan, `dt_scan`, `dt_trades3`, `dt_orb5b`, `dt_orb15`, `dt_orb1` for day trading.
- A paper account pays no interest and no roll on CFDs. Futures prices include the roll, so a test on them makes commodity and bond trends look better than the paper account will.
- Most slow ideas can be tested without TradingView: see `research/README.md`. `research/plan.js` replays the whole plan in seconds.
- To copy a big result out of the browser, return it as plain text in pieces (`trText`, `trPart` in `tools/test_runner.js`). Encoded data is blocked.
- Stock lists as they stood: https://github.com/fja05680/sp500 (S&P 500), dated Wikipedia revisions (other indexes), https://github.com/rreichel3/US-Stock-Symbols (every US stock, dated copies).

## Sessions

| Date | What was tested | Outcome |
|---|---|---|
| 22 Dec 2026 | Fair lists, 60-plus stock strategies, trend rules, other countries, the whole plan as one account | The current plan |
| 23 Dec 2026 | Grading by setup, bolder versions, Ross Cameron's day trading, opening breakouts | Plan unchanged |
| 24 Dec 2026 | Trend basket, wider coins, stock rotation, jumps, reversals, index dips, volatility, order limits, a check of the dips with vanished companies included | One lead: the trend basket. Needs TradingView to finish |

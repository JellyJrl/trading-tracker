# Test 5: does buying the five strongest work in markets nobody has looked at?

Written on 1 January 2027, before any price or result of these markets was seen (only file names and dates). Nothing here changes the live plan. KOSDAQ and TPEX were named as the two unseen markets in Round 1, on 25 December 2026.

**Question.** On a sell-off day the plan buys the five stocks with the biggest six-month gain. That choice was found on the same years it is judged on. Does it also pick better trades than chance on South Korea's second board (KOSDAQ) and Taiwan's (TPEX)?

**Data.** Every listed company on every day, so the ones that later vanished are in.

- Korea: https://github.com/FinanceData/marcap (Korea Exchange, every day since 1995). Trades from January 2003.
- Taiwan: https://github.com/joeycchen72/taiwan-market-history (both Taiwanese exchanges, every day since January 2014). Trades from January 2015. Only four-digit codes that don't start with 0, which leaves out funds, warrants and bonds.
- Prices are joined up with the exchange's own reference price for each day, so splits and rights issues are not taken for falls. In Taiwan that also takes out dividends.
- A day without trading in a stock counts as no price for that day.

**Rules, the same as the plan uses for South Korea and Taiwan.** Close above SMA 200, ATR(14) 3% to 10% of price, RSI(2) under 30, at least as high as 126 trading days ago, 20-day average turnover of $5M or more (yearly exchange rates from `research/dips_world.py`). That is a setup. A busy day has at least 4 times the median number of setups of the past 250 weekdays. Order only stocks up 20% or more in 126 days: buy limit 1 ATR below the close, next day only, target 1 ATR above the entry, stop 3 ATR below, out at the open after 10 trading days. 0.3% a round trip. 1R is the amount risked. The engine is `research/vanished/engine.py`, unchanged.

**Main number.** Busy days with more than five orders to choose from. Average result per filled trade in R of the five with the biggest six-month gain, minus the same for five picked at random from that day's orders (average of 2,000 random picks).

**Verdict, fixed now.**

- **Passes** if the five strongest beat random picks in both markets, and the 90% range for both together stays above zero (whole months drawn at random 4,000 times).
- **Fails** if they don't beat random picks in both together.
- Anything in between is **not settled**.

**Also shown, but not part of the verdict:** each half of the years, busy days from 1.5 times, the five weakest, all the orders that were left out, the result in percent, and harsher costs: share tax (0.2% Korea, 0.3% Taiwan), stops filled 1% worse, and no stop filled on a day that closes at its daily price limit (out at the next open).

**Second question, the rest of test 4.** The plan's Korean and Taiwanese orders came from a list of February 2021, with only companies that TradingView still knew. The same archives have the main boards (KOSPI and TWSE) complete. Companies that both have must give the same orders, or the engine is wrong. It fails, as in the US, if the average per trade falls by more than a third, for all busy-day orders or for the five strongest. Then the complete orders go into `plan_sim.py` in place of the old ones.

**Third question, only if the dips make money on both second boards:** the whole plan with KOSDAQ and TPEX as two more countries, same rules. Better means more a year with the same or a smaller worst drop in both 2015-20 and 2021-26, 60 runs with a random fifth of the orders never filled, every version missing the same ones. Expected beforehand: little, because the eight places are mostly full on those days.

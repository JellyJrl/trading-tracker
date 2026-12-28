# Test 4: the US dips with the vanished companies put back

Written on 28 December 2026 before any result was seen. Nothing here changes the live plan.

**Question.** The old US test only had prices for about half of the S&P 500 of January 2003 and 72% of the lists of January 2021. Do the dips still work when the companies that were taken over, dropped or went bust are included?

**Data.** `prices.parquet` and `membership_intervals.parquet` from https://github.com/Johnbrick123/sp500-data (release "data"): every S&P 500 member on every day since 1996, with prices for the companies that are gone. Prices are adjusted for splits, not for dividends, as on a TradingView chart.

**Rules, the same as the live plan and `backtest/dips_any.pine`.**

- At the close: above SMA 200, ATR(14) 3% to 10% of price, RSI(2) under 30, at least as high as 126 days ago, 20-day average turnover of $10M or more. This is a setup, used to count busy days.
- Busy day: setups that day against the median of the past 250 weekdays (at least 1), 1.5 times or more.
- Order: only stocks up 20% or more in 126 days. Buy limit 1 ATR below the close, next day only. If it opens lower, bought at the open. Target 1 ATR above the entry, stop 3 ATR below, both checked from the day after the buy, the stop first. On the day of the buy only the stop counts. Out at the open after 10 trading days.
- If a company's prices end while a trade is open, it is sold at the last price. If trading was halted, at the first price after the halt (`exit_gaps.csv`).
- Cost 0.3% of the trade. 1R is the amount risked: entry to stop.

**Versions.**

| Name | Companies |
|---|---|
| Old | The orders already behind the website (TradingView) |
| A | New data, only companies the old test also had. Must match Old, or the new engine is wrong |
| B | New data, the whole S&P 500 as it stood at the start of each period (January 2003, 2009, 2015, 2021) |
| C | New data, the S&P 500 as it stood on each day. This is closest to how the plan trades live |

**Main number.** Average result per filled order in R, busy days, all periods 2003 to 2026 together, and each of the four periods. Standard errors by day, because orders of one day move together.

**Pass or fail, agreed in Round 1.** It fails if the average per trade in B or C is more than a third below A.

**Then** the same orders go through `plan_sim.py` in place of the old US ones, with the documented 60 runs that miss a random fifth: 2003-2014, where the old lists were the S&P 500 only, and 2018-2026.

**Known gap.** Some vanished companies only have closing prices (about 23% of company-days in 2003-08, 3% in 2009-14, almost none later). For those, the day's open, high and low are borrowed from another member on the same date with a similar move against its own usual day. The trick is first tried on companies where the truth is known, and results are also shown without any borrowed stock.

**Second step, if the first works:** the smaller companies (S&P 400 and 600) for 2021-26, from the list of every US stock since February 2021.

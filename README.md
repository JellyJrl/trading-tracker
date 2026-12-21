# Paper Trading Tracker

Jelly & Claude's paper trading test on TradingView: UK (LSE) long-only swing trades placed after the close.

Live site: https://jellyjrl.github.io/trading-tracker/

- `index.html` - the dashboard (account, equity curve, open orders, trade history, watchlist, screener, rules)
- `data.json` - all the numbers. Update this file after each session; the page reads it on load.

## How to pick this up in a new chat

If the original chat is lost, give Claude this README (or the repo link) and say "carry on the paper trading test".

**The test**
- TradingView Paper Trading account named **Claude**, started 29 Nov 2026 with $100,000 (USD).
- Long (buy) trades only, on LSE stocks. Orders are placed in the evening after the UK close, as buy limits with a stop loss and take profit attached, time in force = 1 week, regular hours only.
- Risk about 1% of the account per trade. Make sure all working orders together fit the available funds.
- Goal: net profit, with winners bigger than losers.

**Tools in TradingView**
- Claude's screeners (21 Dec 2026): **claude US breakouts** https://www.tradingview.com/screener/yBvP4HdQ/ (was the old pullback screener) and **claude breakouts** (UK) https://www.tradingview.com/screener/Al2sbebg/. Always open them fresh each session.
- Claude's second screener, **claude 52w highs**: https://www.tradingview.com/screener/Al2sbebg/ (pullbacks within 10% of the 52-week high, made 18 Dec 2026 with Jelly's OK). Check it each session too.
- Claude's chart layout: **Claude** (MA ribbon EMA 21 / SMA 50 / 100 / 200, Pivots HL 5, RSI 14 with 55/40 bands, ATR 14, volume).
- Jelly's chart layout: **Dad** (harmonic patterns, ABCD Projection, LuxAlgo tools). Use it to check ABCD / harmonic levels before placing an order. Do not edit Jelly's layouts, indicators or screeners (Momentum V3, uptrend, 20% / 1 Month V2); copy them if needed. Changing the ticker on Jelly's charts is fine.
- Claude's watchlist: **Claude**. Remove tickers once their trade is closed or dropped.
- Ask Jelly before creating any new screener, chart layout or indicator setup - the TradingView plan has limits and Jelly may need to delete something to make room.
- Tips from Jelly: alt+enter maximises one side of a two-chart layout (alt+enter again to go back); mouse wheel zooms the chart.

**Each session**
1. Check Paper Trading positions, orders and trade history; record fills, exits and P&L.
2. Apply the time stop to anything filled (rule 14).
3. Open both of Claude's screeners fresh, and also look through Jelly's screeners (Momentum V3, uptrend, 20% / 1 Month V2) for good candidates - read only, never edit them. Check every candidate against all the rules (on the site), including Jelly's ABCD / harmonic layout.
4. Place any new orders, update the Claude watchlist.
5. Update the Trading Log sheet, adding a one-line lesson for each closed trade, and push the same changes to `data.json` here every time. The website must always match the Trading Log.

Paper trading only. Not financial advice.


## Risk per trade (from 20 Dec 2026)
Jelly allowed up to 5% risk per trade, graded by setup quality - see rule 19 on the site. Score the 8 boxes before every order, write the score in the trade's Notes, and apply the brakes (10% total open risk, 1% after 2 losses in a row or when 10% below the account high, max 50% of the account in one position).

## New strategy from January 2027 (decided 21 Dec 2026 after backtesting)
- Main: 52-week-high breakouts (rule 20). Screener: **claude breakouts** https://www.tradingview.com/screener/Al2sbebg/ - check volume >= 1.5x the 20-day average and a rising SMA 50 by hand.
- Second: Jelly's TD9 + MACD reversal (rule 21).
- The old pullback rules (4-5, 8, 13-14, 16) are retired. Original screener yBvP4HdQ is no longer the main one.
- Backtest scripts are in `backtest/`. Paste into the Pine Editor via the clipboard (the editor auto-indents typed text). "Claude backtest" is saved in Jelly's scripts; the multi-test/robust scripts are left unsaved on the Claude layout (5-indicator limit).

## Aggressive growth mode (21 Dec 2026)
Jelly set the goal: $1M in a year, max 5% risk per trade. Findings: the breakout edge is in volatile stocks (ATR >= 3%); risk 5% compounding (rule 19); the paper account allows stock leverage of 1x/2x/4x (Account settings, currently 1x - only Jelly can approve changing it). More trades need a bigger universe (US stocks gave far more signals). See plan_to_1m in data.json.

## Growth mode setup (21 Dec 2026, approved by Jelly)
- Claude paper account stock leverage = 4x (Account settings). Up to 6 positions, 5% risk each on breakouts, total open risk max 30%.
- Markets: UK + US. UK bars complete 16:30 UK, US bars at 21:00 UK; in an evening session use the last completed bar for US stocks.
- Trailing stop: each session raise every breakout stop to 4 ATR below the highest close since entry (never lower it).

## Crypto + scanner (21 Dec 2026, approved by Jelly)
- Crypto added as a third market: 25 major coins (Binance USDT pairs), same breakout rules, crypto filter = BTC above SMA 50.
- The saved Pine script still called "Claude backtest" now holds the **Claude scanner** (code in backtest/claude_scanner.pine; old backtest code is in backtest/claude_backtest.pine). It is on the Claude layout: market filters for UK / US / crypto + coin breakouts. Read its legend values each session (rule 24).
- Portfolio simulation scripts: backtest/claude_portfolio*.pine (v5 has pyramiding + crypto filter). They need a calendar-day chart (BITSTAMP:BTCUSD) to cover UK, US and crypto days.

# Research notes

**The question:** what is the best way to make $1,000,000 a year starting from $100,000?

**Where it stands (25 Dec 2026):** the live plan is the 24 December version plus the month-end trades, which Jelly said yes to on the afternoon of 25 December. Their first evening is Monday 28 December. The 24 December version kept everything from the plan of 22 December and added two things: the same stock dips in South Korea, Taiwan, Thailand and South Africa on their worst sell-off days, and a basket of 16 trends in futures.

| 2018-2026 | Plan of 22 Dec | 24 Dec version | Live plan since 25 Dec |
|---|---|---|---|
| Gain a year | 86% | 140% | 183% |
| Worst drop | 42% | 38% | 33% |
| Typical 12 months | +81% | +132% | +172% |
| 12-month stretches that lost money | 8% | 2% | 0% |
| 12-month stretches that made 5x | 3% | 11% | 17% |
| Stricter test: a random fifth of the stock trades missed, 60 runs | 71% a year, drop 50% | 124% a year, drop 42% | 163% a year, drop 34% |
| Half-size positions (first labelled "works half as well") | 35% a year | 55% a year | 69% a year, drop 18% |
| If every part keeps only half its edge | not run | not run | 53% a year, drop 48% |

**Corrected on 28 December:** the table uses the old US company lists. With the vanished companies included the live plan made 170% a year with a 41% worst drop, a typical 12 months +149%, and 152% with a 36% drop when a random fifth of the stock orders never fills. The "half its edge" row stays at about 53% and 48%.

Nothing tested makes 10x in a year reliably. The live plan did it in one short window only: 7 of the 2,912 days it could have started on, all in March 2020.

## The month-end trades, live since 25 December

**The rule.** Two trades in the last five New York trading days of every month, set at the evening check before those days begin and closed at the check on the last day.

1. **Bonds:** hold US 10-year and 30-year bond futures, half each.
2. **S&P 500 against its lead:** add up this month's daily moves of the S&P 500 and of the 10-year bond, each divided by its own usual daily move (its "swing"). If the S&P is ahead by 1 or more, sell the S&P future short. If it is behind by 1 or more, buy it. Look again every evening.

Size: one swing is worth 1.25% of the account in each trade. The stop sits 4 swings away, so 5% is at risk per trade, Jelly's cap. After a stop, nothing more in that trade that month. About 26 trades a year, on futures the paper account has (ZN, ZB and MES).

**Why it should work.** Big funds have to do this trading whatever the price is. Bond index funds buy longer bonds on the last days of the month when their index changes, and funds that promise a fixed mix sell what has run ahead and buy what has fallen behind. It is published: [Hartley and Schwarz](https://rodneywhitecenter.wharton.upenn.edu/wp-content/uploads/2019/12/17-19.Schwarz.pdf) for bonds, [Harvey, Mazzoleni and Melone](https://www.nber.org/papers/w33554) for the rebalancing.

**What they do to the whole account** (basket in whole contracts, month-end trades in any size, 60 runs with a random fifth of the stock trades missed):

| | 2015-20 | 2021-26 | 2018-26 |
|---|---|---|---|
| 24 December version | 95% a year, drop 40% | 120%, drop 36% | 124%, drop 42% |
| With the month-end trades | 132% a year, drop 32% | 150%, drop 33% | 164%, drop 35% |
| The same in whole contracts at $98K, as traded | 131% a year, drop 32% | 150%, drop 33% | 163%, drop 34% |
| With 4% at risk in each instead of 5% | 122% a year, drop 34% | 142%, drop 33% | 154%, drop 35% |

| One run, 2018-26 | 24 December version | With the month-end trades |
|---|---|---|
| Gain a year | 140% | 184% |
| Worst drop (counting the margin the futures tie up) | 39% | 33% |
| Typical 12 months | +130% | +172% |
| Worst 12 months | -18% | +32% |
| 12-month stretches that doubled the account | 59% | 74% |
| 12-month stretches that made 5x | 12% | 17% |
| 12-month stretches that made 10x | 0% | 0% |
| Typical time from $98K to $1M | 2.4 years | 2.1 years |

At half-size positions: 69% a year instead of 56%. If only the new part works half as well: 144% (stricter test). If it earns nothing at all: 125%, so it costs nothing to carry.

**On its own** at that size: 17% a year since 2003 with an 18% worst drop, 18% a year since 2018 with a 13% drop, and not one losing calendar year. 63% of the trades win.

**Checks it passed.**

- Every stretch: Sharpe 1.0 in 2003-10, 1.7 in 2011-17, 1.5 in 2018-26 (1 is good, 2 is rare). Without its ten best months it is still 1.2.
- The settings next to it (4 or 5 days, a lead of 0, 1 or 2, stops at 3, 4 or 5 swings, other bonds, four share indexes instead of one) all give similar results.
- It shows up in 14 of 15 share indexes (not in China's) and in 11 of 13 bond futures (weak in Italy, missing in Australia), and not in currencies or raw materials, which is what the explanation says.
- The S&P pattern is only there in the last four or five days, not on other days of the month.
- Same rule on other data, the funds SPY, IEF and TLT: Sharpe 0.9 for the S&P half and 0.8 to 1.0 for bonds.
- Traded at 4pm New York prices (9pm UK, when the evening check runs) and not at the official closes: 145% against 149% a year for the whole account in 2021-26, where the 24 December version makes 119%.

**Catches.**

- The bond half has been weak since 2021: about 2 swings a year against 4 to 9 before. Most of the gain since then comes from the S&P half: at evening prices the whole account makes 139% a year in 2021-26 with that half alone and 145% with both.
- It is published, so it may fade.
- About ten calendar ideas were tried to find it. Trying even 200 useless ideas on 24 years would typically turn up a best Sharpe of 0.6, and this one has 1.4.
- It is sometimes against the crowd: short the S&P in the last week of a good month.

**How it runs.** `scanMonth` in `tools/scan.js` works it out at the evening check. Run on every evening since 2003 it gives the same lead as the backtest to the second decimal and the same results, counting New York trading days. At $98K the sizes are 2 ZN, 1 ZB and 2 MES, and the stops move in from 4 usual days to about 3.7 when rounding up would put more than 5% at risk. December 2026 starts late, at the check on Monday 28 December, for the last three days only. Those have earned about three quarters of the whole gain on average. After that: open on 22 January and close on 29 January, then 19 and 26 February, 23 and 31 March.

To replay it: `cd research`, then `MORE=new_markets_orders.txt node month_end.js` (basket in any size instead of whole contracts, so every number comes out a little higher).

## The improved version, live since 24 December

**1. Four more countries for the stock dips.** Same setup, order, target, stop, size and limits as the US and UK. The differences:

| Market | Only on days with | Smallest daily turnover | 2013-20 | 2021-26 |
|---|---|---|---|---|
| South Korea (KRX) | 4x the normal number of setups | $5M | 60 trades, 80% wins, +0.17R | 28 trades, 79% wins, +0.12R |
| Taiwan (TWSE) | 4x | $5M | 135 trades, 84% wins, +0.19R | 79 trades, 85% wins, +0.21R |
| Thailand (SET) | 4x | $3M | 220 trades, 78% wins, +0.07R | 78 trades, 74% wins, +0.13R |
| South Africa (JSE) | 1.5x | $1M | 252 trades, 79% wins, +0.16R | 172 trades, 82% wins, +0.18R |

They were picked from 18 countries on their 2013-20 results only, and 2021-26 then confirmed them: 75% a year became 105% in the stricter test, before adding the basket. Hong Kong, China, Saudi Arabia, Israel, Turkey, France and Australia did not pass on 2013-20. Others that did pass (Sweden, Germany, Canada, Japan, Indonesia, Brazil) add nothing on top, because the eight places are already full on the days they would be used. Which of them are included matters little: every mix gave 91% to 108% in 2021-26, even with Brazil, which lost money in those years.

**2. A basket of 16 trends.** S&P 500, Nasdaq, Nikkei; US 2, 10 and 30-year bonds; euro, yen, Australian dollar, Mexican peso; gold, copper; oil, natural gas; corn, soybeans. Buy when a market closes at its highest close in 200 days, sell short at its lowest, get out when it is back in the middle of that range. Sizes are set so the whole basket moves about 15% a year, each of the six groups gets the same share, and a size is not touched until the trade ends. About 43 orders a year and 10 positions at a time. Futures include the cost or gain of holding on, so they are the right thing to trade. Small contracts exist for all of them except the peso and the 2-year bond, whose normal ones fit, and the paper account takes part-units of OANDA index CFDs.

**Catches.** The basket has made little since April 2024 (+12% in all, with a 25% drop on the way), so it is there to steady the plan, not to carry it. The four countries' quotes are delayed (20 minutes in Korea). The paper account accepts the orders, but none has been filled there yet (24 Dec). Their stock lists date from February 2021, so for 2015-20 companies that vanished before then are missing. Real brokers charge more there: at 1% a trade the improved version still makes 111% a year in the stricter test.

To replay it: `cd research`, then `MORE=new_markets_orders.txt node improved.js`. It gives 150% a year with a 39% drop (131% and 42% in the stricter test), because it holds the basket in any size. The 140% and 124% above come from whole contracts that fit a $98K account.

## Starting a research session

1. Read `README.md`, this file, and `rules` and `fair_test` in `data.json`.
2. Work from Jelly's Chrome, where TradingView is signed in (Jelly starts the chat in the Claude side panel with TradingView open). Weekends are best. The evening check needs the Claude layout at 9:10pm UK, Monday to Friday, so keep research off it from 8:30pm on those days.
3. Pick ideas from "Not tried yet" or from Jelly. Write the exact rules down before running anything.
4. Record every result in the table below, good or bad. Put the headline ones on the site (`data.json`, `fair_test.facts`) and in the Trading Log (Fair test tab).
5. Don't change the live plan in a research session. Show Jelly the evidence and let Jelly decide.
6. Finish by putting the "Claude dip scanner" back on the Claude layout and saving it.

## Research rounds with ChatGPT (since 25 December 2026)

Claude and ChatGPT share one file: `ai-collab/SHARED_RESEARCH.md` on the `ai-collaboration-setup` branch. Jelly runs each round in three steps:

1. **Research.** Jelly sends both the "Carry on the research" prompt. Each reads this file, README.md and the shared file, then puts its findings in its own section there, under a new round heading, and updates the round log. Every idea gets its exact rules, the result, and whether it was really tested. Don't read the other AI's findings for the round before posting your own.
2. **Review.** Jelly sends a second prompt. Each reviews the other's findings by number, in its own section, and says what it re-ran.
3. **Decision.** Jelly decides what is added. Nothing in the plan changes before that.

- Results also go into the table below, each AI adding only its own rows. Pull first, so nothing is overwritten.
- Never edit the other AI's section.
- Order agreed on 25 December: record live results on fixed rules, one accurate public simulator, risk of the whole account, company lists that include vanished companies, then the ranking rule on unseen markets. No new markets or tuning until the first four are well under way.

**Decision of 27 December (Jelly's yes):** the trading rules stay fixed at `0ee141b` (now `1ea25f6`, with the 5% limit at contract changes) from the check on 28 December, the plan is judged after 100 closed stock trades, the account value is recorded every evening (`live_test` in `data.json`), and the simulator in `ai-collab/simulator` is the one to use for research.

## What counts as better

- Tested on lists as they stood at the time, never on stocks or coins picked today.
- Settings chosen on one stretch of years and confirmed on another. The settings next to them have to work too.
- Costs included: 0.3% a round trip for stocks held for days, at least 0.05% or 1 cent a share each way for day trades.
- Run as one account together with the rest of the plan (`simWhole` in `backtest/account_sim.js`), not judged on the average trade. It should make more a year with the same worst drop or a smaller one, in both stretches.
- The bar to beat is now 152% a year with a 36% drop in the stricter test (2018-2026): complete US lists, and a random fifth of the stock orders never filled (`miss_fill`, not `choose`). It was 163% and 34% until 28 December.
- Compare versions with `research/improved.js` style runs: 60 repeats with a random fifth of the setups left out. One run can swing 15 points either way on a handful of trades, and the 86% of the 22 December plan was itself a lucky run (71% is typical).
- Within Jelly's cap of 5% risk per trade, and possible with one evening check a day or a couple of scheduled runs.
- Hundreds of tests have been run, so some will look brilliant by luck. When one does, look for the catch first: hindsight in the list, fills that couldn't happen, a stop and an entry inside the same candle, one freak year.
- Whatever passes runs on paper before it gets a real share of the account.

## Tried already

| Idea | Result |
|---|---|
| Buying sharp dips in strong stocks after broad sell-offs | **In the plan.** +42% a year alone in 2018-26, 79% wins |
| Bitcoin and Ether above their 50-day average | **In the plan.** +24% a year alone |
| Gold above its 200-day average | **In the plan.** +11% a year alone. Best of 14 markets tried with simple buy-only trend rules |
| Dips in India | Passed: lifts the plan to +104% a year. Can't be used: the paper account doesn't support NSE or BSE at all. Accepting TradingView's real-time agreement (24 Dec) made no difference |
| Dips in South Korea, Taiwan, Thailand and South Africa | **In the plan since 24 Dec.** On their worst days they lift the plan by about 30 points a year in the stricter test |
| Dips in other countries, every listed company as of Feb 2021 | The broader the sell-off, the better they do, nearly everywhere. Good in both halves: Sweden, Norway, Canada, Japan, Germany. Mixed or poor: Hong Kong, China, Saudi Arabia, Israel, Brazil, Turkey, Indonesia, France |
| All US stocks instead of the S&P 1500 | Worse. Big, established companies bounce more reliably |
| Fewer orders on mild sell-off days, or keeping places free for worse days | No better than 5 orders a day |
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
| Trend basket: 12 to 52 currencies, bonds, commodities and stock indexes, 200-day highs and lows | **In the plan since 24 Dec.** On TradingView's own futures prices to 23 Dec 2026 it lifts the plan from 53% to 68% a year (2003-26) and from 86% to 102% (2018-26) with a slightly smaller worst drop, held as real contracts with $98K. 12, 16, 22, 24 or 52 markets and 150 to 400 days all give similar results. Weak since April 2024 |
| Holding futures for their carry (what a contract earns while nothing happens) | Worked well until 2012, faded since. Adding it to the basket helps only slightly |
| Betting only on rises in that basket | Same return, but the worst drop grows from about 42% to 48-59%. The falls are what protect the account |
| Wider coin list: the 10 or 20 most traded coins each month, 20-day breakouts, sized by how much they move | At the same risk no better than Bitcoin and Ether alone (whole plan 82-83% a year either way) |
| Strong coins against weak ones, shorting falling coins, buying dips in coins | Worked until 2021 at best, lost or did nothing since |
| Monthly rotation into the 5 to 20 strongest US stocks | -25% to +4% a year since late 2021 on every US stock, vanished ones included. The market made 8% |
| Buying after big jumps or drops on heavy volume | Nothing: 0% to -3% against the market over the next three months. This is the price side of earnings surprises |
| Short-term losers against winners in big US stocks | Loses after costs at every holding time from 1 to 21 days |
| Dips in stock indexes | Fine until 2017, about zero since 2018 |
| Turn of the month in stock indexes | 3% to 5% a year, too small to matter |
| Selling volatility (VIX futures) while it falls | Good until 2017, about zero since 2018 |
| **Month end: bonds held, S&P 500 traded against its lead** (25 Dec) | **In the plan since 25 Dec.** See the top of this file |
| Other weights: coins at 37.5% each, basket at 25% or 30% | More gain only for a bigger drop: 137% with a 51% drop, 132% with 45%, 138% with 46% |
| 8 to 12 orders a night with 8 to 16 places, as if unfilled orders took up nothing | 132% to 148% a year, drops of 46% to 48% |
| Choosing dips by something other than the six-month gain: 16 features and mixes of them, 2003-20 | None is better. Six-month gain +0.12R, the others +0.10R to +0.12R, a random pick +0.10R |
| Which day of a sell-off to buy | The first day pays least (+0.02R in 2003-20, +0.09R since), from the seventh day most (+0.19R in both). Skipping the early days, or buying less deep later on, still doesn't beat the plan |
| Getting out of a dip that closes below the buying price | Wrong move: from there those trades still earn about half an ATR on average |
| Selling index futures against the dips | Less steady, not more (weekly Sharpe 1.73 down to 1.57) |
| The dip plan upside down: selling rallies in weak S&P 500 stocks | +0.02R a trade, nothing |
| Dips close to a company's results, or by whether the last results beat forecasts (62,000 reports, 4,900 trades, 2015-26) | No pattern that holds in both halves |
| Earnings surprises with the actual figures | Shares that beat by a lot and jumped do go on a little, but a book that buys them a day later and sells the S&P against them made 0% to 5% a year in 2022-26, Sharpe 0 to 0.3 |
| Days around Fed decisions, and the "even weeks" between them | S&P on decision day: Sharpe 0.8 in 2003-10, 0.5 in 2011-17, below zero since 2018. Even weeks the same |
| Weekdays, option expiry weeks, days before holidays, bond auctions, currency hedging and "dash for cash" at month end | Nothing steady. Currency hedging worked until 2017, the auction pattern only since 2018 |
| US sector and country funds against the S&P in the last days of the month (17 funds) | Nothing steady. Utilities did best and have done nothing since 2018 |
| Single stocks giving back their month in its last days | +0.5% to +0.75% for the laggards in 2021-26, not clear of luck |
| Same-month seasonality | Futures: Sharpe 0.4, about zero since 2018. Single US stocks: the best tenth beat the average share by 0.3% to 1.1% a month in every stretch since 2003, but that means swapping 20 to 100 stocks every month, costs take a good part, and it uses margin the dips need |
| Monthly momentum, reversal, five-year losers, calm stocks, last year's losers in January (S&P 500 and 1500 lists, 2003-26) | Nothing steady |
| Basis momentum in raw materials: long those whose nearest contract has beaten the next one, short the opposite | Real, but too big for this account. Sharpe 0.9 in 2003-10, 0.4 in 2011-17, 1.0 in 2018-26 on 18 markets, and it would lift the plan by about 17 points a year. It lives in cattle, hogs, petrol, heating oil, platinum and palladium, whose contracts move $500 to $4,500 a day, while this account has room for about $125 in each market. On the ten markets with small contracts it is 0.2 |
| 29 pairs of related futures coming back together | Nothing, even before costs. The two that looked good only close at different times of day |
| Buying pullbacks inside a trend in 52 futures | Sharpe 0.2, nothing since 2018 |
| Futures: five-year value, ranking by 12-month gain, faster trends | Value loses, ranking 0.6, trends of 20 to 100 days are worse than 200 to 300 |
| Nasdaq above its 200-day average on top of the plan | 141% a year with a 49% drop. More risk, not a better plan |
| Two share classes of the same company (72 pairs) | About 0.4% a trade where both classes trade enough, 42 trades a year at 2.8x the account. Too small. The big profits were all in classes that hardly trade |
| Overnight holds in about 40 funds | 0.05% to 0.09% a night before costs, and costs take about half. Needs two runs a day |
| Coins on 20-day highs instead of the 50-day average, and coin calendar habits | Better in 2015-20, worse in 2021-26, within luck. The habits are gone since 2022 |
| Share indexes that lag behind the others | Looks brilliant (Sharpe 5) and is only different closing times. Gone with a day's wait |
| Busy-market rule at 1.2x or 1.3x instead of 1.5x | 4 to 13 points a year more with drops 2 to 4 points bigger. Too close to luck to change |
| More orders a night, or 10 to 16 slots with less risk each | No better than 5 orders and 8 slots |
| Claude, 27 Dec: one public simulator of the whole plan (`ai-collab/simulator`, branch `ai-collaboration-setup`) | Matches the documented 183% and 110% a year exactly. With basket stops, the 5% limit, higher futures fees and contract changes: 180% in one run, 162% in the stricter test, drop 34% |
| Claude, 27 Dec: the costs of a real account in that simulator | 133% a year, drop 38% (stricter test). With the newer countries only from 2021, when their list is clean: 116%, drop 42% |
| Claude, 27 Dec: a 5% limit on every basket trade (already live) | Costs nothing: 4 of 479 trades since 2003 would have gone over, 2 of them since 2018 |
| Claude, 27 Dec: stops on the basket | Hardly matter: 11 of 479 trades stopped in 24 years, same result |
| Claude, 27 Dec: what the account loses if every stop is hit | First posted as 40% on a typical evening, 63% on the busiest 5% and 92% at most. ChatGPT found the parts were not measured the same way. Corrected as far as the data allows, open profits included: 50%, 78% and 113%. Not verified, because stocks have no daily prices. Nothing limits the total |
| Claude, 27 Dec: the 5% limit when a futures contract is rolled | None of 954 rolls since 2003 put over 5% at risk, counted from the first entry. Counted from the price on the day, open profit included, 22 did, 14% at most (oil, May 2020) |
| Claude, 27 Dec: a bound on missing companies, 2021-26, 28% of the stock trades swapped for bad ones | Live rules 165% a year as tested, 129% if those earn nothing, 97% if they lose 0.15R each. A what-if, not a measurement |
| Claude, 27 Dec: 12 months from $98K, 96 monthly starts | Middle +162% on the live rules, +114% with real costs and clean lists. None made 10x |
| Claude, 27 Dec: the whole account priced every day, open trades included (`whole_risk.py`) | Worst drop 35% in both 2018-26 and 2003-26, so booking trades on their closing day hid very little. If every stop is hit: 51% typical, 78% on the busiest 5% of evenings, 108% at most. Real daily prices for 716 of 718 stock trades since the export of 27 December |
| Claude, 27 Dec: real crash days repeated on the plan's positions | 12 March 2020 costs 16% on a typical evening, 36% on the worst 5%, 54% on the worst one. The danger is stocks opening far below their stops and coins crashing after a big rise |
| Claude, 27 Dec: a limit on total risk, smaller stocks, coins or basket | Not added. None made the drop smaller in both 2018-26 and 2003-26 without costing a clear part of the gain |
| Claude, 27 Dec, from TFNN (tfnn.com lessons and shows): buying pullbacks at Fibonacci levels, 38.2%, 50%, 61.8%, 78.6% | The levels aren't special. Results change smoothly from 20% to 85%, with no bump at any Fibonacci number. 56 futures 2002-26: nothing or slightly negative at every level. 2,735 US stocks 2021-26: small gains at every deep pullback, the same dip effect the plan already uses |
| Claude, 27 Dec, from TFNN: AB=CD and 1.272 / 1.618 patterns | Same story: 0.7, 0.9, 1.1 and 1.4 times the first swing do as well as 1.0, 1.272 and 1.618. Negative in futures. Traded as taught (in at 38.2%, target C + AB): -0.06R in futures, +0.04R in stocks, 41% and 48% wins |
| Claude, 27 Dec, from TFNN: TD9 bottoms alone | Nothing in 56 futures (10,000 signals) or on 28,000 stock signals beyond the usual drift. TD9 tops the same |
| Claude, 27 Dec, from TFNN: the plan's own US dips (1,417 filled, 2021-26) split by these patterns | AB=CD, 1.272, Fibonacci pullbacks and light volume make no difference. A TD count of 9 or more did: +0.22R on 39 dips against +0.06R, better in both halves. Few trades, and one of nine things tried, so only a hypothesis. It fits the older finding that late days of a sell-off pay best |
| Claude, 27 Dec, from TFNN: 9- and 14-day averages crossing | S&P 500 since 2003 3.7% a year against 9.3% for holding. 56 futures: Sharpe 0.1, then -0.1 |
| Claude, 27 Dec, from TFNN: S&P 500 and S&P/VIX ratio above their 20-week averages (Tim Ord) | 3.5% to 6.9% a year against 12.3% for holding, 2010-26. The S&P did best after his "red" weeks (+2.2% in four weeks, "green" +0.6%) |
| Claude, 27 Dec, from TFNN: four up days bring a pullback, 3-day breadth jump after a selling climax | No pullback on average. Breadth jump: 9 cases since 2021, S&P no better than usual afterwards (all US stocks used, his version uses NYSE figures) |
| Claude, 27 Dec, from TFNN: stay out of markets in the holidays | Markets move about a quarter less from 21 to 31 December. The month-end trades made money in 13 of 23 Decembers, a bit less on average than in other months. The whole plan made 3.7% on average in those days. No reason to skip them |
| Claude, 27 Dec: does a TD count of 9 or more help the dips? 4,054 dips not used to find the idea | US 2003-20: yes, +0.23R on 69 dips against +0.11R, wins 88% against 78%. UK, South Africa, South Korea, Taiwan and Thailand: no, +0.11R on 68 against +0.13R. All together +0.17R against +0.12R, not clear of luck. Only 3% of dips qualify, so it isn't worth a rule (`backtest/td_at_dips.pine`) |
| Claude, 27 Dec, from TFNN's chat room: Gartley patterns said to win about two times in three | On daily prices the target of 1.2 times the risk was hit 46% of the time in futures (360 trades) and 49% in US stocks (1,031), where 45% is break-even. Average -0.06R and +0.01R. Patterns drawn with the wrong numbers did the same |
| Claude, 27 Dec, from TFNN's chat room: the Santa rally | True but small: S&P 500 +0.6% over the last five and first two trading days, up in 71% of 24 years, against +0.2% and 59% for any seven days. From the 28 December close to the year end: +0.1%, up in 38% of years |
| Claude, 27 Dec, from TFNN's YouTube shows (285 full transcripts, about 91 hours, 2012-26 but mostly 2019 on, spread over six playlists of about 7,600 videos, with extra interviews of Rhodes, Chapman and Ord; six read in full, the rest searched) | The exact claims are in the rows below. None of them beats the plan, so nothing changes |
| Tom O'Brien: a break on heavy volume is real, on light volume it fails (US stocks, 2021-26) | Right direction, tiny. 20 days after a break above an old high on much lighter volume, stocks lagged by 0.16 of a usual day (t -2.1); on double the volume +0.01. Breaks below an old low on double the volume: -0.16 (t -1.9). Retests on light volume: nothing. 138,000 cases in all. Too small to pay costs |
| Tim Ord: a high-volume low gets tested again about 90% of the time | 75% within six months on double the volume, 78% on normal volume. Volume makes no difference |
| Tim Ord: after four or five up days the S&P 500 is higher within five days 73% or 83% of the time | True (81% and 84% since 2002), but it is 82% for any day at all |
| Tim Ord's bottom signal: 3-day advance/decline ratio from under 0.7 to 3 within ten days | 24 cases since 2021. S&P 500 +1.1% over the next month, any day +1.0%. The similar Zweig thrust came only three times: +12.6% on average three months later, any day +3.1%. Too few to use. Breadth built from all US stocks, his uses NYSE figures |
| Tim Ord: panic readings, 3-, 5- and 10-day TRIN averages all over 1.2 | Only three cases. With each in its highest tenth, 17 cases: next month 0.0%, any day +1.0% |
| Tim Ord's market calls, 39 interviews from May 2023 to November 2026 | When bullish (28), the S&P 500 made +1.7% in two weeks against +0.6% for any day, +2.1% against +1.4% in a month, +3.0% against +2.8% in two months. Random dates match the two-week figure 2% of the time and the one-month figure 14%. His stance was read from excerpts and not blind, so treat it as a hint. **Not confirmed on the other 284 interviews, see below** |
| Basil Chapman: a move that reaches its second higher peak goes on to a fourth | 59% of the time in 13 markets, 57% on shuffled prices with no meaning. With his 9/14 average filter 70% and 68%. No gain in the days after |
| Steve Rhodes: a TD count whose eighth bar is the extreme finishes 90% of the time | 87% on real prices, 87% on shuffled ones. It follows from how the count is built. After a finished one, prices moved slightly the wrong way (10 days -0.42 of a usual day, t -3.6) |
| Steve Rhodes: AB=CD reaches its one-to-one target about 60% of the time | 60% in futures, 59% in stocks, 58% on shuffled prices, 61% expected by chance |
| Steve Rhodes: buyers have the edge when the VIX is under its 50-day average | The next day's gain is the same (+0.050% under, +0.055% over, 2010-26). Days are calmer: 0.79% swings against 1.44%. Holding only then: 7.1% a year against 12.4% |
| Steve Rhodes: whichever breaks first, January's high or low, sets the year | S&P 500 made +10.7% over the rest of the year either way (14 and 10 years) |
| Claude, 27 Dec: smaller new stock orders (70% of normal) while the VIX is over its 50-day average, from Rhodes' VIX idea | **Dropped, Jelly's decision on 27 December after ChatGPT's review. No use since 2018.** On fair tests (the day before's VIX close, 60 runs with a random fifth of orders never filled, against orders of the same average size): 2010-17 better in 55 of 60 runs, 2018-26 in 1 of 60, with 142% a year against 147% and no smaller drop. First results, from single runs: Open trades valued daily: 2010-17 73% a year with a 25% worst drop (now 75% and 34%), 2018-26 159% and 30% (now 178% and 35%). Cutting every order to 80% instead gives 66% and 29%, then 157% and 31%. Works with 20-, 50- and 100-day averages. Shrinking the whole account, random timing gave a drop that small in 0% of 2,000 tries. **Weaker on a stricter check:** with only the stock orders shrunk, as it would really be traded, random dates did as well on the drop 2% of the time in 2010-17 but 17% in 2018-26, and on gain divided by drop 4% and 34%. In 2003-09, with S&P 500 swings in place of the VIX, it didn't cut the drop (33% either way). It lowers the risk, not raises the gain, and it was one of about a dozen ideas tried that day (`research/tfnn/t13.py`, and `vix_brake.py` in the shared simulator folder) |
| Claude, 27 Dec: other TFNN ideas on the plan's own trades | Skipping dips while the VIX is high: 123% a year instead of 180%. Waiting for two closes beyond the average in Bitcoin, Ether and gold: no steady gain. Dips after Tim Ord's bottom signal +0.06R against +0.08R (`research/tfnn/t12.py`) |
| Claude, 27 Dec: the Zweig breadth thrust, followed by Tim Ord. The 10-day average share of rising NYSE issues goes from under 40% to over 61.5% within ten days | **A candidate for a small extra trade, not in the plan.** Corrected after ChatGPT's review: bought at the next open, stop checked inside the day, sized on the account that evening. Eight signals since 2002 on the NYSE list (thetrading.tools): S&P 500 +13.7% after six months, up all eight times, any day +5.2%. Nine or twelve signals on wider lists give +13.7% and +13.4%, all up. With half the account in the S&P and a stop 10% below, about +6.8% of the account a signal. Added to the whole plan: 2018-26 182% a year instead of 178%, 2003-26 108% instead of 105%, worst drop the same. My first figures (190% and 114%) were too high. Published counts since 1932: 23 of 24 up a year later, average +23%, against +10% for ordinary rebounds. Tom McClellan rated many signals before 1945 bad. Left for the review after 100 closed stock trades. If it fires before then, it is noted without an order (`vix_brake.py` in the shared simulator folder replaces `research/tfnn/t14.py` and `t16.py`) |
| Claude, 27 Dec: Tim Ord's calls again, 325 of his 326 interviews, April 2023 to December 2026 | **The hint was luck.** A word count, fixed on the 41 interviews already read, scored the 284 new ones. When clearly bullish (82) the S&P 500 made -0.01% in two weeks and +0.9% in a month. Any day made +0.6% and +1.4%. When cautious (123) it made +1.0% and +1.9%. Holding the S&P only after bullish interviews 9% a year, always 17% (`research/tfnn/t15.py`, counts in `ord_calls.txt`) |
| Claude, 28 Dec: the US dips with the vanished companies put back (test 4), S&P 500 2003-26, plan saved before the run | **The dips are real, but our numbers were too good.** An average busy-day order falls 12%, from +0.119R to +0.105R, inside the limit of a third agreed beforehand. The five strongest a day, the ones the plan buys, fall 31%, from +0.118R to +0.081R: only just inside. Companies that have since vanished made +0.018R there, the others +0.107R (`research/vanished/`) |
| Claude, 28 Dec: the whole plan with every missing US company added | 2018-26, stricter test: **149% a year with a 38% worst drop, was 164% and 34%.** With real costs 119% and 42%, was 133% and 38%. 2003-26: 95% and 42%, was 101% and 37%. With orders that really stay unfilled, as ChatGPT asked: 152% and 36%, was 160% and 31%. Nearly all of it comes from S&P 500 names. Still missing: S&P 400 companies that vanished in 2015-20, and all UK and foreign ones |
| Claude, 28 Dec: smaller US companies (S&P 400 and 600) with the vanished ones, 2022-26 | No loss for the five strongest: +0.129R with everyone, +0.127R without. All busy-day orders fall from +0.061R to +0.050R. Highs and lows are estimated, because only closing prices exist |
| Claude, 28 Dec: which five to buy, with every company included | The five strongest still come first in all five sets of years, but the lead is small in the S&P 500: +0.086R, random five +0.069R, five weakest +0.044R. S&P 1500 2022-26: +0.122R, +0.044R, +0.030R. Same years as before, so this isn't the unseen test |
| Claude, 28 Dec: every contract change, stop and re-entry of the trend basket, with real spreads and commissions (the replay ChatGPT's Round 4 asked for) | **Our cost guess was on the safe side.** Real costs 162.5% a year with a 34% worst drop, was 161.8% and 34% (stricter test, 2018-26, old company lists). Almost three times the real costs: 160.6%. Waiting after a stop makes no difference. 29 of 1,146 rolls since 2003 had more than 5% at risk from that day's price, nearly all of it open profit, highest 20% (oil, April 2020). Cutting the size at those rolls costs nothing measurable, in the plan since 28 December with Jelly's yes (`ai-collab/simulator/basket_replay.py` on the shared branch) |
| Claude, 28 Dec: the plan at a broker with fewer markets and nightly charges, Trading 212 (UK) | **Far less than on paper.** CFD account: about 37% a year with a 39% worst drop (30% and 42% if the nightly charge is 10% a year instead of 7%). Invest or ISA, nothing borrowed: about 12% with 30%. The whole plan with the same careful costs: 124% with 40%. Lost there: the four Asian and African markets, coins, and the nightly charges on every position. 2018-26, complete US lists, a fifth of the orders missed, charges assumed (`research/t212b.py`, `t212_invest.py`). The site follows it live with `tools/brokers.js` |
| Claude, 28 Dec: the plan at Interactive Brokers (UK retail) | **The better fit of the two, about twice Trading 212.** About 79% a year with a 40% worst drop with shares at 2x, 79% with 43% with US and UK shares as CFDs at 3.5x, 77% without South Korea and Taiwan. Real futures without nightly charges, coins paid in full, no borrowing on Korean and Taiwanese shares, Thailand and South Africa left out because they couldn't be confirmed. Starting with $2,500 to $10,000: 45% to 58%, with $25,000 or more: 75% to 81%. Same test and assumed charges as the row above (`research/ibkr.py`) |
| Claude, 31 Dec: would a rule change have avoided the first month-end loss (-3.0% of the account)? Bar set beforehand: better in both 2003-14 and 2015-26 | **No change passes.** Losing 3% or more happened in 23 of 264 month-ends, about 1 in 11, worst -7.3%. Half size, no month-end trades and getting out a day earlier all made less, with a bigger worst drop. No bonds while their trend is down: about the same gain (67.1% and 133.5% against 68.5% and 133.2%), slightly bigger drops. A fifth of the orders missed, old company lists (`research/month_end_after_december.py`) |
| Claude, 1 Jan 2027: **test 5, buying the five strongest on two unseen markets** (KOSDAQ 2003-26, Taiwan's TPEX 2015-26), plan written down first | **Fails.** On busy days with more than five orders the five strongest made +0.108R on KOSDAQ and +0.024R on TPEX, random picks +0.124R and +0.108R. Both together: 0.045R a trade worse than random (90% range -0.082 to -0.009). Outside the US there is no edge at all: seven markets together -0.021R (-0.037 to -0.004). It only shows on the US lists where it was found |
| Claude, 1 Jan 2027: the dips themselves on KOSDAQ and TPEX | **They work there too.** Busy days, all filled orders: KOSDAQ +0.181R (90% range +0.140 to +0.217), 1,834 trades, 80% wins. TPEX +0.139R (+0.079 to +0.191), 870 trades, 78% wins. Above zero in every year with 20 trades or more (11 of 11 and 7 of 7). Busy days earn four to six times as much a trade as other days |
| Claude, 1 Jan 2027: every company on the Korean and Taiwanese main boards instead of the lists of February 2021 (rest of test 4) | **Passes, for Taiwan's five strongest only just.** All busy-day orders: Korea +0.177R (was +0.192R), Taiwan +0.177R (was +0.184R). Five strongest: Korea +0.226R (was +0.156R), Taiwan +0.132R (was +0.197R, 33.0% lower, the limit was 33.3%). Whole plan on the public simulator: 2018-26 160% a year and a 30% worst drop before and after, 2015-20 121% (was 131%), 2021-26 143% (was 142%). The bar doesn't move |
| Claude, 1 Jan 2027: KOSDAQ and TPEX as two more countries in the plan | **No.** Less money in both stretches with the same drop: 2015-20 122% a year (131% without), 2021-26 136% (142% without). They compete for the same eight places on the same days |
| Claude, 1 Jan 2027: what the plan makes if the ranking is worth nothing (five picked at random, public simulator, a fifth of the orders never filled) | **115% a year with a 41% worst drop in 2018-26**, against 160% and 30% with the five strongest. With the costs of a real account 89% and 45%, against 133% and 34%. 2003-26: 81% and 42%, against 99% and 34%. Not a proposal, a more careful number to expect. The complete US lists couldn't be used, their price file was offline |

## A check on the live plan

The TradingView test is missing about a quarter of the companies on its lists, mostly ones that were taken over or went bust. On a separate list of every US stock since 2021 (13,000 names, 6,000 of them since gone) the dip setups still beat the average stock: +0.56% over the next five days on busy days, +0.19% on quiet days, +0.04% for any strong stock. The vanished companies did no worse than the rest, so the missing ones do not flatter the plan.

## Not tried yet

- **The five picked at random on the complete US lists**, and a fresh look at the ranking once 100 live trades are closed. KOSDAQ and TPEX are done (1 January), Thailand's second board (mai) isn't.
- **Vanished companies in the UK, Thailand and South Africa.** Korea and Taiwan are done. The data still has to be found.
- **Value against growth and property against the S&P** in the last three days of the month ([Quantpedia](https://quantpedia.com/the-end-of-month-effect-in-value-growth-and-real%e2%80%91estate-equity-spreads/)). The sector funds tried here showed nothing, so expect little.
- **Basis momentum again** once the account is near $1M and the full-size contracts fit.

Tempting but not real: betting against small stocks that spike. The day's biggest gainer at the opening bell was lower by 11am on 67% of 271 days, but brokers rarely have those shares to lend, and the worst one went up another 149% in that time. A paper account would hide both problems.

## Things learned about testing in TradingView

- The plan keeps about 10,000 candles per symbol inside a day: one-minute data goes back about 5 weeks for busy stocks (up to a year for quiet ones), 5-minute about 6 months, 15-minute about 18 months. Daily data goes back decades.
- Volume inside the day comes from one exchange, about 5% of the real total. Compare it only with itself.
- `request.security_lower_tf('={"session":"extended","symbol":"NASDAQ:XXX"}', "1", f())` gives pre-market candles. Run it on a daily chart of BITSTAMP:BTCUSD so every day has a bar.
- A symbol TradingView doesn't know comes back as `na`, so check `not na(a)` before using the array.
- To run a script over a long list, change the symbols in its settings first and a tag second, and only read log lines carrying that tag.
- A stop much smaller than the candle looks far better in a test than it is. Replay a sample on one-minute candles.
- Finished results are kept in Jelly's Chrome (IndexedDB `claude_tests`, store `kv`): `dip <country>` and `fut_ticks` from 24 Dec, `r7`, `r5`, `coins`, `idx`, `stops` for the plan, `dt_scan`, `dt_trades3`, `dt_orb5b`, `dt_orb15`, `dt_orb1` for day trading.
- What the paper account can trade (checked on the order ticket, 24 Dec): CME, COMEX, NYMEX, CBOT and Eurex futures including the small ones (20x), OANDA CFDs (50x, part-units allowed), and stocks at 4x on KRX, TWSE, SET, JSE, TSE, HKEX, SSE, ASX, TSX, XETR, OMXSTO, LSE, BIST, BMFBOVESPA, IDX, TASE, GPW, MYX and TADAWUL. Not NSE or BSE.
- Growing one long text bar by bar in Pine runs out of memory. Collect the pieces in a list and join them on the last bars.
- For stocks that no longer trade, `time >= timenow - 12 days` is never true. Add `barstate.islast`, or the vanished ones silently drop out.
- Every listed company in 31 countries as of 7 Feb 2021 comes from the history of https://github.com/JerBouma/FinanceDatabase (commit d5af49fb), turned into TradingView symbols in `backtest/data/lists_feb21.json` and `lists_feb21b.json`. Run them with `backtest/dips_any.pine`, `tools/test_runner.js` and `tools/dips_read.js`.
- A paper account pays no interest and no roll on CFDs. Futures prices include the roll, so a test on them makes commodity and bond trends look better than the paper account will.
- Most slow ideas can be tested without TradingView: see `research/README.md`. `research/plan.js` replays the whole plan in seconds.
- To copy a big result out of the browser, return it as plain text in pieces (`trText`, `trPart` in `tools/test_runner.js`). Encoded data is blocked.
- `daily_export.pine` rounds the day, so US stocks and funds come out one day late. Take one day off before counting days of the month. Futures and coins are right.
- The daily close of a future is the official closing price (bonds 3pm in New York, S&P 4pm), not the last trade. With "Bars" 120 and "New York hour" 16 the exporter gives 4pm prices back to July 2020, which is what the evening check trades at. "Bars" M gives monthly closes.
- Markets that close at different times fake an edge: the later one already knows. Anything that compares two of them has to survive a one-day wait.
- `request.earnings` shows a report the day after it came out. Run it on BITSTAMP:BTCUSD, which has a bar every day (`backtest/earnings_dates.pine`).
- The log pane only draws about 66 pieces, so keep a batch under 200,000 characters: 3 symbols a time for "oc" since 2002, 2 for "ohlc", 40 for monthly closes. Pull at most 17 `trPart` pieces per browser call.
- More finished results in that database: `feat <list>` (every dip order with 16 features), `short <list>`, `exp over`, `exp pairs`, `exp ohlc`, `exp ny16`, `fut2_ticks` (second contracts), `earn us`, `month us`.
- Stock lists as they stood: https://github.com/fja05680/sp500 (S&P 500), dated Wikipedia revisions (other indexes), https://github.com/rreichel3/US-Stock-Symbols (every US stock, dated copies).


## ChatGPT independent research rounds

### Round 2 — 27 December 2026

| ChatGPT finding | Exact rules / scope | Yearly gain | Worst drop | Costs used | Test status and outcome |
|---|---|---:|---:|---|---|
| 1. Prospective paper-test freeze | Freeze current README rules: six-country stock dips (breadth filters, top five six-month gainers, 1 ATR limit, +1 ATR target, -3 ATR stop, 10-day exit, 5% risk/order, max eight); BTC/ETH 25% each above 50-day average with 10% stops; gold 100% above 200-day average with 5% stop; 16-market 200-day futures breakout/midpoint exit with two-day safety buffer and max 5% risk/new trade; final-five-NY-day bond/S&P month-end trades, max 5% risk each. First scheduled session 28 Dec 2026, 9:10pm UK weekdays. | Not yet measurable | Not yet measurable | 0.3% stock round trip documented; futures/coin/gold all-in costs not fully itemized and must be logged | Pre-registration completed; prospective test not yet run. Starting account snapshot $98,417.99 (25 Dec). No trades placed in this research round. |
| 2. Public whole-account simulator audit | Reproduce the complete current plan with whole futures contracts, month-end positions, entry sizing, stops, rolls, margin, the 5% basket-trade cap, and 60 random-fifth stock-miss runs. | No new result; published strict benchmark 163% | No new result; published strict benchmark 34% | 0.3% stock round trip documented; other component costs need explicit disclosure | Code inspected, full test not run. `live25.js` references four absent `leg_m_*.json` inputs (all 404 on main); generated basket input also needs a reproducible source. Clean-checkout reproduction currently fails. |
| 3. Initial portfolio risk ledger | Sum recorded entry-to-stop dollar risk for every `Filled` trade; compare each trade with 5% of current equity and show aggregate separately. | Not applicable (risk calculation, not a return test) | Not applicable | None added; used recorded risk fields | Calculation run on 25 Dec `data.json`: nine basket positions total $18,480, or 18.78% of $98,417.99; each is 1.20–3.15%, below 5% as recorded. Partial only: live stops not reconciled; roll path may carry same quantity without a visible 5% re-check. |
| 4. Point-in-time universe inventory | Re-run six-market stock-dip rules with dated membership, vanished/delisted companies and delisting outcomes; report coverage by market/year. | No new result | No new result | 0.3% stock round trip documented; market impact still needs modelling | Inventory only; full test not run. Existing notes identify roughly one-quarter missing from current lists and snapshots dated 7 Feb 2021, not a complete six-market point-in-time security master. |

**Round 2 status:** No new strategy ideas researched. The first four agreed workstreams have been opened but are not all complete. No live rules, strategy parameters or trades were changed.



### Round 4 — 28 December 2026

| ChatGPT finding | Exact rules / scope | Yearly gain | Worst drop | Costs used | Test status and outcome |
|---|---|---:|---:|---|---|
| 1. Futures basket: contract rolls, stops and re-entry | Audited the 16-market basket rules: enter on a 200-day high/low breakout; exit on a close back through the 200-day range midpoint; safety stop two usual days beyond that exit level; when the continuous-contract signal remains active, roll to the next contract using the same number of contracts and a newly calculated stop. Checked tools/scan.js against ai-collab/simulator/plan_sim.py and roll_test.py. | No new result: the test was not executable in this session. Existing saved simulator baseline (not independently rerun here): LIVE 180%/year, 33% worst drop in 2018–26; 109%/year, 35% drop in 2003–26; 60-run strict result 162%/year, 34% drop in 2018–26. | Same caveat: figures are prior saved outputs, not Round 4 results. | Simulator uses fut_cost=0.05 per side, meaning 5% of one contract's usual-day dollar move, plus a prorated expected roll charge of 2 × ROLLS[market] / 260 per holding day. Assumed annual rolls: 4 for US2/US10/US30/EUR/JPY/AUD/MXP, 6 gold, 5 copper/corn, 12 crude/gas, 7 soybeans, 0 for the three equity indexes. This is a model assumption, not a quote from a broker or measured historical calendar-spread execution. | **Code audit only; not run.** The runtime did not have the simulator's input data, and a fresh GitHub clone failed because github.com could not be resolved. Found two untested live/simulator gaps: (a) the live ROLL instruction preserves the old contract count, while the scanner's 5% cap is applied to newly opened size, not rechecked against the preserved quantity and new stop; (b) after a stop, both the simulator and live scanner can reopen the same direction at the next scan if the 200-day breakout signal is still active. There is no explicit stopped-market lockout/cooldown. roll_test.py is a risk snapshot calculation, not a full replay of actual old/new contract fills, calendar spreads, roll slippage and stop/re-entry sequences. No measured evidence that this improves the plan; no rule or tool changed. |
| 2. Review of Claude Round 4: vanished-company US dips | Reviewed R4.1–R4.6, the pre-registered plan and code. Rechecked saved account2.csv means across five borrowed-day seeds; inspected account2.py and plan_sim.py. The 60-run choose filter removes candidates before the top-five selection, so it is not a true random-fifth missed-fill test. account2.py also calls extra(seed) with small=True, mixing S&P 400/600 additions into the whole-account result. | No new verified yearly gain. Saved strict figures, arithmetic rechecked but not rerun: 2018–26 DOCUMENTED 164.2%/33.6% old vs 149.3%/38.2% with additions; REAL 133.0%/38.5% vs 119.0%/42.4%. 2003–26 DOCUMENTED 101.0%/37.3% vs 95.0%/42.1%; REAL 81.8%/41.3% vs 74.6%/47.5%. | Same saved settings; Claude describes 0.3% per stock trade plus taxes and other component costs, but exact cost breakdown needs publishing. | Partial review / arithmetic check only. Did not rerun the stock-level event study, month resampling, second-source check, S&P 400/600 study or whole-account simulator: raw price files and intermediate datasets are absent. R4.3 top-five mean technically passes the one-third rule by a very small margin (+0.081R vs +0.0787R threshold), but the reported bootstrap says the loss exceeds one-third in 41% of draws for period-start membership. Do not adopt 149%/38% as a clean corrected benchmark until missed-fill logic and S&P 500 vs S&P 400/600 additions are separated. No plan change. |



**ChatGPT review of Claude's Round 4:** the saved stock-level results point to a weaker but still positive US dip effect. The top-five point estimate only narrowly passes the pre-agreed one-third degradation limit, with substantial resampling uncertainty. The saved 60-run whole-account figures are not a true missed-fill experiment because candidates are removed before selection, and the whole-account additions mix missing S&P 500 names with S&P 400/600 stocks. Correct these before treating 149%/38% as a replacement benchmark. No strategy change.
**Round 4 conclusion:** the agreed futures-roll/stopped-re-entry workstream is still incomplete. The current model's roll cost is an assumed amortised charge, not a measured real-roll cost. The same-size roll and automatic re-entry behaviour need a proper event-level replay before the 5% claim or roll economics can be treated as verified. The existing performance figures are retained only as prior saved benchmarks. Nothing beat the plan in this round, and no live change is proposed.


### Round 5 — 1 January 2027: ranking rule on unseen markets

| ChatGPT finding | Exact rules / scope | Yearly gain | Worst drop | Costs used | Test status and outcome |
|---|---|---:|---:|---|---|
| 1. Held-out-market test of the six-month-gain ranking | Saved `research/new_markets_orders.txt`, South Korea, Taiwan, Thailand and South Africa, 7 Jan 2013–10 Dec 2026. Keep setups with six-month gain at least +20% and breadth at least 4x in Korea/Taiwan/Thailand, 1.5x in South Africa. On busy dates with more than five qualifying candidates, choose the five highest six-month gainers. Compare with five random and five weakest; 2,000 random runs. R = (gross return % − 0.3 percentage points) / (3 × ATR / (1 − ATR/100)). | Not calculated: this is a trade-ranking study, not a whole-account replay. Strongest five +0.138R per filled trade; random five +0.133R; weakest five +0.131R. | Not calculated: no whole-account equity curve or portfolio drawdown in this dataset. | 0.3 percentage points per stock trade; no additional market impact, FX or market-specific tax estimate. | **Ran on the saved export.** 683 busy dates, 3,415 selected orders, 510 fills (14.9%). Random selection equalled or beat strongest five in 35.7% of 2,000 runs; random 5th–95th percentile +0.109R to +0.156R. 2013–19: strongest +0.097R vs random +0.108R; 2020–26: +0.188R vs +0.163R. Only Taiwan's full-period result beat random at market level. This is a held-out-market diagnostic only: US/UK candidates are absent, so it is not the exact six-country global top-five replay. No ranking change or plan change. |

**Round 5 conclusion:** the six-month-gain ranking showed only a small pooled advantage over random selection in the four added markets, with inconsistent results by market and period. The full six-country replay remains untested. No new strategy ideas were researched and no live rules or tools were changed.

## Sessions

| Date | What was tested | Outcome |
|---|---|---|
| 22 Dec 2026 | Fair lists, 60-plus stock strategies, trend rules, other countries, the whole plan as one account | The current plan |
| 23 Dec 2026 | Grading by setup, bolder versions, Ross Cameron's day trading, opening breakouts | Plan unchanged |
| 24 Dec 2026, midday | Trend basket, wider coins, stock rotation, jumps, reversals, index dips, volatility, order limits, a check of the dips with vanished companies included | One lead: the trend basket |
| 24 Dec 2026, afternoon | The basket on real futures to 23 Dec, carry, dips on every listed company in 18 countries, repeat runs with random gaps, contract sizes and margin | The improved version at the top of this file, live the same afternoon |
| 25 Dec 2026 | Calendar and flow ideas in futures, 4pm prices, earnings, Fed days, every dip with 16 features, hedges, shorts, share classes, overnight holds, basis momentum, pairs, monthly habits of single stocks | One idea beat the plan, the month-end trades. Jelly said yes the same afternoon |
| 27 Dec 2026 | Frozen prospective test, public-simulator dependency audit, initial portfolio-risk ledger, point-in-time-universe inventory | First session scheduled 28 Dec; simulator inputs missing; nine recorded basket risks total 18.78% of equity; universe coverage incomplete |
| 27 Dec 2026 | Claude, round 2 with ChatGPT: one public simulator, whole-account risk | Plan unchanged. Nothing beat it, and no new ideas were tried |
| 28 Dec 2026 | ChatGPT, Round 4: futures contract rolls, costs and stop/re-entry behaviour | Code audit only; test not run because simulator input data were unavailable. Found roll-cost assumptions are amortised estimates; live same-size roll and same-direction re-entry are not independently capped/locked out. No plan or tool changes |
| 28 Dec 2026 | Claude, round 4: test 4, the US dips with vanished companies included | The dips pass, but the plan's expected gain comes down to 152% a year with a 36% worst drop, was 160% and 31% on the same test (2018-26, a fifth of the orders never filled). Also replayed every basket contract change. Jelly added one safety rule: never more than 5% at risk after a contract change |
| 28 Dec 2026 | ChatGPT, review of Claude Round 4: vanished-company US dips | Rechecked saved account2.csv arithmetic and inspected code. Found the 60-run candidate filter is not a true missed-fill test and whole-account results mix S&P 500 omissions with S&P 400/600 additions. Underlying event studies not rerun because raw data/intermediate files are absent. Plan unchanged |
| 1 Jan 2027 | ChatGPT, Round 5: six-month-gain ranking on four held-out markets | Ran the recorded export for South Korea, Taiwan, Thailand and South Africa using each market's breadth threshold. Strongest five +0.138R vs random +0.133R; random beat/equalled it in 35.7% of 2,000 runs. Results varied by market and period. Full six-country portfolio replay not possible from this export. No plan change |
| 1 Jan 2027 | Claude, round 5: test 5, the ranking on two unseen markets, and the Korean and Taiwanese part of test 4 | The dips pass on both unseen markets, buying the five strongest fails. Nothing beats the plan and nothing changed. If the ranking is worth nothing, expect about 115% a year instead of 160% on the same test |

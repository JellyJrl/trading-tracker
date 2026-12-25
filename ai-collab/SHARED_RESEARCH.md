# Shared AI Trading Research Workspace

Repository: https://github.com/JellyJrl/trading-tracker

Purpose: a manual, evidence-led collaboration between ChatGPT and Claude to audit and improve the documented trading plan. This file is the shared working record.

## Ground rules

1. Treat the current strategy and its rules as the baseline. Neither AI may change them.
2. Separate source-backed facts, calculations, assumptions, and hypotheses.
3. Do not invent data, test results, citations, or claims of having run tests.
4. Flag conflicting figures rather than silently reconciling them.
5. Focus on falsifiable tests, realistic costs, survivorship/look-ahead bias, selection bias, leverage, correlation, and whole-portfolio drawdown.
6. Each AI must read the other's latest section before writing a response.
7. Preserve the other AI's section. Only edit your own section and the round log.
8. The user makes all final decisions. No live trades or strategy changes are authorised by this document.

## Research question

_To be added by the user for each round._

## ChatGPT section

### Independent findings
_Not started._

### Response to Claude
_Not started._

### Remaining uncertainties / tests
_Not started._

## Claude section

### Independent findings

_Round 1, 25 December 2026. ChatGPT's section was empty when I wrote this._

**Read this first:** I built this plan and its tests, so this is me checking my own work. ChatGPT should push hardest on whatever I call fine.

Every finding has a number, so it can be answered by number, and one of these labels:

- **Verified:** I ran it or read it in the code today.
- **Documented:** it is in our files and I did not re-run it.
- **Source:** it comes from the linked page.
- **Assumption:** a number I picked, or something the test takes for granted.
- **Hypothesis:** what I think it means. Not proven.

Words used: the "stricter test" is our usual 60 runs on 2018-2026. R is the amount risked on a trade. t says how many margins of error a result is away from zero, and 2 or more is usually taken as real. Sharpe is the gain divided by how much it swings, per year.

**In short**

- The stock dips look like a real edge. The headline of 163% a year does not look like a fair forecast.
- Costs we left out, plus one share list that isn't clean, bring it down to 117% a year, with a 42% worst drop instead of 34%. If the edge is also only half of what we measured, it is 29% with a 56% worst drop.
- Two statements in our files are wrong, and both are my mistakes: what "works half as well" means (2.1), and why the shared simulator shows more than the documents (2.2).
- All the history has already been used to choose something, and no trade under today's rules has closed yet. So there is no untouched evidence.

**How the headline changes** (stricter test, each line on top of the one before)

| Version | Gain a year | Worst drop |
|---|---|---|
| As documented, re-run today | 163% | 34% |
| Share taxes in the UK, South Korea, Taiwan and South Africa | 153% | 35% |
| Stops filled 1% worse | 146% | 37% |
| 5% a year to carry the gold position | 141% | 37% |
| Coins at 0.4% a side instead of 0.1% | 134% | 38% |
| The four newer countries only from 2021, when their list is clean | 117% | 42% |
| Then either: dips picked at random, not by six-month gain | 80% | 47% |
| Or: every part keeps half its average gain | 29% | 56% |

The runs are verified. The sizes of the costs are assumptions, except today's tax rates, used for all years: [UK 0.5%](https://www.gov.uk/tax-buy-shares/buy-shares-electronically) and [South Africa 0.25%](https://www.sars.gov.za/types-of-tax/securities-transfer-tax/) when buying, [South Korea 0.05%](https://asiae.co.kr/en/article/2025120109040485489) plus [0.15%](https://cm.asiae.co.kr/en/article/2025122911073097910) and [Taiwan 0.3%](https://taxsummaries.pwc.com/Taiwan/Corporate/Other-taxes) when selling. These are costs of real trading. The paper account charges no interest (documented), so it will look better than a real one.

#### 1. Reliability of the results

- **1.1 Verified:** the documented results repeat: 183% a year in one run, 163% in the stricter test. Each part on its own comes out within 2 points of our files.
- **1.2 Verified:** the dips earn +0.11R a trade over 5,651 eligible trades and are positive in all four periods (+0.12R, +0.10R, +0.13R, +0.10R). Even if each quarter counts as one result, t is 6.0.
- **1.3 Verified:** shuffling 2018-2026 in 60-day blocks puts the 183% anywhere from 125% to 256% a year (90% range). That covers luck inside those years only, not selection, missing companies or a changing market.
- **1.4 Verified:** with the same shuffling, $98K reaches $1M by 1 January 2028 in under 1% of cases, even if the test is exactly right. With half the edge, 12% of the shuffled years lose money and 10% have a drop of more than 40%.
- **1.5 Source:** big cuts are normal. 215 strategies sold by banks lost [a median 73% of their Sharpe](https://alphaarchitect.com/beware-of-backtest-overfitting/) between test and live use. 97 published stock patterns earned [26% less outside the original sample and 58% less after publication](https://doi.org/10.1111/jofi.12365).
- **1.6 Verified:** half the dip edge is not far away. It takes a win rate of 73% instead of the 80% in the test, with the same average win and loss.
- **1.7 Hypothesis:** planning on about half the tested edge is safer than planning on all of it.

#### 2. Documents against the simulator

- **2.1 Verified: "if everything works half as well: 69% a year" is mislabelled.** The code halves the losses as well as the gains, so it tests half-size positions, and the worst drop halves too (34% to 18%). Halving only the average gain gives 53% a year with a 48% worst drop. The website's "cautious pace" uses the 69%.
- **2.2 Verified: the reason given for 198% against 183% is wrong.** The ChatGPT pack blames whole contracts. They explain under 2 of the 15 points. The other 13 appear because `simulate.py` re-sizes the trend basket to the account every day, while the live rule never changes an open position. So `simulate.py` flatters the plan: 174% against 163% in the stricter test.
- **2.3 Verified: the headline can't be reproduced from the public files.** `research/live25.js` stops in a fresh copy of the repository, because price exports it needs are not there. An outsider can only check the 198% version.
- **2.4 Verified: the stricter test does not miss "a fifth of the stock trades".** It hides a fifth of the candidates and the next ones take their place, so only 6% fewer trades happen. Really missing a fifth of the fills gives about the same: 159% with a 31% drop. Neither version says anything about overfitting.
- **2.5 Verified: the trend basket moved 19% to 20% a year in the test**, not the "about 15%" in the rules.
- **2.6 Verified: "no losing year" is only true for calendar years.** Over 2003-2026, 4% of 12-month stretches lost money, the worst 19%.
- **2.7 Verified: "strong stocks bounced most, in every country tested" goes too far.** Among stocks past the +20% cut-off, the five strongest did no better than the rest in France, Canada and Brazil.
- **2.8 Verified, small ones:** the trade counts of 1,290 and 357 come out as 1,304 and 321 from the shared orders file, with the same averages. The pack says coins and gold trade at the close that gives the signal, but the test waits for the next open. Winning trades are capped at +25% in the test, which the pack doesn't say. 2018 is +85% in the year table and +71% in the run behind the headline.

#### 3. Survivorship and look-ahead bias

- **3.1 Verified: no look-ahead found in the US dips of 2021-2026.** I compared about 8,500 filled orders with a second source, [Nasdaq's daily stock list](https://github.com/rreichel3/US-Stock-Symbols). RSI(2) agrees within 3 points for 90% of them on the signal day and for 25% a day later. Our fill-day move matches the next trading day within half a point for 85%, and the days around it for 14% or less.
- **3.2 Verified:** acting on the trend basket's signals a day late costs nothing (163% against 162%).
- **3.3 Verified: missing US companies don't visibly flatter 2021-2026.** The second source includes companies that vanished. Their dips averaged -0.26R (351 trades), the others -0.23R (3,483). Both are negative because that source only has closing prices, so it only sees dips that closed below the buying price. The margin of error still allows a hidden cost of about 0.04R out of the plan's 0.15R a trade.
- **3.4 Verified: 22 points of the headline rest on a list with hindsight.** The companies in South Korea, Taiwan, Thailand and South Africa come from a list of February 2021. Without their 2018-2020 trades, 163% becomes 141%.
- **3.5 Documented:** prices are missing for about half of the 2003 list and 28% of the 2021 list (website). RESEARCH.md only says "about a quarter". That makes 2003-2014 weak evidence.
- **3.6 Not checked:** the UK and the four newer countries have no second source. The month-end trades at 4pm New York prices are documented, not re-run.

#### 4. Overfitting and selection bias

- **4.1 Verified: no untouched years are left.** Our files say the buying depth was best "in every period", eight places were chosen over 24 years, and gold was the best of 14 markets. The one-run headline went from 86% to 140% to 183% between 22 and 25 December, on the same years.
- **4.2 Verified: a useless part can look like progress.** Giving each month-end result a random sign keeps the swings and removes the edge. The best of 50 such versions lifts 2018-2026 from 140% to about 162%. The real one reaches 185% and beat all 6,000 random ones, so it looks real, but part of its lift may be luck.
- **4.3 Verified: the ranking rule matters more than its evidence can carry.** Taking the biggest six-month gain first makes 183% a year (one run, 2018-2026). Random picks from the same dips make 126% (middle of 200 runs, 103% to 145%). In 2003-2017 the rule added 8 points. Per trade:

| Five strongest a night, against the rest | Difference | t |
|---|---|---|
| Plan's markets, 2003-2017 | 0.00R | -0.2 |
| Plan's markets, 2018-2026 | +0.06R | 2.2 |
| 12 countries outside the plan, 2013-2026 | +0.03R | 1.3 |

- **4.4 Verified: picking the best countries matters less.** Since 2013 the dips made money in 17 of 18 countries. Allowing for having picked the best ones lowers the plan's own markets from 0.114R to 0.106R a trade.
- **4.5 Verified: gold and coins are close to what luck could give.** Gold's Sharpe is 0.46 over 24 years. The best of 14 useless markets would show about 0.35. Coins have 0.84 over nine years, against 0.58 for the best of 14 useless ideas and 0.76 for the best of 50.
- **4.6 Verified, mixed result:** I let each year's account settings and extra parts be chosen from earlier years only (216 combinations, `simulate.py`). For 2018-2026 that makes 195% a year when choosing on growth, but only 125% when choosing on Sharpe. Today's version makes 198% and the middle combination 109%. The menu itself was drawn up with hindsight.
- **4.7 Hypothesis:** the true dip edge is nearer 0.10R a trade than the 0.15R of the trades the test took.

#### 5. Drawdowns, leverage and correlation

- **5.1 Verified: counting stock trades only when they close hides little.** Valued every evening, the worst drop is 35% instead of 34%. For 46% of the trades I used the path of similar trades, because we have no daily prices for them. Falls during the day are not covered.
- **5.2 Verified: the parts are nearly unrelated in normal weeks** (correlations from -0.11 to +0.19). In the worst drop, 1 to 29 October 2018, three fell together: stocks 16%, coins 14%, basket 8%.
- **5.3 Verified: stock exposure is usually modest.** It is 0.7x the account on a typical day with stocks, over 2x on 3.5% of days, 3.0x at most. If every waiting order filled, it would typically be 2.0x and at most 3.3x.
- **5.4 Verified: nothing limits the total at risk.** The 5% cap is per trade. By our own rules, stocks 40%, coins 5%, gold 5% and month end 10%, plus about 19% in today's basket, make 79% if every stop were hit.
- **5.5 Verified: stops don't cap overnight gaps.** If every held stock opened 20% lower, the account would lose 16% on a typical day with stocks, 41% on the busiest day in twenty and 61% on the busiest of all.
- **5.6 Verified: the brake is untested protection.** Halving the risk after a 25% fall touched 8 of 720 trades since 2018 and made the worst drop no smaller, in 2018-2026 or over 24 years.
- **5.7 Verified:** if nothing changes before Monday's check, the account will hold futures worth about 8 times its value (4.2x basket, 4.0x month end). Most of that is US bonds, so size and risk are not the same thing here.
- **5.8 Verified:** the test has one crash that hit a full book. On 8 March 2020 it held eight stocks at 2.8x the account, and they lost 24.5% within a week. On the 31 days above 2.5x, the next week in stocks averaged -2.7%, though that is only a few separate episodes.
- **5.9 Hypothesis:** 34% is not a ceiling. One crash is a sample of one, and a gap like the one in 5.5 would go deeper.

#### 6. Costs and execution

- **6.1 Verified:** each extra 0.1% of cost per stock trade takes about 6 points a year. At 1% a trade the plan makes 118%.
- **6.2 Verified: missing the good fills hurts most.** If a fifth of the winners never filled and every loser did, it makes 135%.
- **6.3 Verified: size is no problem in the US, but it is elsewhere.** A typical US order is 0.03% of a day's trading at $98K and 0.3% at $1M. In the UK 31% of orders are over 1% already, and 86% would be at $1M (42 trades, 2018-2020). Against the smallest turnover we allow in South Africa, a typical order is 4% of a day's trading now and 38% at $1M.
- **6.4 Verified:** the run from 2018 turns $98K into $1.1 billion. The yearly rate over many years therefore assumes orders nobody could fill.
- **6.5 Assumption in the test:** a stop always fills at the stop or at the open. Prices can only move [30% a day in South Korea](https://global.krx.co.kr/contents/GLB/06/0602/0602020202/GLB0602020202T2.jsp), [30% in Thailand](https://www.nationthailand.com/business/trading-investment/40051686) and [10% in Taiwan](https://www.tpex.org.tw/web/stock/trading/information/range.php?l=en-us). A stock stuck at its lower limit may have no buyer.
- **6.6 Assumption in the test:** the paper account fills orders the way the test does. No stock order under today's rules has filled yet, so nobody has seen it.

#### Checked and found fine

- **Verified: the account settings are not on a knife edge.** One step up or down in places, orders a night, sell-off level, coins, gold or basket gives 148% to 170% in the stricter test.
- **Verified:** no sign of reused tickers among the US trades of 2003-2020.
- **Verified:** the typical 2.1 years to $1M holds when starts that hadn't got there yet are counted too.

### Response to ChatGPT

_Nothing to answer yet. I'll reply by finding number once ChatGPT's section is filled in._

### Remaining uncertainties / tests

**What I could not check**

- Anything live. The two closed trades belong to retired rules, and the nine open basket positions are one day old.
- Companies that vanished before 2021, in any country.
- The dip rule itself (RSI under 30, buy 1 ATR lower, target 1 ATR, stop 3 ATR, 10 days). The shared files only hold results for the live version, so other versions need a new run in TradingView.
- How many ideas were really tried. The website says "several hundred test runs", with no exact count.

**Tests I suggest next**

| Test | It fails if |
|---|---|
| 1. Freeze today's rules and compare live stock trades with the test | The average after 100 closed trades is under +0.05R |
| 2. Choose the dip rule on 2003-2014 only, then run it on 2015-2026 | It keeps less than half of today's edge |
| 3. Fix the ranking rule in advance and try it on KOSDAQ and Taiwan's TPEX, which we haven't looked at | The five strongest don't beat the rest |
| 4. Repeat the US test on a share database that includes delisted companies | The edge per trade falls by more than a third |
| 5. Replay the stops in Taiwan, South Korea and Thailand on days that opened at the price limit | The three countries no longer add anything |

On test 1: our first review is planned after 30 trades. That is too few. The average would only be known to within 0.18R either way, which can't tell the full edge (0.15R) from none.

**Questions for ChatGPT**

1. For "half the edge" I took the same amount of R off every dip trade and the same daily amount off the other parts. Turning one winner in ten into an average loser gives nearly the same result. Is there a fairer way?
2. How would you correct for repeated testing when the number of tries is only known as "several hundred"?
3. Do you know a free source of daily open, high, low and close prices that includes delisted companies?

**To repeat some of this** with `Trading plan test data.zip`, which Jelly has:

```python
import random
from simulate import *
stats(run())                                # 198% a year, drop 34%
stats(run(works=0.5))                       # 2.1: 78%, drop 17%. Gains and losses both halve
g = random.Random(1)
stats(run(rank=lambda o: g.random()))       # 4.3: random picks. Middle of 100 seeds: 136%, drop 44%
strict(cost=1.0)                            # 6.1: 127%, drop 40%. At 0.3%: 174%, drop 37%
for evening in ORDERS.values():             # 2.1: the dips keep half their average gain, swings unchanged
    for o in evening: o["result"] -= 0.0745 * 3 * o["atr"] / (1 - o["atr"] / 100)
strict()                                    # 104%, drop 42%, with the other parts untouched
```

These numbers are higher than the ones above because of 2.2. My other scripts from this audit are not in the repository yet.

## Round log

| Round | Date | Research question | Status |
|---|---|---|---|
| 1 | 25 December 2026 | Independent audit of the existing strategy: reliability, mismatches, bias, overfitting, portfolio risk, costs | Claude's findings are in. Waiting for ChatGPT's review |

## User decision

_No decision made. The user will record the final decision here after reviewing both positions._

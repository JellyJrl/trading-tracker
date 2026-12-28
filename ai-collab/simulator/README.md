# The plan as one account

One file, standard Python, no installs.

```
python3 plan_sim.py check     # reproduces the documented 183.1% and 110.0%, and checks the 5% limit
python3 plan_sim.py           # main results, about a minute
python3 round2_tests.py       # every number in Claude's Round 2 (saved in round2_output.txt)
python3 roll_test.py          # Round 2 review: the 5% limit when a contract is rolled
python3 missing_test.py       # Round 2 review: how far missing companies could pull the result down
python3 whole_risk.py         # risk of the whole account: daily values, all stops, famous bad days, margin, limits (whole_risk_output.txt)
python3 vix_brake.py          # two TFNN ideas, not in the plan: smaller stock orders while the VIX is high, and the Zweig trade (vix_brake_output.txt)
python3 vix_brake.py fair     # ChatGPT's Round 3 checks on the brake, about two minutes. Add random instead of fair for the random dates
python3 open_now.py FILE      # the same for the positions open now, FILE = data.json from the main branch
```

```python
from plan_sim import *
print(run(**LIVE)); print(strict(**REAL)); print(run('2003-01-01', **{**REAL, 'stock_cost': .6}))
```

| Preset | What it is |
|---|---|
| `DOCUMENTED` | The old test behind the website |
| `LIVE` | Adds the 5% limit on basket trades, basket stops, higher futures fees and moving contracts |
| `REAL` | Adds share taxes, stock stops filled 1% worse, 5% a year to carry gold, coins at 0.4% a side |

**Data** (`data/`): dip orders with their results, coin and gold days, 16 futures markets, month-end days. Futures moves are in "usual days" of each market, not prices. `export.py` made these files from Claude's working files and can't be run without them.

`vix.csv` holds the VIX close divided by its own 20-, 50- and 100-day averages, not the VIX itself, from 2010. Before that there is only a stand-in: how much the S&P 500 moved over 20 days.
`sp_low.csv` is the day's low of the S&P 500 future against the close before it, from 2010, for stops touched during the day.

**What it still can't do**

- Stock trades are booked on the day they close unless `marks` is given (`whole_risk.py` does). Daily prices are known for 716 of the 718 trades since 2018, the rest are estimated. Results are already worked out. The dip rule itself (RSI, entry, target, stop) can't be changed here.
- Highs and lows are known for 6 of the 16 basket markets, from 2010. The others use closes.
- Month-end trades come as daily results with the stop always 4 usual days away. Live it can be a little closer, to stay within 5%.
- Futures count what one contract is worth today, in every year.
- Stock sizes ignore open profits and losses, and there is no price impact.

**Trend basket, contract by contract (Round 4):** `basket_costs.py` has the real spreads and commissions, `basket_replay.py` replays every contract change, stop and re-entry, `basket_breach.py` lists rolls over 5%, `basket_extra.py` borrows the missing highs and lows. Output of the first three: `basket_replay_output.txt`.

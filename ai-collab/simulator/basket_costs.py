"""Real trading costs of each basket contract, against the guess of 5% of a usual day per side in plan_sim.py. Standard Python only.

market = (half the bid-ask spread in price points, dollars per point of the contract the plan trades, smallest price step, commission in dollars a side)
Spreads and commissions: https://github.com/robcarver17/pysystemtrade (data/futures/csvconfig, version of 2 November 2026). 0.77 is its usual micro commission, used where it has no figure for our size.
real = the bigger of that half spread and half a price step, plus commission. harsh = that half spread plus one and a half price steps, plus twice the commission.
The three indexes are traded as index CFDs: no contract changes and no commission, but a broker charges for every night (see basket_extra.py).
"""
import plan_sim as ps
C = dict(US2=(0.002, 2000, 0.00390625, 1.51),
   US10=(0.008, 100, 0.015625, 0.77),
   US30=(0.016, 100, 0.03125, 0.77),
   EUR=(5.9e-05, 12500, 0.0001, 0.41),
   JPY=(2.7e-07, 1250000, 1e-06, 0.77),
   AUD=(3.3e-05, 10000, 0.0001, 0.77),
   MXP=(5.5e-06, 500000, 1e-05, 2.47),
   GOLD=(0.08800000000000001, 1, 0.25, 0.77),
   COPPER=(0.00047, 2500, 0.0005, 1.47),
   CRUDE_W=(0.017, 100, 0.01, 0.77),
   GAS_US=(0.0028000000000000004, 1000, 0.001, 0.77),
   CORN=(0.16, 5, 0.5, 0.77),
   SOYBEAN=(0.17, 5, 0.5, 0.77),
   SP500=(0.13, 5, 0.1, 0),
   NASDAQ=(0.24, 2, 0.1, 0),
   NIKKEI=(3.4, 0.5, 1, 0))
COST = {m: (max(h, t / 2) * usd + c) / ps.MARKETS[m]['usd_per_usual_day'] for m, (h, usd, t, c) in C.items()}
HARSH = {m: ((h + 1.5 * t) * usd + 2 * c) / ps.MARKETS[m]['usd_per_usual_day'] for m, (h, usd, t, c) in C.items()}
if __name__ == '__main__':
    print('share of a usual day, per side: real, harsh, guess')
    for m in C: print(f'{m:9s} {100 * COST[m]:5.1f}% {100 * HARSH[m]:5.1f}%   5.0%')
    print(f'average   {100 * sum(COST.values()) / 16:5.1f}% {100 * sum(HARSH.values()) / 16:5.1f}%   5.0%')

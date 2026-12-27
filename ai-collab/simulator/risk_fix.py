"""Corrects R2.6: coins and gold measured from today's value to a stop fixed at the entry price, and month end only for trades that look open. Stocks stay at their original risk, because there are no daily prices for them."""
from plan_sim import *
R = run(**LIVE); q = lambda a, z: sorted(a)[int(z * (len(a) - 1))]; pos = {}; pe = 1.0; new = []; old = []
for z in R.log:
    d, E = z[0], z[1]; y = dt.date.fromordinal(d).year; legs = {'btc': (.25, .1), 'xrp' if y < 2020 else 'eth': (.25, .1), 'gold': (1.0, .05)}; pos = {k: v for k, v in pos.items() if k in legs}
    for k, (w, s) in legs.items():
        h = HOLD.get((d, k))
        if not h: continue
        v0, v = pos.get(k) or (w * pe, w * pe); v *= 1 + h[0]
        if h[1] in 'he': pos[k] = (v0, v)
        else: pos.pop(k, None)
    cg = sum(max(0, v - v0 * (1 - legs[k][1])) for k, (v0, v) in pos.items()) / E
    w, x1, x2, x3, _ = MONTH.get(d, (False, 0, 0, 0, 0)); me = .05 * bool(w and (x2 or x3)) + .05 * bool(w and x1)
    old.append(sum(z[2:7])); new.append((z[2] + cg + z[5] + me, cg, z[5], me)); pe = E
for n, a in (('as posted', old), ('corrected', [x[0] for x in new]), ('  coins and gold', [x[1] for x in new]), ('  basket', [x[2] for x in new])): print(f'{n:18s} typical {q(a, .5):.2f} busiest 5% {q(a, .95):.2f} highest {max(a):.2f} over 40% on {sum(x > .4 for x in a) / len(a):.0%}')

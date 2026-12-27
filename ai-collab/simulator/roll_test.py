"""Does the 5% limit survive a move to the next contract? The live tool keeps the same number of contracts and prints a fresh stop, two usual days past today's exit level."""
from plan_sim import *
import plan_sim as P
for start in ('2003-01-01', '2018-01-01'):
    R = run(start, **LIVE); eq = {z[0]: z[1] for z in R.log}; end = {}
    for on, off, m, how, risk in R.basket: end.setdefault(m, []).append((on, off))
    nx = [0]; tot = bad = worse = 0; rolls = []; n5 = 0
    for m in NAMES:
        S = {d: z for d in BASKET for z in BASKET[d] if z[0] == m}; one = MARKETS[m]['usd_per_usual_day'] * MARKETS[m]['step']
        for on, off in end.get(m, []):
            z = S[on]; side = z[1]; ud = z[2]; far = max(0, side * z[4]) / ud + 2; money = eq[on] * START if on in eq else None
            if money is None: continue
            lots = min(.15 / 16 / z[6], 60) * z[5] * money / one; lots = min(int(lots + .5), int(.05 * money / (far * one) + 1e-9)); runup = 0.0; step = 260 / ROLLS[m] if ROLLS[m] else 0; k = 0; c = 0
            for d in sorted(x for x in S if on < x < off):
                y = S[d]; runup += side * y[3]; k += 1; f2 = max(0, side * y[4]) / y[2] + 2; now = f2 * y[2] / ud * one * lots / (eq[d] * START); from_entry = (f2 * y[2] - runup) / ud * one * lots / (eq[on] * START); tot += 1; bad += now > .05
                if step and int(k / step) > c: c += 1; rolls.append((now, from_entry, from_entry > far * one * lots / money + 1e-6, m, str(dt.date.fromordinal(d))))
    a = [r for r in rolls if r[0] > .05]; b = [r for r in rolls if r[1] > .05]
    print(start, '| rolls', len(rolls), '| over 5% from the roll price', len(a), 'highest', max(rolls)[0:1], max(rolls)[3:], '| over 5% counted from the first entry', len(b), '| new stop allows a bigger loss from entry than the first one did', sum(r[2] for r in rolls), '| evenings with a position over 5% from today\'s price', f'{bad / tot:.1%}')

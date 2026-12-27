"""Two ideas from TFNN on the plan, with the data in this folder. Neither is part of the plan.

  python3 vix_brake.py          the VIX brake and the Zweig trade, a few seconds
  python3 vix_brake.py random   the brake with its dates moved at random, about four minutes
  python3 vix_brake.py fair     ChatGPT's Round 3 checks: same average size, 60 runs that miss the same random fifth, signal one day late, dates

The brake: a new stock order gets a smaller size while the VIX closed above its average that day. Everything else is the plan (LIVE rules).
data/vix.csv: the close divided by its own 20-, 50- and 100-day average, known after that day's close. sp_swing is the 20-day size of S&P 500 moves, a stand-in before 2010.
"""
import bisect, csv, os, random, sys
import plan_sim, whole_risk
from plan_sim import day, num, rows
import datetime as dt
S = open(plan_sim.__file__).read(); K = 'f = risk / 2 if S < .75 * top else risk'; assert S.count(K) == 1
G = {'__name__': 'brake', '__file__': plan_sim.__file__, 'SCALE': lambda d: 1.0}; exec(S.replace(K, K + '; f *= SCALE(d)'), G); run = G['run']; marks = whole_risk.marker
V = {c: [] for c in ('vix_vs_20', 'vix_vs_50', 'vix_vs_100', 'sp_swing_vs_50', 'sp_swing_vs_100')}
for r in rows('vix.csv'):
    for c in V:
        if r[c]: V[c].append((day(r['date']), float(r[c])))
def brake(col='vix_vs_50', cut=.7, shift=0, late=0):
    D = [a for a, _ in V[col]]; H = [b > 1 for _, b in V[col]]; n = len(D)
    def f(d):
        i = bisect.bisect_right(D, d) - 1 - late
        return 1.0 if i < 0 else cut if H[(i + shift) % n] else 1.0
    return f
def go(f, start, end, valued=True):
    G['SCALE'] = f; r = run(start, end, **({'marks': marks()} if valued else {})); return 100 * r.gain, 100 * r.drop
A, B, C = ('2003-01-01', '2010-01-01'), ('2010-04-01', '2018-01-01'), ('2018-01-01', plan_sim.END); t = lambda x: f'{x[0]:4.0f}% / {x[1]:2.0f}%'
def table():
    print('Gain a year / worst drop, open trades valued daily'); print(f"{'':52s}{'2003-09':14s}{'2010-17':14s}2018-26")
    for n, f in [('as now', lambda d: 1.0)] + [(f'orders at {int(100 * c)}% while VIX is over its {k}-day average', brake(f'vix_vs_{k}', c)) for k in (20, 50, 100) for c in (.7, .5)] + [(f'every order at {int(100 * c)}%', lambda d, c=c: c) for c in (.9, .8, .7)]:
        print(f"{n:52s}{'no VIX data' if 'VIX' in n else t(go(f, *A)):14s}{t(go(f, *B)):14s}{t(go(f, *C))}")
    for k in (50, 100):
        f = brake(f'sp_swing_vs_{k}', .7); print(f"{f'the same at 70%, S&P swings over their {k}-day average':52s}  {t(go(f, *A)):14s}{t(go(f, *B)):14s}{t(go(f, *C))}")
def zweig():
    SIG = ['2004-05-25', '2009-03-23', '2011-10-14', '2013-10-18', '2015-10-08', '2019-01-07', '2023-03-31', '2023-11-03', '2025-04-24']
    J = [(day(r['date']), whole_risk.SPX({'spy_gap': num(r['spy_gap']), 'spy_day': num(r['spy_day'])})) for r in rows('joint_days.csv.gz')]; D = [a for a, _ in J]; add = {}
    for s in SIG:
        i = bisect.bisect_right(D, day(s)) - 1; p = 1.0
        for a, m in J[i + 1:i + 127]:
            add[a] = add.get(a, 0) + .5 * p * m; p *= 1 + m
            if p <= .9: break
    print('\nZweig trade added: half the account in the S&P 500 for 126 trading days after each signal, out at a close 10% below'); G['SCALE'] = lambda d: 1.0
    for s in ('2018-01-01', '2003-01-01'):
        r = run(s); e = top = 1.0; w = 0
        for i in range(1, len(r.eq)): e *= r.eq[i] / r.eq[i - 1] + add.get(r.start + i, 0); top = max(top, e); w = max(w, 1 - e / top)
        print(f'  from {s[:4]}: plan {t((100 * r.gain, 100 * r.drop))}, with it {100 * (e ** (365.25 / len(r.eq)) - 1):.0f}% / {100 * w:.0f}%')
def rand(n=1000):
    f = brake()
    for s in (B, C):
        a = go(f, *s, valued=False); L = []; g = random.Random(5)
        for _ in range(n): L.append(go(brake(shift=g.randrange(200, 4000)), *s, valued=False))
        L2 = sorted(x[1] for x in L); print(f'{s[0][:4]}-{s[1][:4]}: real dates {t(a)}, random dates typically {sorted(x[0] for x in L)[n // 2]:.0f}% / {L2[n // 2]:.0f}% | drop as small by luck {100 * sum(x[1] <= a[1] for x in L) / n:.0f}%, gain divided by drop as good {100 * sum(x[0] / x[1] >= a[0] / a[1] for x in L) / n:.0f}%')
def fair(n=60):
    q = lambda a, z: sorted(a)[min(len(a) - 1, int(z * len(a)))]; every = [z for d in sorted(plan_sim.DIPS) for z in G['DIPS'][d]]
    for s in (B, C):
        # average size of the orders the plan really places under the brake: that becomes the constant size
        f = brake(); r = [None]; G['SCALE'] = lambda d: 1.0; T = []; run(*s, trace=T); L = [f(x['d']) for x in T for _ in x['orders']]; same = sum(L) / len(L)
        V_ = [('as now', lambda d: 1.0), ('VIX brake 70%', f), ('VIX brake 70%, yesterday\'s close', brake(late=1)), (f'every order at {100 * same:.0f}% (same average size)', lambda d: same), ('VIX brake 50%', brake(cut=.5)), (f'every order at {100 * (1 - (1 - same) * 5 / 3):.0f}% (same as the 50% brake)', lambda d: 1 - (1 - same) * 5 / 3), ('every order at 80%', lambda d: .8)]
        O = {k: [] for k, _ in V_}
        for i in range(n):
            g = random.Random(1000 + i); gone = {id(z) for z in every if g.random() < .2}                      # the same missed orders for every version
            for k, h in V_: G['SCALE'] = h; x = run(*s, marks=marks(), choose=lambda c: [z for z in c if id(z) not in gone]); O[k].append((100 * x.gain, 100 * x.drop))
        print(f"\n{s[0][:4]}-{s[1][:4]}, {n} runs, each missing a random fifth of the orders, valued daily. VIX over its average on {100 * sum(v < 1 for v in L) / len(L):.0f}% of {len(L)} orders")
        for k, _ in V_:
            a, b = zip(*O[k]); print(f"  {k:48s} {sum(a) / n:4.0f}% a year ({q(a, .05):.0f} to {q(a, .95):.0f}), worst drop {sum(b) / n:3.0f}% ({q(b, .05):.0f} to {q(b, .95):.0f})")
        for a, b in ((1, 3), (2, 3), (4, 5)):
            x, y = O[V_[a][0]], O[V_[b][0]]; dg = [u[0] - v[0] for u, v in zip(x, y)]; dd = [u[1] - v[1] for u, v in zip(x, y)]
            print(f"  {V_[a][0]} against the same average size: gain {sum(dg) / n:+.1f} points, better in {sum(v > 0 for v in dg)} of {n}; drop {sum(dd) / n:+.1f} points, smaller in {sum(v < 0 for v in dd)} of {n}")
def dates():
    A = {d for d, _ in V['vix_vs_50']}; J = [r for r in rows('joint_days.csv.gz')]; S5 = {day(r['date']) for r in J if r['spy_day']}; lo, hi = min(A), max(A)
    wd = lambda d: dt.date.fromordinal(d).weekday(); mine = {d for d in S5 if lo <= d <= hi}
    print(f"\nDates: {len(A)} VIX days, {sum(wd(d) > 4 for d in A)} on a weekend. S&P 500 days without a VIX close: {len(mine - A)}. VIX days when New York was shut: {len({d for d in A if d <= max(S5)} - S5)}. Longest gap between VIX days: {max(b - a for a, b in zip(sorted(A), sorted(A)[1:]))} days")
    P = [d for d in plan_sim.DIPS if d >= lo]; print(f"Order evenings since then: {len(P)}, of which {len([d for d in P if d not in A])} have no VIX close that day (the last one is used)")
if __name__ == '__main__': rand() if 'random' in sys.argv else (fair(), dates()) if 'fair' in sys.argv else (table(), zweig())

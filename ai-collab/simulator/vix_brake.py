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
def swap(t, a, b): assert t.count(a) == 1, a; return t.replace(a, b)
S = swap(S, K, K + '; f *= SCALE(d)'); S = swap(S, '(miss_fill and miss_fill())', '(miss_fill and miss_fill(z))')
S = swap(S, '        E = max(1e-9, E + pnl)\n', '        pnl += EXTRA(d, A)\n        E = max(1e-9, E + pnl)\n'); S = swap(S, '- (.19 if w and month else 0))', '- (.19 if w and month else 0) - EXTRA_MARGIN(d))')
G = {'__name__': 'brake', '__file__': plan_sim.__file__, 'SCALE': lambda d: 1.0, 'EXTRA': lambda d, A: 0.0, 'EXTRA_MARGIN': lambda d: 0.0}; exec(S, G); run = G['run']; marks = whole_risk.marker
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
NYSE = ['2004-05-25', '2009-03-18', '2013-10-18', '2015-10-08', '2019-01-07', '2023-03-31', '2023-11-03', '2025-04-24']     # all NYSE issues, thetrading.tools
LISTS = {'NYSE list (8)': NYSE, 'with October 2011 (9)': sorted(NYSE + ['2011-10-14']), 'widest list (12)': sorted(NYSE + ['2011-10-14', '2020-10-07', '2022-10-25', '2024-08-19'])}   # the last three come from US stocks over $5, stage2stocks.com
SP = [(day(r['date']), num(r['spy_gap']) or 0, num(r['spy_day']) or 0) for r in rows('joint_days.csv.gz') if r['spy_day']]; LOW = {day(r['date']): float(r['low_vs_last_close']) for r in rows('sp_low.csv')}; SD = [a for a, _, _ in SP]
def path(sig, hold=126, stop=.10, touch=True, next_open=True):
    """{day: price change since the day before, as a share of the entry price}, result. Bought at the next session's open, stop touched during the day from 2010 (S&P future), at the close before that"""
    i = bisect.bisect_right(SD, day(sig)) - 1; out = {}; p = 1.0
    for k in range(i + 1, min(i + 1 + hold, len(SP))):
        d, gap, mv = SP[k]; first = k == i + 1; last = p; op = 1.0 if first and next_open else p * (1 + gap); c = op * (1 + mv); base = p if not (first and next_open) else 1 / (1 + gap); lo = base * (1 + LOW[d]) if touch and d in LOW else c
        if stop and min(lo, c) <= 1 - stop:
            x = min(op, 1 - stop) if touch and d in LOW else c; out[d] = x - (1.0 if first and next_open else last); return out, x - 1, True
        out[d] = c - (1.0 if first and next_open else last); p = c
    return out, p - 1, False
def zweig():
    print('\nZweig breadth thrust. Bought at the next open, half the account in the S&P 500 for 126 trading days, stop 10% below checked inside the day from 2010')
    n = 126; r_ = []
    for k in range(len(SP) - n - 1):
        if SD[k] >= day('2003-01-01'): r_.append(path_plain(k, n))
    print(f'  any day since 2003, held 126 days, no stop: {100 * sum(r_) / len(r_):+.1f}%')
    for nm, L in LISTS.items():
        a = [path(x, stop=0)[1] for x in L]; b = [path(x) for x in L]; print(f"  {nm:24s} no stop {100 * sum(a) / len(a):+.1f}%, up {sum(v > 0 for v in a)} of {len(a)} | with the stop {100 * sum(v[1] for v in b) / len(b):+.1f}%, stopped out: {[x for x, v in zip(L, b) if v[2]]}, of the account {50 * sum(v[1] for v in b) / len(b):+.1f}% a signal")
    print('  added to the whole plan, sized on the account that evening and left alone, 5% margin kept back')
    for s in ('2018-01-01', '2003-01-01'):
        G['SCALE'] = lambda d: 1.0; r = run(s, marks=marks()); o = [f'plan {t((100 * r.gain, 100 * r.drop))}']
        for nm, L in LISTS.items():
            P = [(path(x)[0], {}) for x in L if x >= s]
            def extra(d, A):
                g = 0
                for m, base in P:
                    if d in m: base.setdefault('A', A); g += .5 * base['A'] * m[d]
                return g
            G['EXTRA'] = extra; G['EXTRA_MARGIN'] = lambda d: .05 * sum(min(m) <= d <= max(m) for m, _ in P); r = run(s, marks=marks()); o.append(f'{nm} {t((100 * r.gain, 100 * r.drop))}')
        G['EXTRA'] = lambda d, A: 0.0; G['EXTRA_MARGIN'] = lambda d: 0.0; print(f'  from {s[:4]}: ' + ' | '.join(o))
def path_plain(k, n):
    e = 1.0
    for d, gap, mv in SP[k + 1:k + 1 + n]: e *= (1 + gap) * (1 + mv)
    return e - 1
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
        f = brake(late=1); G['SCALE'] = lambda d: 1.0; T = []; run(*s, trace=T); L = [f(x['d']) for x in T for _ in x['orders']]; same = sum(L) / len(L)
        V_ = [('as now', lambda d: 1.0), ('VIX brake 70%, the day before\'s close', f), (f'every order at {100 * same:.0f}% (same average size)', lambda d: same), ('VIX brake 70%, same day\'s close (not known at 9:10pm)', brake()), ('every order at 80%', lambda d: .8)]
        for how in ('order placed but never filled', 'stock not on the list, the next one moves up'):
            O = {k: [] for k, _ in V_}
            for i in range(n):
                g = random.Random(1000 + i); gone = {id(z) for z in every if g.random() < .2}                  # the same stocks go missing for every version
                kw = dict(miss_fill=lambda z: id(z) in gone) if how[0] == 'o' else dict(choose=lambda c: [z for z in c if id(z) not in gone])
                for k, h in V_: G['SCALE'] = h; x = run(*s, marks=marks(), **kw); O[k].append((100 * x.gain, 100 * x.drop))
            print(f"\n{s[0][:4]}-{int(s[1][:4]) - (s[1][5:7] == '01')}, {n} runs, a random fifth missing ({how}), valued daily")
            for k, _ in V_:
                a, b = zip(*O[k]); print(f"  {k:54s} {sum(a) / n:4.0f}% a year ({q(a, .05):.0f} to {q(a, .95):.0f}), worst drop {sum(b) / n:3.0f}% ({q(b, .05):.0f} to {q(b, .95):.0f})")
            x, y = O[V_[1][0]], O[V_[2][0]]; dg = [u[0] - v[0] for u, v in zip(x, y)]; dd = [u[1] - v[1] for u, v in zip(x, y)]
            print(f"  brake against the same average size: gain {sum(dg) / n:+.1f} points, better in {sum(v > 0 for v in dg)} of {n}; drop {sum(dd) / n:+.1f} points, smaller in {sum(v < 0 for v in dd)} of {n}")
def dates():
    A = {d for d, _ in V['vix_vs_50']}; J = [r for r in rows('joint_days.csv.gz')]; S5 = {day(r['date']) for r in J if r['spy_day']}; lo, hi = min(A), max(A)
    wd = lambda d: dt.date.fromordinal(d).weekday(); mine = {d for d in S5 if lo <= d <= hi}
    print(f"\nDates: {len(A)} VIX days, {sum(wd(d) > 4 for d in A)} on a weekend. S&P 500 days without a VIX close: {len(mine - A)}. VIX days when New York was shut: {len({d for d in A if d <= max(S5)} - S5)}. Longest gap between VIX days: {max(b - a for a, b in zip(sorted(A), sorted(A)[1:]))} days")
    P = [d for d in plan_sim.DIPS if d >= lo]; print(f"Order evenings since then: {len(P)}, of which {len([d for d in P if d not in A])} have no VIX close that day (the last one is used)")
if __name__ == '__main__': rand() if 'random' in sys.argv else (fair(), dates()) if 'fair' in sys.argv else (table(), zweig())

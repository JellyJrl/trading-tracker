"""The risk of the whole account at once: every open position valued every evening, then hit with real bad days from 2002-2026.

  python3 whole_risk.py      all results, about 3 minutes

Known: daily prices of US and early UK stock trades, coins, gold, the 16 basket markets, bonds and the S&P 500.
Estimated: daily prices of the other stock trades. Each borrows the path of a similar known trade, or a deliberately bad one ('worst').
"""
import bisect, random, statistics as st, sys
from plan_sim import *
import plan_sim as ps
Q = lambda a, z: sorted(a)[min(len(a) - 1, int(z * len(a)))]; pc = lambda x: f'{100 * x:.0f}%'
# ---- stock prices ----
KNOWN = defaultdict(dict)
for r in rows('stock_marks.csv.gz'): KNOWN[(day(r['date']), r['list'], r['symbol'])][int(r['days_after'])] = float(r['price_vs_entry_pct'])
def path(z, d, m):
    """price against the entry on every calendar day until it closes: known days as they were, straight lines in between"""
    end = max(1, z['days']); pts = sorted(m.items()); first = pts[0][0] if pts else 1; out = {}; far = 3 * z['atr'] / (1 - z['atr'] / 100); pts = pts + [(end, z['res'])]
    for i in range(end):
        if i < first: out[d + i] = 0.0; continue
        j = bisect.bisect_left([a for a, _ in pts], i); b = pts[j]
        if b[0] == i or j == 0: v = b[1]
        else: a = pts[j - 1]; v = a[1] + (b[1] - a[1]) * (i - a[0]) / (b[0] - a[0])
        out[d + i] = max(-far, v)
    return out
POOL = defaultdict(list)
for d, L in DIPS.items():
    for z in L:
        m = KNOWN.get((d, z['list'], z['sym']))
        if z['filled'] and m and z['days'] > 1: POOL[z['days']].append((z['res'] / z['atr'], {k: v / z['atr'] for k, v in m.items()}))
for v in POOL.values(): v.sort(key=lambda x: x[0])
def marker(how='similar', seed=1):
    rnd = random.Random(seed)
    def f(z, d):
        m = KNOWN.get((d, z['list'], z['sym']))
        if m: return path(z, d, m)
        far = 3 * z['atr'] / (1 - z['atr'] / 100)
        if how == 'worst': return {d + i: (-.6 * far if i else 0.0) for i in range(max(1, z['days']))}
        P = POOL.get(z['days']) or POOL[min(POOL, key=lambda k: abs(k - z['days']))]; i = bisect.bisect_left([a for a, _ in P], z['res'] / z['atr']); c = P[max(0, i - 8):i + 8]
        return path(z, d, {k: v * z['atr'] for k, v in rnd.choice(c)[1].items() if k < z['days']})
    return f
# ---- moves of everything else ----
JOINT = {}
for r in rows('joint_days.csv.gz'): JOINT[day(r['date'])] = {k: num(v) for k, v in r.items() if k != 'date'}
JD = sorted(JOINT)
def last(d): return JD[bisect.bisect_right(JD, d) - 1]
def beta():
    """how hard US dip stocks fell on days the S&P fell 2% or more, 2021-26, in the 10 days after an order. Stops ignored, one value per day"""
    v = [(float(r['average_move']), float(r['sp500_move']), int(r['stocks'])) for r in rows('dip_stocks_by_day.csv')]; v = [x for x in v if x[1] <= -.02 and x[2] >= 3]
    return sum(x[0] for x in v) / sum(x[1] for x in v), len(v), max(x[0] / x[1] for x in v)
SPX = lambda x: (1 + (x['spy_gap'] or 0)) * (1 + (x['spy_day'] or 0)) - 1
def month_side(d):
    """what the month-end trades hold after tonight's check: S&P side (0, 1, -1) and bonds"""
    i = bisect.bisect_right(JD, d); 
    if i >= len(JD): return 0, 0, 0
    n = JD[i]; w, x1, x2, x3, _ = MONTH.get(n, (False, 0, 0, 0, 0)); m = JOINT[n]['SP500'] or 0
    return ((1 if x1 * m > 0 else -1) if w and abs(x1) > .0051 and m else 0), int(w and x2 != 0), int(w and x3 != 0)
def hit(t, x, B, stops=True, tail=2.0):
    """loss of tonight's positions (t) if tomorrow is the day x. stops=True: every stop works, but a stock that opens below its stop is sold at that open. False: nothing gets out all day"""
    L = {'stocks': 0, 'waiting orders': 0, 'coins and gold': 0, 'basket': 0, 'month end': 0}; g, dd = B * (x['spy_gap'] or 0), B * SPX(x)
    for l, size, far, mark, placed in t['held']:
        if last(t['d']) <= placed: continue          # ordered tonight, not bought yet
        now = 1 + mark / 100; stop = 1 - far / 100; a = now * (1 + max(-1, dd)); 
        if stops and now * (1 + g) <= stop: a = now * (1 + g)
        elif stops and a <= stop: a = stop
        L['stocks'] += size * (a - now)
    for l, size, atr, far in t['orders']:
        # price 1 = the limit. It fills if the day opens or closes below it. If it opens under the stop too, it is bought and sold at the open
        o = (1 + g) / (1 - atr / 100); c = (1 + max(-1, dd)) / (1 - atr / 100); stop = 1 - far / 100
        if min(o, c) > 1: continue
        buy = min(1, o); end = buy if stops and buy <= stop else max(stop, c) if stops else c; L['waiting orders'] += size * (end - buy)
    spx = SPX(x)
    for k, (v, v0) in t['pos'].items():
        r = x['GOLD'] if k == 'gold' else x['btc'] if k == 'btc' else x['eth']
        if r is None: r = (x['btc'] if x['btc'] is not None else tail * spx) if k != 'gold' else 0
        L['coins and gold'] += v * (max(r, min(0, v0 * (.95 if k == 'gold' else .9) / v - 1)) if stops else r)
    u = JOINT[last(t['d'])]; money = t['A'] * START
    for m, p in t['fut'].items():
        one = MARKETS[m]['usd_per_usual_day'] * MARKETS[m]['step']; s = u['u_' + m]
        if not s or x[m] is None: continue
        z = p['side'] * x[m] / s; room = (p['far'] + p['side'] * p['run']) / p['ud']
        L['basket'] += p['lots'] * one * (max(z, -max(0, room)) if stops else z) / money
    if t['q']:
        for n, side, k, name in zip(t['q'], month_side(t['d']), ('SP500', 'US10', 'US30'), ('mes', 'zn', 'zb')):
            if side and x[k] is not None and u['u_' + k]: z = side * x[k] / u['u_' + k]; L['month end'] += n * SWING[name] * (max(z, -4) if stops else z) / money
    return L
def margin(t, live=False):
    """margin used as a share of the account: stocks at today's value / 4, coins / 10, gold / 50, futures as measured"""
    s = sum(size * (1 + mark / 100) for l, size, far, mark, pl in t['held']) / 4; c = sum(v / (50 if k == 'gold' else 10) for k, (v, v0) in t['pos'].items())
    return s + c + (MARGIN[t['d']] if t['fut'] else 0) + (.19 if any(month_side(t['d'])) else 0)
def traced(how='similar', seed=1, start='2018-01-01', **kw):
    T = []; R = run(start, **{**LIVE, **kw}, marks=marker(how, seed), trace=T); return R, [t for t in T if t['d'] in JOINT]

if __name__ == '__main__':
    b1, nd, nt = beta(); B = max(1.2, b1); print(f'US dip stocks fell {b1:.2f} times as much as the S&P 500 on {nd} days when it lost 2% or more, 2021-26 (worst day {nt:.1f} times). With the open trades of 2003-26 it was 1.18. Used below: {B:.1f}')
    base = run(**LIVE); known = sum((a, l, s) in KNOWN for a, _, l, s, _, _ in base.trades); print(f'Stock trades since 2018 with real daily prices: {known} of {len(base.trades)}')
    print('\n1. The account valued every day, open stock trades included (LIVE, 2018-26)'); print('   booked on the closing day (old way):', base)
    for h in ('similar', 'worst'):
        k = [traced(h, s)[0] for s in range(1, 6 if h == 'similar' else 2)]; print(f'   valued daily, unknown prices {h:8s}:', f'{pc(st.mean(r.gain for r in k))} a year, worst drop {pc(min(r.drop for r in k))} to {pc(max(r.drop for r in k))}')
    R, T = traced(); r = run('2003-01-01', **LIVE, marks=marker()); print('   valued daily, 2003-26:', r, '(old way:', str(run('2003-01-01', **LIVE)) + ')')
    print('\n2. Lost if every stop is hit from tonight\'s price')
    def parts(t):
        A = t['A']; s = sum(size * max(0, far + mark) / 100 for l, size, far, mark, pl in t['held']); c = sum(max(0, v - v0 * (.95 if k == 'gold' else .9)) for k, (v, v0) in t['pos'].items()); now = A * START
        b = sum(max(0, p['side'] * p['run'] + p['far']) / p['ud'] * p['lots'] * MARKETS[m]['usd_per_usual_day'] * MARKETS[m]['step'] for m, p in t['fut'].items()) / now
        a = month_side(t['d']); q = t['q']; mo = 4 * sum(n * SWING[k] * (x != 0) for n, x, k in zip(q, a, ('mes', 'zn', 'zb'))) / now; return s, c, b, mo
    P = [parts(t) for t in T]
    for n, f in (('everything', sum), ('  stocks', lambda x: x[0]), ('  coins and gold', lambda x: x[1]), ('  basket', lambda x: x[2]), ('  month end', lambda x: x[3])): a = [f(x) for x in P]; print(f'   {n:18s} typical {pc(Q(a, .5))}, busiest 5% {pc(Q(a, .95))}, highest {pc(max(a))}')
    print('   size of all open stock trades against the account: typical', f"{Q([sum(h[1] for h in t['held']) for t in T if t['held']], .5):.1f}x when any are open, busiest 5% of evenings {Q([sum(h[1] for h in t['held']) for t in T], .95):.1f}x, highest {max(sum(h[1] for h in t['held']) for t in T):.1f}x")
    print('\n3. If tomorrow repeated a famous bad day, with the positions of every evening 2018-26')
    ev = {'2008-10-15': 'S&P -9%, during the crash', '2011-08-08': 'S&P -6.5%', '2018-02-05': 'S&P -4%, sudden', '2020-03-09': 'opened -7%, oil crash', '2020-03-12': 'S&P -9.6%, Bitcoin -39%', '2020-03-16': 'opened -10%', '2024-08-05': 'Japan crash', '2025-04-04': 'tariffs, S&P -6%'}
    X = {f'{k} ({v})': JOINT[day(k)] for k, v in ev.items()}; o = JOINT[day('2020-03-16')]; X['made up: shares open -20% (as in 1987)'] = {**o, 'spy_gap': -.2, 'spy_day': 0.0, 'SP500': -.2, 'NASDAQ': -.2, 'NIKKEI': -.15, 'btc': -.3, 'eth': -.35}
    ts = T[::1]
    print(f"   {'':52s}{'stops work, gaps included':>34s}{'nothing gets out':>30s}"); print(f"   {'':52s}{'typical':>10s}{'worst 5%':>12s}{'worst':>12s}{'typical':>10s}{'worst 5%':>10s}{'worst':>10s}")
    for n, x in X.items():
        a = [sum(hit(t, x, B).values()) for t in ts]; b = [sum(hit(t, x, B, False).values()) for t in ts]; print(f'   {n:52s}{pc(Q(a, .5)):>10s}{pc(Q(a, .05)):>12s}{pc(min(a)):>12s}{pc(Q(b, .5)):>10s}{pc(Q(b, .05)):>10s}{pc(min(b)):>10s}')
    x = X['2020-03-16 (opened -10%)']; k = sorted(T, key=lambda t: sum(hit(t, x, B).values()))[len(T) // 20]; print('   which part loses on 16 March 2020, on a worst-5% evening:', {a: pc(b) for a, b in hit(k, x, B).items()})
    alld = [JOINT[d] for d in JD if d >= day('2002-02-01') and JOINT[d]['spy_gap'] is not None]; rnd = random.Random(5); s = [sum(hit(rnd.choice(T), rnd.choice(alld), B).values()) for _ in range(60000)]
    print('   any evening with any day since 2002: loses 5% or more', f'{sum(v <= -.05 for v in s) / len(s):.1%}', ', 10% or more', f'{sum(v <= -.1 for v in s) / len(s):.2%}', ', 20% or more', f'{sum(v <= -.2 for v in s) / len(s):.3%}')
    print('\n4. Margin'); g = [margin(t) for t in T]; print('   margin used, share of the account: typical', pc(Q(g, .5)), ', busiest 5%', pc(Q(g, .95)), ', highest', pc(max(g)), '; evenings over 100%:', f'{sum(v > 1 for v in g) / len(g):.1%}')
    for n in ('2020-03-12 (S&P -9.6%, Bitcoin -39%)', '2020-03-16 (opened -10%)', 'made up: shares open -20% (as in 1987)'):
        c = 0
        for t, m in zip(T, g): l = hit(t, X[n], B, False); c += (m + l['stocks'] / 4) / max(1e-9, 1 + sum(l.values())) > 1
        print(f'   after {n}: margin above the account on {c / len(T):.1%} of evenings if nothing gets out')
    print('\n5. What the plan did in the real crashes (valued daily, 2003-26)')
    R3 = run('2003-01-01', **LIVE, marks=marker()); e = R3.eq; i0 = R3.start
    for n, a, b in (('October 2008', '2008-09-12', '2008-11-21'), ('May 2010', '2010-04-26', '2010-05-26'), ('August 2011', '2011-07-22', '2011-08-22'), ('August 2015', '2015-08-17', '2015-09-04'), ('February 2018', '2018-01-26', '2018-02-12'), ('March 2020', '2020-02-19', '2020-03-23'), ('2022', '2022-01-03', '2022-10-14'), ('August 2024', '2024-07-31', '2024-08-08'), ('April 2025', '2025-04-02', '2025-04-08')):
        w = e[day(a) - i0:day(b) - i0 + 1]; top = 0; dr = 0
        for v in w: top = max(top, v); dr = max(dr, 1 - v / top)
        sp = 1
        for d in JD:
            if day(a) < d <= day(b): sp *= 1 + SPX(JOINT[d])
        print(f'   {n:14s} plan {w[-1] / w[0] - 1:+.0%}, deepest drop inside it {dr:.0%}, S&P 500 {sp - 1:+.0%}')
    d1 = sorted((R.eq[i] / R.eq[i - 1] - 1, i) for i in range(1, len(R.eq)))[:5]; print('   worst single days 2018-26:', ', '.join(f'{dt.date.fromordinal(R.start + i)} {v:.0%}' for v, i in d1))
    print('\n6. What a limit would have done (LIVE, valued daily). Worst case = 12 March 2020 repeated on the worst evening')
    print(f"   {'':46s}{'2018-26':>16s}{'2003-26':>16s}{'worst 5%':>10s}{'worst':>8s}")
    x = X['2020-03-12 (S&P -9.6%, Bitcoin -39%)']
    for n, k in [('no limit (the plan)', {})] + [(f'no new stock orders above {pc(c)} total risk', dict(total_cap=c)) for c in (.8, .7, .6, .5)] + [(f'open stocks at most {l}x the account', dict(max_lev=l)) for l in (2, 1.5, 1)] + [('stock risk 4% each', dict(risk=.04)), ('coins 15% each', dict(coin=.15)), ('basket at 10% swings', dict(basket=.10))]:
        a, tt = traced(**k); b = run('2003-01-01', **{**LIVE, **k}, marks=marker()); h = [sum(hit(t, x, B).values()) for t in tt]; print(f'   {n:46s}{pc(a.gain):>9s} -{pc(a.drop):>5s}{pc(b.gain):>10s} -{pc(b.drop):>4s}{pc(Q(h, .05)):>10s}{pc(min(h)):>8s}')
    print('\n7. Chance of a drop this deep in the next 12 months (20-day pieces of the tested years, shuffled 4,000 times)')
    def odds(eq, cut):
        r = [eq[i] / eq[i - 1] - 1 for i in range(1, len(eq))]; m = st.mean(r); r = [v - cut * m for v in r]; g = random.Random(3); out = []; fin = []
        for _ in range(4000):
            v = top = 1; dr = 0
            for _ in range(19):
                j = g.randrange(len(r) - 20)
                for z in r[j:j + 20]: v *= 1 + z; top = max(top, v); dr = max(dr, 1 - v / top)
            out.append(dr); fin.append(v)
        return [sum(o >= c for o in out) / len(out) for c in (.2, .3, .4, .5)] + [sum(f < 1 for f in fin) / len(fin)]
    print(f"   {'':44s}{'20%+':>7s}{'30%+':>7s}{'40%+':>7s}{'50%+':>7s}{'losing year':>13s}")
    for n, eq, c in (('as tested 2018-26', R.eq, 0), ('as tested 2003-26', R3.eq, 0), ('half the daily gain, 2018-26', R.eq, .5), ('no gain at all, 2018-26', R.eq, 1)): o = odds(eq, c); print(f'   {n:44s}' + ''.join(f'{v:>7.0%}' for v in o[:4]) + f'{o[4]:>13.0%}')
    print('\n8. Extra checks'); a, _ = traced(**REAL); print('   with real-world costs (REAL), valued daily:', a, '| 2003-26:', run('2003-01-01', **REAL, marks=marker()))
    for n in ('2020-03-12 (S&P -9.6%, Bitcoin -39%)', '2020-03-16 (opened -10%)'): h = [sum(hit(t, X[n], B).values()) for t in T]; print(f'   {n}: loses 25% or more on {sum(v <= -.25 for v in h) / len(h):.0%} of evenings, 40% or more on {sum(v <= -.4 for v in h) / len(h):.1%}')
    v = []
    for t, u in zip(T, T[1:]):
        n = JD[bisect.bisect_right(JD, t['d'])]
        if n == u['d'] and not t['held'] and not t['orders']: q = JOINT[n]; v.append((sum(hit(t, {**q, 'spy_gap': q['spy_gap'] or 0, 'spy_day': q['spy_day'] or 0}, B).values()), u['A'] / t['A'] - 1))
    print(f'   does the shock tool get ordinary days right? evenings without stocks: correlation with the real next day {st.correlation(*zip(*v)):.2f}, size {st.linear_regression(*zip(*v)).slope:.2f} (1 = exact), {len(v)} days')
    print('   16 March 2020 with stocks falling 1.0 / 1.2 / 1.5 / 2.0 times the S&P, worst 5%:', ', '.join(pc(Q([sum(hit(t, X['2020-03-16 (opened -10%)'], b).values()) for t in T], .05)) for b in (1, 1.2, 1.5, 2)))

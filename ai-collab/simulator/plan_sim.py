"""The live trading plan as one account, in one file. Standard Python only.

  python3 plan_sim.py          the main results
  python3 plan_sim.py check    proves it reproduces the documented 183% / 110% before anything is changed

run(**settings) returns a Result. DOCUMENTED is the old test behind the website. LIVE follows the written rules more closely:
basket stops, the 5% limit on every basket trade, fees and moving contracts to the next month. REAL adds what a real account would pay.
All results before 25 December 2026 come from years that were also used to choose the rules.
"""
import csv, gzip, json, os, random, sys, datetime as dt
from collections import defaultdict
HERE = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'data')
START = 98417.99; END = '2026-12-21'
def rows(n):
    f = os.path.join(HERE, n)
    with (gzip.open(f, 'rt') if n.endswith('.gz') else open(f)) as h: yield from csv.DictReader(h)
day = lambda s: dt.date.fromisoformat(s).toordinal()
num = lambda s: float(s) if s else None

# ---- data ----
DIPS = defaultdict(list)
for r in rows('dips.csv.gz'):
    DIPS[day(r['date'])].append(dict(list=r['list'], sym=r['symbol'], sell=float(r['selloff_ratio']), atr=float(r['atr_pct']), gain=float(r['six_month_gain_pct']),
        filled=r['filled'] == '1', res=num(r['result_pct_before_costs']), days=int(float(r['days_until_closed'] or 0))))
HOLD = {(day(r['date']), r['what']): (float(r['result']), r['state']) for r in rows('coins_gold.csv.gz')}
MARKETS = json.load(open(os.path.join(HERE, 'markets.json'))); NAMES = list(MARKETS)
BASKET = defaultdict(list)
for r in rows('basket.csv.gz'):
    BASKET[day(r['date'])].append((r['market'], int(r['signal']), num(r['usual_day']) or 0, num(r['move']) or 0, num(r['above_exit']), float(r['weight']), float(r['spread']), num(r['open_vs_close']), num(r['high_vs_close']), num(r['low_vs_close'])))
MONTH = {day(r['date']): (r['window'] == '1', float(r['sp500']), float(r['bond10']), float(r['bond30']), num(r['basket_margin'])) for r in rows('month_end.csv')}
MARGIN = {}; _m = 0
for _d in range(day('2002-12-01'), day('2027-01-01')):
    if _d in MONTH and MONTH[_d][4] is not None: _m = MONTH[_d][4]
    MARGIN[_d] = _m
US = {2003: 'us2003', 2009: 'us2009', 2015: 'us2015', 2021: 'us2021'}
def lists(y): return [US[max(k for k in US if k <= y)]] + (['uk2021'] if y >= 2021 else ['uk2015'] if y >= 2015 else []) + (['kr5', 'tw5', 'th3', 'za1'] if y >= FIRST_NEW else [])
FIRST_NEW = 2013
NEED = {'kr5': 4, 'tw5': 4, 'th3': 4}
TAX = {'uk2015': .5, 'uk2021': .5, 'kr5': .2, 'tw5': .3, 'za1': .25}          # share taxes, % of the trade, on top of the 0.3%
ROLLS = dict(SP500=0, NASDAQ=0, NIKKEI=0, US2=4, US10=4, US30=4, EUR=4, JPY=4, AUD=4, MXP=4, GOLD=6, COPPER=5, CRUDE_W=12, GAS_US=12, CORN=5, SOYBEAN=7)   # contract changes a year
SWING = {'mes': 528, 'zn': 340, 'zb': 622}                                    # dollars one usual day is worth on one contract, late 2026

# ---- settings ----
DOCUMENTED = dict(stops='none', cap=None, fut_cost=.01, rolls=False, stock_cost=.3, taxes=False, stop_slip=0, gold_carry=0, coin_extra=0, new_from=2013)
LIVE = {**DOCUMENTED, 'stops': 'day', 'cap': .05, 'fut_cost': .05, 'rolls': True}
REAL = {**LIVE, 'taxes': True, 'stop_slip': 1.0, 'gold_carry': .05, 'coin_extra': .3}

class Result:
    def __init__(s, start, eq, log, trades, basket): s.start, s.eq, s.log, s.trades, s.basket = start, eq, log, trades, basket
    @property
    def gain(s): return s.eq[-1] ** (365.25 / len(s.eq)) - 1
    @property
    def drop(s):
        top = 1.0; w = 0
        for e in s.eq: top = max(top, e); w = max(w, 1 - e / top)
        return w
    def year(s): return [s.eq[i + 365] / s.eq[i] - 1 for i in range(0, len(s.eq) - 365, 7)]
    def __str__(s): return f'{100 * s.gain:.0f}% a year, worst drop {100 * s.drop:.0f}%'

def month_size(money):
    u, cap = .0125 * money, .05 * money; r = lambda x: int(x + .5)
    zb = min(r(u / 2 / SWING['zb']), int(cap / 3 / SWING['zb'])); zn = max(0, r((u - zb * SWING['zb']) / SWING['zn'])); mes = r(u / SWING['mes'])
    while mes > 0 and cap / (mes * SWING['mes']) < 3: mes -= 1
    return mes, zn, zb

def whole_risk(held, pos, pos0, fut, d, A, w):
    now = A * START
    return sum(p['size'] * max(0, p['far'] + p['mark']) / 100 for p in held) / A + sum(max(0, v - pos0[k] * (.95 if k == 'gold' else .9)) for k, v in pos.items()) / A + sum(max(0, p['side'] * p['run'] + p['far']) / p['ud'] * p['lots'] * MARKETS[m]['usd_per_usual_day'] * MARKETS[m]['step'] / now for m, p in fut.items()) + (.10 if w else 0)

def run(start='2018-01-01', end=END, risk=.05, places=8, a_night=5, coin=.25, gold=1.0, basket=.15, month=True, stocks=True, whole=True, choose=None, miss_fill=None, rank=None, marks=None, trace=None, total_cap=None, max_lev=4, **over):
    # marks(order, day) = daily price of a stock trade against its entry, in %: the account is then valued every day with open trades. trace = a list that gets every evening's positions.
    # total_cap = no new stock order if all stops together would cost more than this share of the account (a test, not a rule)
    o = {**LIVE, **over}; a, b = day(start), day(end); E = S = top = 1.0; held = []; pos = {}; pos0 = {}; fut = {}; q = None; lastwin = -99; A = 1.0; eq = []; log = []; trades = []; done = []
    for d in range(a, b):
        y = dt.date.fromordinal(d).year; pnl = 0; E0 = E
        # stocks: booked on the day they close
        keep = []
        for p in held:
            if p['until'] > d: keep.append(p); continue
            c = o['stock_cost'] + (TAX.get(p['list'], 0) if o['taxes'] else 0); r = p['res'] - (o['stop_slip'] if p['res'] <= -.9 * p['far'] else 0)
            g = p['size'] * (r - c) / 100; pnl += g; S = max(1e-9, S * (1 + g / E)); top = max(top, S); trades.append((p['placed'], d, p['list'], p['sym'], (r - c) / p['far'], g / E))
        held = keep
        # coins and gold
        legs = {'gold': gold} if y < 2018 else {'btc': coin, 'xrp' if y < 2020 else 'eth': coin, 'gold': gold}
        pos = {k: v for k, v in pos.items() if k in legs}
        for k, w in legs.items():
            h = HOLD.get((d, k))
            if not h or not w: continue
            r, st = h; r -= o['gold_carry'] / 252 if k == 'gold' else o['coin_extra'] / 100 * {'e': 1, 'x': 1, 's': 1, 'b': 2}.get(st, 0)
            v = pos.get(k) or w * A; g = v * r; new = k not in pos; pnl += g
            if st in 'he':
                pos[k] = v + g
                if new: pos0[k] = v
            else: pos.pop(k, None)
        # trend basket: money = account in dollars, a position is (side, lots, dollars per usual day, usual day at entry, moves since entry, stop distance)
        money = A * START; bk = 0.0
        if basket and d in BASKET:
            for m, sig, ud, mv, room, wt, sp, op, hi, lo in BASKET[d]:
                p = fut.get(m); one = MARKETS[m]['usd_per_usual_day'] * MARKETS[m]['step']
                if p:
                    before = p['run']; p['run'] += mv; out = None
                    if o['stops'] != 'none' and p['side'] * p['run'] <= -p['far']: out = p['run']                                   # closed beyond the stop
                    if o['stops'] == 'day' and hi is not None:                                                                    # touched during the day, sold at the stop or at a worse open
                        worst = p['run'] + (lo if p['side'] > 0 else hi)
                        if p['side'] * worst <= -p['far']: out = p['side'] * min(-p['far'], p['side'] * (p['run'] + op))
                    end_ = p['run'] if out is None else out; bk += p['side'] * p['lots'] * one * (end_ - before) / p['ud']
                    if o['rolls']: bk -= ROLLS[m] / 260 * 2 * o['fut_cost'] * p['lots'] * one
                    if out is not None: bk -= p['lots'] * one * o['fut_cost']; done.append((p['on'], d, m, 'stop', p['risk'])); fut.pop(m); p = None
                if p and p['side'] == sig: continue
                if p: bk -= p['lots'] * one * o['fut_cost']; done.append((p['on'], d, m, 'exit', p['risk'])); fut.pop(m)
                if sig and ud > 0:
                    far = max(0, sig * room) / ud + 2 if room is not None else 4; lots = min(basket / 16 / sp, 60) * wt * money / one
                    if whole: lots = int(lots + .5)
                    if o['cap']:
                        most = o['cap'] * money / (far * one); lots = min(lots, int(most + 1e-9) if whole else most)
                    if lots: fut[m] = dict(side=sig, lots=lots, ud=ud, run=0.0, far=far * ud, on=d, risk=lots * one * far / money); bk -= lots * one * o['fut_cost']
        pnl += bk / START
        # month end
        w, x1, x2, x3, _ = MONTH.get(d, (False, 0, 0, 0, 0))
        if month:
            if w and (q is None or d - lastwin > 12): q = month_size(money)
            if w: lastwin = d
            if q and (x1 or x2 or x3): pnl += (q[0] * SWING['mes'] * x1 + q[1] * SWING['zn'] * x2 + q[2] * SWING['zb'] * x3) / START
        E = max(1e-9, E + pnl)
        if marks:
            for p in held: p['mark'] = p['path'].get(d, p['mark'])
        A = max(1e-9, E + sum(p['size'] * p['mark'] / 100 for p in held)) if marks else E; eq.append(A)
        # tonight's stock orders
        tonight = []
        if stocks and d in DIPS:
            ok = [l for l in lists(y) if not (l in ('kr5', 'tw5', 'th3', 'za1') and y < o['new_from'])]; have = {p['sym'] for p in held}
            c = [z for z in DIPS[d] if z['list'] in ok and z['sell'] >= NEED.get(z['list'], 1.5) and z['sym'] not in have]; c.sort(key=lambda z: ok.index(z['list']))
            c.sort(key=rank or (lambda z: z['gain']), reverse=True)
            if choose: c = choose(c)
            at = sum(p['k'] for p in held) / A; inv = sum(p['size'] for p in held) / A; free = places - len(held); n = 0
            lev = 4 * (1 - sum(v / A / (50 if k == 'gold' else 10) for k, v in pos.items()) - (MARGIN[d] * basket / .15 if basket else 0) - (.19 if w and month else 0)); f = risk / 2 if S < .75 * top else risk
            tot = whole_risk(held, pos, pos0, fut, d, A, w and month) if total_cap else 0; lev = min(lev, max_lev)
            for z in c:
                if free <= 0 or n >= a_night: break
                far = 3 * z['atr'] / (1 - z['atr'] / 100); size = f / (far / 100)
                if at + f > places * risk + 1e-9 or inv + size > lev or (total_cap and tot + f > total_cap): continue
                tot += f; at += f; inv += size; free -= 1; n += 1; tonight.append((z['list'], size, z['atr'], far))
                if z['filled'] and not (miss_fill and miss_fill()): held.append(dict(list=z['list'], sym=z['sym'], placed=d, until=d + z['days'], size=size * A, k=f * A, res=z['res'], far=far, mark=0.0, path=marks(z, d) if marks else None))
        # risk tonight, as a share of the account, if every stop is hit from here
        now = A * START; br = 0; bn = 0
        for m, p in fut.items(): one = MARKETS[m]['usd_per_usual_day'] * MARKETS[m]['step']; br += max(0, p['side'] * p['run'] + p['far']) / p['ud'] * p['lots'] * one / now
        log.append((d, A, sum(p['k'] for p in held) / A, sum(v * .1 for k, v in pos.items() if k != 'gold') / A, pos.get('gold', 0) * .05 / A, br, .10 if w and month else 0, sum(p['size'] for p in held) / A, len(fut)))
        if trace is not None: trace.append(dict(d=d, A=A, held=[(p['list'], p['size'] / A, p['far'], p['mark'], p['placed']) for p in held], pos={k: (v / A, pos0[k] / A) for k, v in pos.items()}, orders=tonight, fut={m: dict(p) for m, p in fut.items()}, q=month_size(now) if month else None, w=w))
    return Result(a, eq, log, trades, done)

def strict(runs=60, miss=.2, how='candidates', **kw):
    """Average of many runs that each miss a random fifth. how='candidates' is the old stricter test, 'fills' really loses the trades"""
    g = []; w = []
    for i in range(runs):
        r = random.Random(1000 + i); x = run(**kw, **({'choose': lambda c: [z for z in c if r.random() > miss]} if how == 'candidates' else {'miss_fill': lambda: r.random() < miss})); g.append(x.gain); w.append(x.drop)
    g.sort(); return f'{100 * sum(g) / runs:.0f}% a year ({100 * g[int(.05 * runs)]:.0f} to {100 * g[int(.95 * runs) - 1]:.0f}), worst drop {100 * sum(w) / runs:.0f}%'

def check():
    a, b = run(**DOCUMENTED), run('2003-01-01', **DOCUMENTED); good = abs(a.gain - 1.831) < .002 and abs(a.drop - .327) < .002 and abs(b.gain - 1.100) < .002 and abs(b.drop - .345) < .002
    print('documented 2018-26 (should be 183.1%, 32.7%):', f'{100 * a.gain:.1f}%, {100 * a.drop:.1f}%'); print('documented 2003-26 (should be 110.0%, 34.5%):', f'{100 * b.gain:.1f}%, {100 * b.drop:.1f}%')
    c = run('2003-01-01'); over = [x for x in c.basket if x[4] > .05]; print('basket trades over 5% at risk with the limit on:', len(over), 'of', len(c.basket)); print('PASS' if good and not over else 'FAIL'); return good and not over

if __name__ == '__main__':
    if 'check' in sys.argv: sys.exit(0 if check() else 1)
    for n, s in (('documented test', DOCUMENTED), ('live rules', LIVE), ('live rules, costs of a real account', REAL), ('the same, newer countries from 2021 only', {**REAL, 'new_from': 2021})):
        print(n); print('   one run 2018-26:', run(**s)); print('   one run 2003-26:', run('2003-01-01', **s)); print('   stricter test 2018-26:', strict(**s))

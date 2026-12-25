# Reads the "dips with features" export (backtest/dips_features.pine) into one table per market list
import numpy as np, pandas as pd, datetime as dt, sys, glob, os
from dips_world import FXR
B = dt.date(2003, 1, 1)
NM = ['rsi', 'd200', 'm1', 'm3', 'm12', 'pull', 'day1', 'day5', 'vol', 'loc', 'run', 'gap', 'atrr', 'd52', 'smooth', 'big']
FX = {'uk': lambda y: 10 ** 1.89, 'kr': lambda y: FXR['South Korea'].get(y, 1440), 'tw': lambda y: 30.5, 'th': lambda y: 33, 'za': lambda y: FXR['South Africa'].get(y, 1700)}
def load(paths):
    rows = []; cur = ''; S = {}
    for path in paths:
        for line in open(path):
            line = line.rstrip('\n')
            if line.startswith('SET '): cur = line[4:].replace('feat ', ''); continue
            if not line or cur.startswith('legs'): continue
            s, nb, txt = line.split('|', 2); d = 0
            for t in txt.split(';'):
                if not t: continue
                f = t.split(':'); d += int(f[0]); x = f[1]
                if len(x) != 39: continue
                r = [cur, s, d, int(x[0:2]) / 10, int(x[2:5]), int(x[5:7]) / 10] + [int(x[7 + 2 * i:9 + 2 * i]) for i in range(16)]
                r += [int(f[2]) / 100, int(f[3])] + [int(z) / 100 for z in f[4:9]] + [np.nan] * (5 - len(f[4:9])) if len(f) > 3 else [np.nan] * 7
                rows.append(r)
    D = pd.DataFrame(rows, columns=['set', 'sym', 'd', 'ap', 'mom', 'lto'] + NM + ['r', 'h', 'c0', 'c1', 'c2', 'c3', 'c5'])
    D['date'] = pd.Timestamp('2003-01-01') + pd.to_timedelta(D.d, 'D'); D['y'] = D.date.dt.year
    mk = D.set.str[:2]; D['mk'] = mk
    fx = np.ones(len(D))
    for k, f in FX.items():
        m = (mk == k).values
        if m.any(): fx[m] = [f(y) for y in D.y.values[m]]
    D['to'] = 10 ** D.lto / fx / 1e6
    return D
def busy(D):
    """setups that day against the median of the past 250 weekdays, per list"""
    out = np.zeros(len(D))
    for s, g in D.groupby('set'):
        c = g.groupby('d').size(); lo, hi = c.index.min(), c.index.max()
        cal = np.array([d for d in range(lo, hi + 1) if (B + dt.timedelta(int(d))).weekday() < 5]); a = c.reindex(cal).fillna(0).values
        med = np.array([np.sort(a[max(0, i - 250):i])[(i - max(0, i - 250)) // 2] if i >= 60 else np.nan for i in range(len(cal))]); tb = dict(zip(cal, a / np.maximum(1, med)))
        out[g.index.values] = [tb.get(d, 0) if tb.get(d) == tb.get(d) else 0 for d in g.d]
    return out
MIN = {'us': 10, 'uk': 1, 'kr': 5, 'tw': 5, 'th': 3, 'za': 1}
def table(paths, cache='feat.pkl'):
    if os.path.exists(cache) and all(os.path.getmtime(cache) > os.path.getmtime(p) for p in paths): return pd.read_pickle(cache)
    D = load(paths); lim = D.mk.map(MIN); uk = D.mk == 'uk'; ok = (D.to >= lim) & (~uk | (D.lto - 1.89 >= 6.1 - 1e-9)); D = D[ok].reset_index(drop=True); D['tb'] = busy(D)
    ap = D.ap / 100; D['R'] = (np.minimum(D.r, 25) - .3) / (3 * D.ap / (1 - ap)); D['y1'] = D.R.fillna(0); D['fill'] = D.r.notna().astype(int); D.to_pickle(cache); return D
if __name__ == '__main__':
    D = table(sys.argv[1:]); print(len(D), 'setups'); print(D.groupby('set').agg(n=('d', 'size'), syms=('sym', 'nunique'), first=('date', 'min'), last=('date', 'max'), fills=('fill', 'mean'), R=('R', 'mean')).round(3).to_string())

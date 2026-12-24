// The plan as one account, rebuilt outside TradingView from the exported orders and trend legs. Must match backtest/account_sim.js.
const fs = require('fs');
const dayNo = (y, m = 0, d = 1) => Date.UTC(y, m, d) / 864e5 - Date.UTC(1990, 0, 1) / 864e5;
const YR = []; const yearOf = d => YR[d] ??= new Date((d + Date.UTC(1990, 0, 1) / 864e5) * 864e5).getUTCFullYear();
const D0 = dayNo(2003), by = new Map(); let set = '', syms = [];
const files = ['plan_orders.txt', ...(process.env.MORE || '').split(',').filter(Boolean)];
for (const l of files.flatMap(f => fs.readFileSync(__dirname + '/' + f, 'utf8').split('\n'))) {
  if (l.startsWith('SET ')) set = l.slice(4); else if (l.startsWith('SYMS ')) syms = l.slice(5).split(' ');
  else if (l[0] === 'D') { const [a, tb, ...r] = l.split(' '); by.set(set + '/' + (+a.slice(1) + D0), r.map(z => { const f = z.split(',').map(Number); return { sym: syms[f[0]], ap: f[1] / 10, mom: f[2], tb: +tb, F: f.length > 3 ? [f[3] / 100, f[4]] : null }; })); }
}
const legs = {}; for (const l of fs.readFileSync(__dirname + '/plan_legs.txt', 'utf8').split('\n')) { const i = l.indexOf(' ', 4), k = l.slice(4, i), m = new Map(); let d = 0; for (const t of l.slice(i + 1).split(';').filter(Boolean)) { const [a, b] = t.split(':'); d += +a; m.set(d, [parseFloat(b) / 1e4, b.slice(-1)]); } legs[k] = m; }
const coins = (w = 0.25) => [{ w, key: y => y < 2018 ? '' : 'BITSTAMP:BTCUSD/50/10/0' }, { w, key: y => y < 2018 ? '' : (y < 2020 ? 'BITSTAMP:XRPUSD' : 'BITSTAMP:ETHUSD') + '/50/10/0' }];
const gold = (w = 1) => [{ w, key: () => 'TVC:GOLD/200/5/0' }];
// extra(d, E) can return the day's profit as a share of the account from other strategies; extra.lev(d) the share of stock margin they use
const sim = (o = {}) => {
  const { from = 2018, to = dayNo(2026, 11, 21), L = [...coins(), ...gold()], f = 0.05, maxPos = 8, maxOrd = 5, cost = 0.3, need = 1.5, india = false, k = 1, brake = 0.25, extra = null, stocks = true, scale = 1, marg = null, S0 = null, more = null, pick = null } = o;
  const setOf = y => y < 2009 ? ['us2003'] : y < 2015 ? ['us2009'] : y < 2021 ? ['us2015', 'uk2015'] : ['us2021', 'uk2021', ...(india ? ['in2021'] : [])];
  const setsAt = y => [...(o.setOf || setOf)(y), ...(more ? more(y) : [])];
  const cnt = {}; let E = 1, S = 1, sp = 1, n = 0, w = 0, open = []; const V = L.map(() => 0), cur = L.map(() => ''), P = [], a = dayNo(from), ST = [];
  for (let d = a; d < to; d++) {
    const y = yearOf(d); let pnl = 0;
    open = open.filter(p => { if (p.x > d) return true; const g = p.N * k * (p.r - (o.costBy ? o.costBy(p.s, cost) : cost)) / 100; pnl += g; S = Math.max(1e-9, S * (1 + g / E)); sp = Math.max(sp, S); n++; if (p.r > cost) w++; const q = cnt[p.s.split(':')[0]] ??= [0, 0]; q[0]++; q[1] += g / E; return false; });
    L.forEach((q, i) => { const key = q.key(y); if (key !== cur[i]) { V[i] = 0; cur[i] = key; } const x = key && legs[key].get(d); if (!x) return; if (V[i] === 0) V[i] = q.w * E; const p = V[i] * x[0] * k; pnl += p; V[i] = x[1] === 'h' || x[1] === 'e' ? V[i] + p : 0; });
    if (extra) pnl += extra(d, E) * E * k;
    E = Math.max(1e-9, E + pnl); P.push(E); ST.push(S);
    if (!stocks) continue;
    let c = []; for (const s of setsAt(y)) { const t = by.get(s + '/' + d), nd = o.needBy && o.needBy[s] || need; if (t) for (const x of t) if (x.tb >= nd) c.push(x); }
    if (!c.length) continue;
    const held = new Set(open.map(p => p.s)); c = c.filter(x => !held.has(x.sym)).sort((p, q) => q.mom - p.mom); if (pick) c = pick(c, open);
    let rk = open.reduce((t, p) => t + p.k, 0) / E, nt = open.reduce((t, p) => t + p.N, 0) / E, sl = maxPos - open.length, ord = 0;
    const lev = 4 * (1 - V.reduce((t, v, i) => t + v / E / (L[i].key(y).includes('GOLD') ? 50 : 10), 0) - (marg ? marg(d) : 0)), ff = S < (1 - brake) * sp ? f / 2 : f;
    const mo = o.ordBy ? o.ordBy(c) : maxOrd, keep = o.keepBy ? o.keepBy(c) : 0;
    for (const x of c) { if (sl <= keep || ord >= mo) break; const N = ff / (3 * x.ap / (1 - x.ap / 100) / 100); if (rk + ff > maxPos * f + 1e-9 || nt + N > lev) continue; rk += ff; nt += N; sl--; ord++; if (x.F) open.push({ s: x.sym, x: d + x.F[1], N: N * E, r: x.F[0], k: ff * E }); }
  }
  return { P, from: a, n, win: n ? w / n : 0, ST, by: cnt };
};
const stat = (P, from) => {
  let pk = 1, dd = 0, ddAt = 0; P.forEach((e, i) => { pk = Math.max(pk, e); if (1 - e / pk > dd) { dd = 1 - e / pk; ddAt = i; } });
  const n = P.length, cagr = Math.pow(P[n - 1], 365.25 / n) - 1, r = []; for (let i = 0; i + 365 < n; i += 7) r.push(P[i + 365] / P[i] - 1); r.sort((x, y) => x - y);
  const q = z => Math.round(100 * r[Math.floor(z * (r.length - 1))]), sh = t => Math.round(100 * r.filter(t).length / r.length), ye = []; let p = 1, y = yearOf(from); P.forEach((e, i) => { if (i === n - 1 || yearOf(from + i + 1) !== y) { ye.push(Math.round(100 * (e / p - 1))); p = e; y = yearOf(from + i + 1); } });
  const t = []; for (let i = 0; i < n; i += 14) { let j = i; while (j < n && P[j] / P[i] < 1e6 / 98417.99) j++; if (j < n) t.push((j - i) / 365.25); } t.sort((x, y) => x - y);
  let s = 0, s2 = 0; for (let i = 1; i < n; i++) { const z = P[i] / P[i - 1] - 1; s += z; s2 += z * z; } const m = s / (n - 1), sd = Math.sqrt(s2 / (n - 1) - m * m), sharpe = m / sd * Math.sqrt(365.25);
  return { cagr, dd, sharpe, med: q(.5), lo: q(.1), hi: q(.9), worst: q(0), best: q(1), lost: sh(x => x < 0), dbl: sh(x => x >= 1), x5: sh(x => x >= 4), x10: sh(x => x >= 9), t: t.length ? t[t.length >> 1] : null, ye, ddDay: from + ddAt };
};
const show = (nm, r) => { const s = stat(r.P, r.from); console.log(nm.padEnd(44), `${(100 * s.cagr).toFixed(0)}%/yr dd${(100 * s.dd).toFixed(0)} Sh${s.sharpe.toFixed(2)} | 12m: ${s.worst}/${s.lo}/${s.med}/${s.hi}/${s.best} lost${s.lost}% 2x${s.dbl}% 5x${s.x5}% 10x${s.x10}% | $1M ${s.t ? s.t.toFixed(1) : '-'}y | ${s.ye.join(' ')}`); return s; };
module.exports = { sim, stat, show, coins, gold, dayNo, yearOf, legs, by };
if (require.main === module) { show('plan 2018-26', sim()); show('plan 2003-26', sim({ from: 2003 })); show('stocks alone 2018-26', sim({ L: [] })); show('stocks alone 2003-26', sim({ from: 2003, L: [] })); show('coins alone 2018-26', sim({ L: coins(), stocks: false })); show('gold alone 2003-26', sim({ from: 2003, L: gold(), stocks: false })); show('with India', sim({ india: true })); }

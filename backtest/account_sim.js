// One account running the whole plan: sell-off dips + Bitcoin/Ether trend + gold trend.
// Runs inside a TradingView tab. The exported orders and prices are kept in that browser's IndexedDB "claude_tests" (keys r7, stops, coins, idx).
// Paste the whole file into the browser tool, then: await simLoad(); simPlan({...}) prints one line per test.
//
// Stock dips come from claude_fairtest7.pine (every order, 1 ATR deep column). Trends come from claude_fairtest8.pine (with real stops).
// Dips are booked when a trade closes. Trend positions are sized when they open, never topped up, and valued every day.
// Results on 22 Dec 2026: 86% a year and a 42% worst drop for 2018-2026, 53% a year for 2003-2026.
window.dayNo = (y, m = 0, d = 1) => Date.UTC(y, m, d) / 864e5 - Date.UTC(1990, 0, 1) / 864e5;
window.yearOf = d => new Date((d + Date.UTC(1990, 0, 1) / 864e5) * 864e5).getUTCFullYear();
window.simLoad = async () => {
  const db = key => new Promise((ok, no) => { const q = indexedDB.open('claude_tests', 1); q.onerror = () => no(q.error); q.onsuccess = () => { const r = q.result.transaction('kv').objectStore('kv').get(key); r.onsuccess = () => ok(r.result); r.onerror = () => no(r.error); }; });
  const r7 = await db('r7'), stops = await db('stops');
  // order record: day : up/down flags : ATR% x10 : 6-month gain : log10 daily value x10 : fill at close : fill at 0.5 ATR : fill at 1 ATR ("gain/days" or "x")
  const fx = { us: 0, uk: 1.89, in: 1.93 }, mv = { us: 7, uk: 6.1, in: 6.5 }, O = [];
  for (const b of r7) { if (!b.txt || !/^(us|uk|in)/.test(b.nm)) continue; const m = b.nm.slice(0, 2);
    for (const part of b.txt.split('~').filter(Boolean)) { const j = part.indexOf('|'), sym = part.slice(0, j);
      for (const t of part.slice(j + 1).split(';').filter(Boolean)) { const f = t.split(':'); if (f.length !== 8) continue; const n = f.slice(0, 5).map(Number), ap = n[2] / 10; if (ap > 10 || n[4] / 10 - fx[m] < mv[m]) continue;
        let F = null; if (f[7] !== 'x') { const [a, d] = f[7].split('/').map(Number); F = [Math.min(a / 100, 25), Math.max(1, d)]; } O.push({ set: b.nm, m, sym, d: n[0], ap, mom: n[3], F }); } } }
  // how busy each market is compared with the median of its past 250 trading days
  const wk = d => { const g = new Date(Date.UTC(2003, 0, 1) + d * 864e5).getUTCDay(); return g > 0 && g < 6; };
  for (const s of [...new Set(O.map(x => x.set))]) { const X = O.filter(x => x.set === s), c = new Map(); let lo = Infinity, hi = -Infinity; for (const x of X) { c.set(x.d, (c.get(x.d) || 0) + 1); lo = Math.min(lo, x.d); hi = Math.max(hi, x.d); }
    const cal = []; for (let d = lo; d <= hi; d++) if (wk(d)) cal.push(d); const arr = cal.map(d => c.get(d) || 0), tm = new Map();
    for (let i = 0; i < cal.length; i++) { if (i < 60) { tm.set(cal[i], 0); continue; } const w = arr.slice(Math.max(0, i - 250), i).sort((a, b) => a - b); tm.set(cal[i], Math.max(1, w[Math.floor(w.length / 2)])); }
    for (const x of X) { const q = tm.get(x.d); x.tb = q ? c.get(x.d) / q : 0; } }
  window.simOrders = O; window.simLegs = {};
  for (const [k, x] of Object.entries(stops)) { const m = new Map(); let d = 0; for (const t of x.txt.split(';').filter(Boolean)) { const [a, b] = t.split(':'); d += +a; m.set(d, [parseFloat(b) / 1e4, b.slice(-1)]); } simLegs[k] = m; }
  return { orders: O.length, trends: Object.keys(simLegs).length };
};
// The whole account from 1 January of `from` to day `to`. One balance pays for everything, stock orders are sized on it each evening.
// brakeOn: 'stocks' halves stock risk while the stock trades alone are 25% below their best, 'all' uses the whole account (worse), 'none' switches it off.
// part = share of evenings we show up, k = 0.5 means everything works half as well, fin = yearly interest on money used above the account's own value.
window.simWhole = (o = {}) => {
  const { from = 2018, to = dayNo(2026, 11, 21), legs = [...simCoins(), ...simGold()], f = 0.05, maxPos = 8, maxOrd = 5, cost = 0.3, part = 1, seed = 5, need = 1.5, india = false, k = 1, brake = 0.25, brakeOn = 'stocks', raw = false, fin = 0 } = o;
  const setOf = y => y < 2009 ? ['us2003'] : y < 2015 ? ['us2009'] : y < 2021 ? ['us2015', 'uk2015'] : ['us2021', 'uk2021', ...(india ? ['in2021'] : [])];
  if (!window.simBy) { window.simBy = new Map(); const D0 = dayNo(2003); for (const x of simOrders) if (x.mom >= 20) { const key = x.set + '/' + (x.d + D0); let a = simBy.get(key); if (!a) simBy.set(key, a = []); a.push(x); } }
  let E = 1, pk = 1, dd = 0, S = 1, sp = 1, n = 0, w = 0, sr = seed, open = []; const V = legs.map(() => 0), cur = legs.map(() => ''), P = [], ye = {}, a = dayNo(from); const rnd = () => { sr = (sr * 1103515245 + 12345) % 2147483648; return sr / 2147483648; };
  let gross = 0;
  for (let d = a; d < to; d++) {
    const y = yearOf(d); let pnl = -Math.max(0, V.reduce((t, v) => t + v, 0) + open.reduce((t, p) => t + p.N, 0) - E) * fin / 365;
    open = open.filter(p => { if (p.x > d) return true; const g = p.N * k * (p.r - cost) / 100; pnl += g; S = Math.max(1e-9, S * (1 + g / E)); sp = Math.max(sp, S); n++; if (p.r > cost) w++; return false; });
    legs.forEach((L, i) => { const key = L.key(y); if (key !== cur[i]) { V[i] = 0; cur[i] = key; } const x = key && simLegs[key].get(d); if (!x) return; if (V[i] === 0) V[i] = L.w * E; const p = V[i] * x[0] * k; pnl += p; V[i] = x[1] === 'h' || x[1] === 'e' ? V[i] + p : 0; });
    E = Math.max(1e-9, E + pnl); pk = Math.max(pk, E); dd = Math.max(dd, 1 - E / pk); P.push(E); ye[y] = E;
    let c = []; for (const s of setOf(y)) { const t = simBy.get(s + '/' + d); if (t) for (const x of t) if (x.tb >= need) c.push(x); }
    if (!c.length || (part < 1 && rnd() > part)) continue;
    const held = new Set(open.map(p => p.s)); c = c.filter(x => !held.has(x.sym)).sort((p, q) => q.mom - p.mom);
    let rk = open.reduce((t, p) => t + p.k, 0) / E, nt = open.reduce((t, p) => t + p.N, 0) / E, sl = maxPos - open.length, ord = 0;
    // margin: stocks 4x, coins 10x, gold 50x
    const lev = 4 * (1 - V.reduce((t, v, i) => t + v / E / (legs[i].key(y).includes('GOLD') ? 50 : 10), 0)), hurt = brakeOn === 'all' ? E < (1 - brake) * pk : brakeOn === 'stocks' ? S < (1 - brake) * sp : false, ff = hurt ? f / 2 : f;
    for (const x of c) { if (sl <= 0 || ord >= maxOrd) break; const N = ff / (3 * x.ap / (1 - x.ap / 100) / 100); if (rk + ff > maxPos * f + 1e-9 || nt + N > lev) continue; rk += ff; nt += N; sl--; ord++; if (x.F) open.push({ s: x.sym, x: d + x.F[1], N: N * E, r: x.F[0], k: ff * E }); }
    gross = Math.max(gross, nt);
  }
  if (raw) return P;
  const r = []; for (let i = 0; i + 365 < P.length; i += 7) r.push(P[i + 365] / P[i] - 1); r.sort((x, y) => x - y); const q = z => Math.round(100 * r[Math.floor(z * (r.length - 1))]), sh = t => Math.round(100 * r.filter(t).length / r.length);
  const t = []; let no = 0; for (let i = 0; i < P.length; i += 14) { let j = i; while (j < P.length && P[j] / P[i] < 1e6 / 98417.99) j++; if (j < P.length) t.push((j - i) / 365.25); else no++; } t.sort((x, y) => x - y);
  let p = 1; const Y = Object.values(ye).map(e => { const v = Math.round((e / p - 1) * 100); p = e; return v; });
  return `${(100 * (Math.pow(E, 365.25 / (to - a)) - 1)).toFixed(0)}% a year, worst drop ${Math.round(dd * 100)}% | 12 months: worst ${q(0)}, low tenth ${q(.1)}, typical ${q(.5)}, top tenth ${q(.9)}, best ${q(1)}; lost ${sh(x => x < 0)}%, doubled ${sh(x => x >= 1)}%, 10x ${sh(x => x >= 9)}% | to $1M: ${t.length ? [t[0], t[t.length >> 1], t[t.length - 1]].map(x => x.toFixed(1)).join('/') + ' years' : 'never'} (${t.length} starts, ${no} unfinished) | ${Y.join(' ')} | ${n} stock trades, ${Math.round(100 * w / Math.max(1, n))}% wins, most stock leverage ${gross.toFixed(1)}`;
};
window.simCoins = (w = 0.25, stop = 10, mode = 0) => [{ w, key: y => y < 2018 ? '' : `BITSTAMP:BTCUSD/50/${stop}/${mode}` }, { w, key: y => y < 2018 ? '' : (y < 2020 ? 'BITSTAMP:XRPUSD' : 'BITSTAMP:ETHUSD') + `/50/${stop}/${mode}` }];
window.simGold = (w = 1, stop = 5, mode = 0) => [{ w, key: () => `TVC:GOLD/200/${stop}/${mode}` }];
window.simPlan = () => ({
  'whole plan 2018-2026': simWhole(),
  'whole plan 2003-2026 (coins from 2018)': simWhole({ from: 2003 }),
  'with India': simWhole({ india: true }),
  'stock dips alone 2003-2026': simWhole({ from: 2003, legs: [] }),
  'coins alone': simWhole({ legs: simCoins(), need: 1e9 }),
  'gold alone 2003-2026': simWhole({ from: 2003, legs: simGold(), need: 1e9 }),
  'coins at 37.5% each': simWhole({ legs: [...simCoins(0.375), ...simGold()] }),
  'stock costs doubled': simWhole({ cost: 0.6 }),
  '5% interest on borrowed money': simWhole({ fin: 0.05 }),
  '40% of evenings missed': [5, 11, 23, 37, 58, 71, 93].map(seed => simWhole({ part: 0.6, seed })),
  'half as good': simWhole({ k: 0.5 }),
  'half as good 2003-2026': simWhole({ k: 0.5, from: 2003 }),
});
// Graded risk (23 Dec 2026). Same account, but risk(x) sets the size of each stock order and rank(x) decides which ones get the places.
// One point each for: up 100%+ in six months, ATR 4%+ of price, sell-off 5x normal or more.
//                          2003-2017           2018-2026
//   flat 5% (the plan)     37% a year, -36%    86% a year, -42%
//   graded 3/4/5/5%        32% a year, -34%    80% a year, -43%
//   flat 4%                30% a year, -34%    75% a year, -42%
//   graded 2/3/4/5%        26% a year, -32%    69% a year, -41%
//   pick by grade, 5%      33% a year, -43%    85% a year, -42%
//   graded, 12 stocks      33% a year, -36%    77% a year, -56%
// To rerun: in simWhole use `const f0 = risk(x), ff = hurt ? f0 / 2 : f0` inside the order loop, sort by rank(x), and keep total stock risk at 40%.
window.simGrade = x => (x.mom >= 100 ? 1 : 0) + (x.ap >= 4 ? 1 : 0) + (x.tb >= 5 ? 1 : 0);
// Odds of $1M within 12 months from $98K, weekly start dates 2018-2025 (23 Dec 2026):
//                                   hit $1M   typical 12 months   halved at some point   worst drop overall
//   the plan                        0%        1.8x                0%                     42%
//   10% risk per stock (80% cap)    5%        2.0x                0%                     49%   (131% a year; 53% a year and a 41% drop in 2003-17)
//   coins 100% each                 11%       2.5x                20%                    83%
//   coins 200% each                 17%       3.0x                34%                    99%
'account sim ready';

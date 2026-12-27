const A = require('/home/claude/audit/audit1.js'), { run, line, all, reset, legs, L0, u, rng, live, sim, stat, dayNo, end, many, f, yearOf } = A;
const d0 = dayNo(2018), M = 0.149;                 // mean net R of the 720 trades the account takes in 2018-26
// average daily result of each coin / gold leg while held, in the years the plan uses it
const use = { 'BITSTAMP:BTCUSD/50/10/0': [2018, 2027], 'BITSTAMP:XRPUSD/50/10/0': [2018, 2020], 'BITSTAMP:ETHUSD/50/10/0': [2020, 2027], 'TVC:GOLD/200/5/0': [2018, 2027] };
const mu = {}; for (const [k, [a, b]] of Object.entries(use)) { let s = 0, n = 0; for (const [d, v] of L0[k]) if (d >= dayNo(a) && d < dayNo(b)) { s += v[0]; n++; } mu[k] = s / n; }
console.log('mean result per held day', Object.fromEntries(Object.entries(mu).map(([k, v]) => [k, (100 * v).toFixed(3) + '%'])));
// futures parts together: average share of the account a day
const base = live(); let tot = 0, nd = 0; sim({ from: 2018, to: end, ...live(), stocks: true, extra: (d, E) => { const x = base.extra(d, E); if (x) { tot += x; nd++; } return x; } }); const mf = tot / nd; console.log('futures parts: mean per active day', (100 * mf).toFixed(4) + '%', 'days', nd);
const keep = share => { reset(); for (const [, x, r] of all) x.F[0] = r - (1 - share) * M * u(x.ap); for (const [k, m] of Object.entries(mu)) for (const [d, v] of L0[k]) legs[k].set(d, [v[0] - (1 - share) * m, v[1]]); const o = live(); const e = o.extra; o.extra = (d, E) => { const x = e(d, E); return x ? x - (1 - share) * mf : 0; }; return o; };
const ser = {};
for (const s of [1, .75, .5, .25, 0]) { const o = keep(s); line(`every part keeps ${100 * s}% of its average gain, swings unchanged`, o); ser['edge' + s] = { from: 2018, P: sim({ from: 2018, to: end, ...keep(s) }).P }; }
reset(); require('fs').writeFileSync('/home/claude/audit/series_edge.json', JSON.stringify(ser));
// the ranking rule against random choice, before and after 2018
for (const [a, b] of [[2003, dayNo(2018)], [2018, end], [2015, dayNo(2021)], [2021, end]]) { const lv = run(live(), a, b), res = []; for (let i = 0; i < 200; i++) { const r = rng(77 + 7919 * i); for (let q = 0; q < 5; q++) r(); const s = run({ ...live(), pick: c => c.map(x => [r(), x]).sort((p, q) => p[0] - q[0]).map(z => z[1]) }, a, b); res.push(s.cagr); }
  res.sort((x, y) => x - y); console.log(`${a} to ${b === end ? 2026 : yearOf(b) - 1}: live ranking ${(100 * lv.cagr).toFixed(0)}% | random choice 5/50/95% ${[.05, .5, .95].map(z => (100 * res[Math.floor(z * 199)]).toFixed(0)).join('/')} | share of random runs that beat it ${(res.filter(x => x > lv.cagr).length / 200).toFixed(3)}`); }

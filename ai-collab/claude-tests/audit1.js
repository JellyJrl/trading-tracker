process.chdir('/home/claude/research');
const B = require('/home/claude/research/base.js'), P = require('/home/claude/research/plan.js'), { sim, stat, dayNo, end, many, f, legs, by, yearOf } = B, { live } = require('/home/claude/research/live25.js'), fs = require('fs');
const rng = s => () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648;
const u = ap => 3 * ap / (1 - ap / 100);                                    // stop distance in % of the entry
const run = (o, from = 2018, to = end) => { const r = sim({ from, to, ...o }), s = stat(r.P, r.from); return { ...s, n: r.n, win: r.win, P: r.P }; };
const line = (nm, o, N = 60) => { const s = run(o), m = many({ from: 2018, ...o }, 2018, end, N); console.log(nm.padEnd(66), `one run ${(100 * s.cagr).toFixed(0)}% dd ${(100 * s.dd).toFixed(0)} | strict ${f(m)}`); return m; };
// 1. original results kept aside, so they can be changed and put back
const all = []; for (const [k, a] of by) for (const x of a) if (x.F) all.push([k, x, x.F[0]]);
const L0 = {}; for (const k in legs) L0[k] = new Map([...legs[k]].map(([d, v]) => [d, [...v]]));
const reset = () => { for (const [, x, r] of all) x.F[0] = r; for (const k in legs) for (const [d, v] of L0[k]) legs[k].set(d, [...v]); };
// average edge of the parts in the live version, 2018-26
const taken = []; { const o = live(); const r = sim({ from: 2018, to: end, ...o, costBy: (s, c) => c }); }
const dates = [2018, 2026];
const rs = []; for (const [k, x, r] of all) { const [s, d] = k.split('/'); if (+d >= dayNo(2018) && x.tb >= ({ kr5: 4, tw5: 4, th3: 4 }[s] || 1.5) && x.mom >= 20 && s !== 'in2021' && !['ca2015','ca2021'].includes(s)) rs.push((r - .3) / u(x.ap)); }
console.log('eligible filled orders 2018-26', rs.length, 'mean net R', (rs.reduce((a, b) => a + b, 0) / rs.length).toFixed(3));
// mean net R of the trades the account really takes
const meanTaken = (() => { let s = 0, n = 0; const o = live(); const orig = o.costBy; const r = sim({ from: 2018, to: end, ...o, costBy: (sym, c) => c }); return r; })();
module.exports = { run, line, all, reset, legs, L0, by, u, rng, live, sim, stat, dayNo, end, many, f, yearOf };
if (require.main === module) {
  const base = live(); line('documented live plan', base);
  line('documented "works half as well" (k = 0.5)', live({ k: .5 }));
  // equity curves for Python
  const ser = {}; for (const [n, o, from] of [['live18', live(), 2018], ['live03', live(), 2003], ['dec24_18', B.plan(), 2018], ['dec24_03', B.plan(), 2003], ['half18', live({ k: .5 }), 2018]]) ser[n] = { from, P: sim({ from, to: end, ...o }).P };
  fs.writeFileSync('/home/claude/audit/series.json', JSON.stringify(ser));
  // random choice among the eligible dips, instead of the biggest six-month gain first
  const res = []; for (let i = 0; i < 200; i++) { const r = rng(77 + 7919 * i); for (let q = 0; q < 5; q++) r(); const s = run({ ...live(), pick: a => a.map(x => [r(), x]).sort((p, q) => p[0] - q[0]).map(z => z[1]) }); res.push([s.cagr, s.dd]); }
  const q = (a, z) => [...a].sort((x, y) => x - y)[Math.floor(z * (a.length - 1))]; console.log('random choice among eligible dips, 200 runs: CAGR 5/50/95%', [.05, .5, .95].map(z => (100 * q(res.map(x => x[0]), z)).toFixed(0)).join('/'), 'drop 5/50/95%', [.05, .5, .95].map(z => (100 * q(res.map(x => x[1]), z)).toFixed(0)).join('/'), '| share of random runs above the live rule', (res.filter(x => x[0] > run(live()).cagr).length / 200).toFixed(2));
  // costs
  for (const c of [0, .3, .6, 1, 1.5]) line(`stock cost ${c}% a round trip everywhere`, live({ cost: c }), 30);
  line('four newer countries only from March 2021 (their list is of Feb 2021)', { ...live(), more: y => y < 2021 ? [] : ['kr5', 'tw5', 'th3', 'za1'] });
  line('no four newer countries at all', { ...live(), more: () => [] });
}

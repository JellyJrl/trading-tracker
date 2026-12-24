// Pacing: fewer orders on mild sell-offs, so there is room left when it gets really bad
const { sim, stat, show, coins, gold, dayNo } = require('./plan.js'); const e = dayNo(2026, 11, 21);
const f = s => `${(100 * s.cagr).toFixed(0).padStart(4)}% dd${(100 * s.dd).toFixed(0)} Sh${s.sharpe.toFixed(2)}`; const top = c => c.reduce((m, x) => Math.max(m, x.tb), 0);
const row = (nm, o) => { const g = (a, b, x = {}) => { const r = sim({ from: a, to: b, ...o, ...x }); return f(stat(r.P, r.from)); }; console.log(nm.padEnd(44), 'stocks only', [g(2003, dayNo(2009), { L: [] }), g(2009, dayNo(2015), { L: [] }), g(2015, dayNo(2021), { L: [] }), g(2021, e, { L: [] })].join(' | '), '|| plan 2003-26', g(2003, e), '| 2018-26', g(2018, e)); };
row('live: 5 a day', {});
for (const [a, lim, b] of [[1, 2, 5], [2, 2, 5], [3, 2, 5], [1, 3, 5], [2, 3, 5], [3, 3, 5], [2, 3, 8], [2, 4, 5], [3, 4, 8]]) row(`${a} a day below ${lim}x, ${b} above`, { ordBy: c => top(c) < lim ? a : b });
for (const [k, lim] of [[2, 2], [4, 2], [2, 3], [4, 3], [6, 3], [4, 5]]) row(`keep ${k} places free below ${lim}x`, { keepBy: c => top(c) < lim ? k : 0 });
for (const m of [1, 2, 3, 4, 6, 8]) row(`${m} a day`, { maxOrd: m });

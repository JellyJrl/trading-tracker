// The live plan against the improved one (24 Dec 2026): dips in four more countries on their worst days, plus the 16-market trend basket.
//   MORE=new_markets_orders.txt node improved.js
// Second block: every version 60 times with a random fifth of the setups missing, the fairer way to compare.
const { sim, stat, show, dayNo } = require('./plan.js'), fs = require('fs'); const end = dayNo(2026, 11, 21);
const need = { kr5: 4, tw5: 4, th3: 4, za1: 1.5 }, four = { more: () => Object.keys(need), needBy: need };       // times the normal number of setups before a market is used
const T = new Map(Object.entries(JSON.parse(fs.readFileSync(__dirname + '/leg_tv16.json'))).map(([k, v]) => [+k, v])), trend = { extra: d => T.get(d) || 0 };   // basket sized to move 15% a year
const V = { 'live plan': {}, '+ trend basket': trend, '+ four markets': four, '+ both': { ...four, ...trend } };
for (const from of [2015, 2018, 2021]) for (const [n, o] of Object.entries(V)) show(`${from}-26 ${n}`, sim({ from, ...o }));
const rng = s => () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648, avg = a => a.reduce((p, q) => p + q, 0) / a.length;
const many = (o, from, to, N = 60) => { const c = [], d = []; for (let i = 0; i < N; i++) { const r = rng(1000 + 7919 * i); for (let q = 0; q < 5; q++) r(); const x = sim({ from, to, ...o, pick: a => a.filter(() => r() > .2) }), s = stat(x.P, x.from); c.push(s.cagr); d.push(s.dd); } c.sort((a, b) => a - b); return `${(100 * avg(c)).toFixed(0)}% a year (${(100 * c[5]).toFixed(0)} to ${(100 * c[N - 6]).toFixed(0)}), worst drop ${(100 * avg(d)).toFixed(0)}%`; };
for (const [n, o] of Object.entries(V)) console.log(n.padEnd(16), '| 2015-20', many(o, 2015, dayNo(2021)), '| 2021-26', many(o, 2021, end), '| 2018-26', many(o, 2018, end));

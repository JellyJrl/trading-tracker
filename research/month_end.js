// The live plan with and without the month-end part (25 Dec 2026): bonds held over the last five trading days of each month, and the S&P 500 traded against its lead over bonds.
//   MORE=new_markets_orders.txt node month_end.js
// The daily results come from month_end.py, in swings (one swing = a market's usual daily move). `u` is what one swing is worth in % of the account: 1.25 puts 5% at risk per trade, as the stops sit 4 swings away.
const { sim, stat, show, dayNo } = require('./plan.js'), fs = require('fs'); const end = dayNo(2026, 11, 21), read = n => new Map(Object.entries(JSON.parse(fs.readFileSync(`${__dirname}/${n}.json`))).map(([k, v]) => [+k, v]));
const T = read('leg_tv16'), M = read('basket_margin15'), B = read('month_end_bonds'), S = read('month_end_sp500'), W = read('month_end_days'); let last = 0, at = 0; const m15 = d => { if (d < at) last = 0; at = d; return last = M.get(d) ?? last; };
const need = { kr5: 4, tw5: 4, th3: 4, za1: 1.5 }, live = { more: () => Object.keys(need), needBy: need, extra: d => T.get(d) || 0, marg: m15 };
const plus = (u, part = 'both') => ({ ...live, extra: d => (T.get(d) || 0) + u / 100 * ((part !== 'shares' && B.get(d) || 0) + (part !== 'bonds' && S.get(d) || 0)), marg: d => m15(d) + (W.has(d) ? .15 * u : 0) });
const V = { 'live plan': live, '+ month end at 1%': plus(1), '+ month end at 1.25%': plus(1.25), '   only its bonds': plus(1.25, 'bonds'), '   only its S&P': plus(1.25, 'shares') };
for (const from of [2003, 2018]) for (const [n, o] of Object.entries(V)) show(`${from}-26 ${n}`, sim({ from, ...o }));
const rng = s => () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648, avg = a => a.reduce((p, q) => p + q, 0) / a.length;
const many = (o, from, to, N = 60) => { const c = [], d = []; for (let i = 0; i < N; i++) { const r = rng(1000 + 7919 * i); for (let q = 0; q < 5; q++) r(); const x = sim({ from, to, ...o, pick: a => a.filter(() => r() > .2) }), s = stat(x.P, x.from); c.push(s.cagr); d.push(s.dd); } return `${(100 * avg(c)).toFixed(0)}% a year, worst drop ${(100 * avg(d)).toFixed(0)}%`; };
for (const [n, o] of Object.entries(V)) console.log(n.padEnd(22), '| 2015-20', many(o, 2015, dayNo(2021)), '| 2021-26', many(o, 2021, end), '| 2018-26', many(o, 2018, end));
console.log('works half as well'.padEnd(22), '| live', many({ ...live, k: .5 }, 2018, end), '| + month end', many({ ...plus(1.25), k: .5 }, 2018, end));

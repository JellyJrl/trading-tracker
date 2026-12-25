// Shared base for new ideas: the live plan since 24 Dec 2026 (six stock markets, coins, gold, 16-market basket held as real contracts), margin included
process.env.BK ??= 'basket16.json'; process.env.MORE ??= 'new_markets_orders.txt';
const P = require('./plan.js'), { basket } = require('./combo10.js'), { mk } = require('./world4.js'), { many, f } = require('./robust.js'); const fs = require('fs');
const { sim, stat, show, coins, gold, dayNo } = P, end = dayNo(2026, 11, 21), G = ['kr', 'tw', 'th', 'za'], FINE = { SP500: .02, NASDAQ: .02, NIKKEI: .02 };
const rd = n => { const m = new Map(Object.entries(JSON.parse(fs.readFileSync(__dirname + '/' + n))).map(([k, v]) => [+k, v])); let last = 0, ld = 0; return d => { if (d < ld) last = 0; ld = d; return (last = m.get(d) ?? last); }; };
// a fresh basket whenever the clock jumps back to a new run
const fresh = (t, x = {}) => { let b = null, last = 1e9; return (d, E) => { if (d < last) b = basket({ tgt: t, fine: FINE, ...x }); last = d; return b(d, E); }; };
const M15 = rd('basket_margin15.json');
const plan = ({ coin = .25, au = 1, t = .15, add = null, addM = 0, ...x } = {}) => { const b = t ? fresh(t) : null; return { ...mk(G, 4, { za: 1.5 }), L: [...coins(coin), ...gold(au)], extra: (d, E) => (b ? b(d, E) : 0) + (add ? add(d, E) : 0), marg: d => (t ? M15(d) * t / .15 : 0) + addM, ...x }; };
const row = (nm, o, N = 40) => { const r = [[2015, dayNo(2021)], [2021, end], [2018, end]].map(([a, b]) => many(o, a, b, N)); console.log(nm.padEnd(46), ['2015-20', '2021-26', '2018-26'].map((n, i) => n + ' ' + f(r[i])).join(' | ')); return r; };
module.exports = { ...P, basket, mk, many, f, end, G, FINE, fresh, plan, row, rd };

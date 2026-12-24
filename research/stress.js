const { sim, stat, show, dayNo } = require('./plan.js'), { row, mk } = require('./robust4.js'), { basket } = require('./combo10.js'), { e, FINE } = require('./world3.js');
const fresh = (t, x = {}) => { let b = null, last = 1e9; return (d, E) => { if (d < last) b = basket({ tgt: t, fine: FINE, ...x }); last = d; return b(d, E); }; }; const W = ['kr', 'tw', 'th', 'jp', 'eu'], asia = /^(KRX|TWSE|SET):/, N = 40;
row('both, as tested', { ...mk(W, 4), extra: fresh(.15) }, N);
for (const c of [.6, 1, 1.5]) row(`costs ${c}% a trade in Korea, Taiwan, Thailand`, { ...mk(W, 4), extra: fresh(.15), costBy: (s, x) => asia.test(s) ? c : x }, N);
row('basket costs five times higher', { ...mk(W, 4), extra: fresh(.15, { cost: .05 }) }, N);
row('costs 0.6% on every stock', { ...mk(W, 4), extra: fresh(.15), cost: .6 }, N);
row('plan alone, costs 0.6% on every stock', { cost: .6 }, N);
row('everything half as good', { ...mk(W, 4), extra: fresh(.15), k: .5 }, N); row('plan alone, half as good', { k: .5 }, N);
row('only 3 of 5 evenings (random)', { ...mk(W, 4), extra: fresh(.15) }, 1);

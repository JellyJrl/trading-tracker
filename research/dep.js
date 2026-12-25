const { sim, stat, dayNo, plan, row, show } = require('./base.js'); const nm = process.env.ORDERS || 'orders.txt';
const a = [[2003, dayNo(2015)], [2015, dayNo(2021)], [2021, dayNo(2026, 11, 21)]].map(([f, t]) => { const s = (x => stat(x.P, x.from))(sim({ from: f, to: t, L: [] })); return `${(100 * s.cagr).toFixed(0)}% dd${(100 * s.dd).toFixed(0)} Sh${s.sharpe.toFixed(2)}`; });
console.log(nm.padEnd(22), 'US+UK dips alone 03-14', a[0], '| 15-20', a[1], '| 21-26', a[2]); if (process.argv[2]) row('   whole plan', plan(), 30);

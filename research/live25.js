// The live plan since 25 Dec 2026 with everything in whole contracts: basket and month-end part
const { plan, sim, stat, show, dayNo, many, f, end, rd, row } = require('./base.js'); const fs = require('fs'); const leg = n => { const m = new Map(Object.entries(JSON.parse(fs.readFileSync(`leg_m_${n}.json`))).map(([k, v]) => [+k, v])); return d => m.get(d) || 0; };
const s = leg('s451'), n = leg('zn4'), b = leg('zb4'), win = leg('win'), M15 = rd('basket_margin15.json'), SW = { MES: 528, ZN: 340, ZB: 622 }, MAR = { MES: 1873, ZN: 5297, ZB: 5289 };
const size = $ => { const U = .0125 * $, cap = .05 * $, zb = Math.min(Math.round(U / 2 / SW.ZB), Math.floor(cap / 3 / SW.ZB)), zn = Math.max(0, Math.round((U - zb * SW.ZB) / SW.ZN)); let mes = Math.round(U / SW.MES); while (mes > 0 && cap / (mes * SW.MES) < 3) mes--; return { zb, zn, mes }; };
const month = (E0 = 98418) => { let q = null, last = -99, m = 0; const g = (d, E) => { if (d < last - 40) q = null; const on = win(d); if (on && (!q || d - last > 12)) q = size(E * E0); if (on) last = d; if (!q) return 0; const x = s(d), y = n(d), z = b(d); return x || y || z ? (q.mes * SW.MES * x + q.zn * SW.ZN * y + q.zb * SW.ZB * z) / (E * E0) : 0; }; g.q = () => q; return g; };
const live = (x = {}) => { let mo = month(), prev = 1e9; return plan({ add: (d, E) => { if (d < prev) mo = month(); prev = d; return mo(d, E); }, marg: d => M15(d) + (win(d) ? .19 : 0), ...x }); };
module.exports = { live, size };
if (require.main === module) {
  console.log('sizes at $98K', size(98418), '$250K', size(25e4), '$1M', size(1e6));
  for (const [nm, o] of [['24 Dec plan', plan()], ['live since 25 Dec', live()]]) { const a = show(nm + ' 2018-26', sim({ from: 2018, ...o })), c = show(nm + ' 2003-26', sim({ from: 2003, ...o })); console.log('   typical 12m', a.med, 'best tenth', a.hi, 'worst tenth', a.lo, 'worst', a.worst, 'lost', a.lost, 'doubled', a.dbl, '5x', a.x5, '10x', a.x10, 'time', a.t && a.t.toFixed(2), '| 24y typical', c.med, 'drop', (100 * c.dd).toFixed(0), 'worst year', Math.min(...c.ye)); }
  row('24 Dec plan', plan(), 60); row('live since 25 Dec', live(), 60); row('works half as well: 24 Dec plan', plan({ k: .5 }), 60); row('works half as well: live', live({ k: .5 }), 60);
}

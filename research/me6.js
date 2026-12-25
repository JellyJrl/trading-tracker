const { plan, row, coins, gold, dayNo, sim, show, stat, many, f, end, rd } = require('./base.js'); const fs = require('fs'); const leg = n => { const m = new Map(Object.entries(JSON.parse(fs.readFileSync(`leg_${n}.json`))).map(([k, v]) => [+k, v])); return d => m.get(d) || 0; };
const b = leg('m_b4'), s = leg('m_s451'), b3 = leg('m_b3'), s3 = leg('m_s341'), win = leg('m_win'); const M15 = rd('basket_margin15.json');
const me = (u, x = {}) => plan({ add: d => (b(d) + s(d)) * u / 100, marg: d => M15(d) + (win(d) ? .15 * u : 0), ...x });
if (require.main === module) {
  show('month end alone 1% a swing, 2003-26', sim({ from: 2003, L: [], stocks: false, extra: d => (b(d) + s(d)) / 100 })); show('   2018-26', sim({ from: 2018, L: [], stocks: false, extra: d => (b(d) + s(d)) / 100 }));
  row('live plan', plan(), 60); for (const u of [.5, .75, 1, 1.25, 1.5]) row(`+ month end, ${u}% a swing`, me(u), 60);
  for (const [n, k] of [['works half as well', .5]]) { row('live plan, ' + n, plan({ k }), 40); row('+ month end 1.25%, ' + n, me(1.25, { k }), 40); }
  const g = (u, z) => plan({ add: d => (b(d) + s(d)) * u / 100 * z, marg: d => M15(d) + (win(d) ? .15 * u : 0) }); row('+ month end 1.25%, only this part at half', g(1.25, .5), 40); row('+ month end 1.25%, this part earns nothing', { ...plan(), marg: me(1.25).marg }, 40);
  for (const [nm, o] of [['live plan', plan()], ['+ month end 1%', me(1)], ['+ month end 1.25%', me(1.25)]]) { show(nm + ' 2003-26', sim({ from: 2003, ...o })); show('   2018-26', sim({ from: 2018, ...o })); }
}
module.exports = { me, b, s, win, M15 };

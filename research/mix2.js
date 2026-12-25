const { row, coins, gold, dayNo, sim, show, plan } = require('./base.js'); const { me, b, s, win, M15 } = require('./me6.js');
const mk = ({ u = 1.25, coin = .25, au = 1, t = .15, slots = 8, ord = 5 }) => plan({ coin, au, t, maxPos: slots, maxOrd: ord, add: d => (b(d) + s(d)) * u / 100, marg: d => M15(d) * t / .15 + (win(d) ? .15 * u : 0) });
row('live plan', plan(), 40);
for (const o of [{}, { t: .2 }, { t: .25 }, { coin: .3 }, { coin: .375 }, { coin: .375, t: .2 }, { slots: 10, ord: 6 }, { slots: 12, ord: 8 }, { slots: 12, ord: 8, t: .2 }, { slots: 12, ord: 8, coin: .3, t: .2 }, { slots: 16, ord: 10 }]) row('+ month end ' + JSON.stringify(o).replace(/["{}]/g, ''), mk(o), 40);

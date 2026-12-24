const { dayNo } = require('./plan.js'), { e } = require('./world3.js'), { many, f } = require('./robust.js');
const fixed = { kr: () => 'kr5', tw: () => 'tw5', th: () => 'th3', id: () => 'id3', ca: y => y < 2021 ? 'ca2015' : 'ca2021', jp: y => y < 2021 ? 'jp2015' : 'jp2021', au: y => y < 2017 ? null : y < 2021 ? 'au2017' : 'au2021', eu: y => y < 2021 ? 'eu2015' : 'eu2021', hk: () => 'hk5', il: () => 'il3', sr: () => 'sr5', za: () => 'za5', ss: () => 'ss5', sz: () => 'sz5' };
const all = ['kr5', 'tw5', 'th3', 'id3', 'ca2015', 'ca2021', 'jp2015', 'jp2021', 'au2017', 'au2021', 'eu2015', 'eu2021', 'hk5', 'il3', 'sr5', 'za5', 'ss5', 'sz5'];
const mk = (l, n) => ({ more: y => l.map(k => fixed[k](y)).filter(Boolean), needBy: Object.fromEntries(all.map(s => [s, n])) });
const row = (nm, o, N = 60) => console.log(nm.padEnd(40), '2015-20', f(many(o, 2015, dayNo(2021), N)), '| 2021-26', f(many(o, 2021, e, N)), '| 2018-26', f(many(o, 2018, e, N)));
module.exports = { mk, row, fixed };
if (require.main === module) { row('plan', {}); for (const n of [3, 4, 5]) for (const l of (process.argv[2] || 'kr tw th,kr tw th jp,kr tw th eu,kr tw th jp eu,kr tw th id jp eu ca au').split(',')) row(`+ ${l} from ${n}x`, mk(l.split(' '), n)); }

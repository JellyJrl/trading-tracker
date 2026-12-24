const { sim, stat, show, coins, gold, dayNo } = require('./plan.js'); const fs = require('fs');
const leg = n => new Map(Object.entries(JSON.parse(fs.readFileSync(`leg_${n}.json`))).map(([k, v]) => [+k, v])); const T = leg('p24'), to = dayNo(2024, 2, 28), z = (m, d) => m.get(d) || 0;
for (const from of [2003, 2018]) { for (const k of [0, .5, 1, 1.5, 2, 2.5]) show(`${from}-Mar24 plan + 24 markets at ${20 * k}%`, sim({ from, to, extra: d => k * z(T, d) }));
  for (const [w, k, nd] of [[.375, 1, 1.5], [.375, 1.5, 1.5], [.25, 1, 1.3], [.375, 1.5, 1.3], [.5, 2, 1.3]]) show(`   coins ${w * 100}% each, basket ${20 * k}%, busy ${nd}x`, sim({ from, to, need: nd, L: [...coins(w), ...gold()], extra: d => k * z(T, d) }));
  show('   and India too: coins 37.5%, basket 30%, 1.3x', sim({ from, to, need: 1.3, india: true, L: [...coins(.375), ...gold()], extra: d => 1.5 * z(T, d) })); }

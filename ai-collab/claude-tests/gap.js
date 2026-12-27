// Where does the gap between the shared simulator (198%) and the documented whole-contract run (183%) come from?
process.chdir('/home/claude/research');
const B = require('/home/claude/research/base.js'), { sim, stat, dayNo, end, basket, FINE, rd, mk, many, f, coins, gold } = B, { live } = require('/home/claude/research/live25.js'), fs = require('fs');
const M15 = rd('basket_margin15.json'), T = new Map(Object.entries(JSON.parse(fs.readFileSync('/home/claude/trading-tracker/research/leg_tv16.json'))).map(([k, v]) => [+k, v]));
const jj = n => new Map(Object.entries(JSON.parse(fs.readFileSync('/home/claude/trading-tracker/research/' + n))).map(([k, v]) => [+k, v])), BD = jj('month_end_bonds.json'), SP = jj('month_end_sp500.json'), WD = jj('month_end_days.json');
const G = { ...mk(['kr', 'tw', 'th', 'za'], 4, { za: 1.5 }), L: [...coins(), ...gold()] };
const re = mkb => { let b = null, last = 1e9; return (d, E) => { if (d < last) b = mkb(); last = d; return b(d, E); }; };
const meAny = d => 1.25 / 100 * ((BD.get(d) || 0) + (SP.get(d) || 0)), mar = d => M15(d) + (WD.has(d) ? .1875 : 0);
const liveMonth = live();   // whole-contract basket and month end
const wholeB = re(() => basket({ tgt: .15, fine: FINE })), fixedAny = re(() => basket({ tgt: .15, fine: FINE, whole: false })), wholeSmall = re(() => { const b = basket({ tgt: .15, fine: FINE }); return b; });
const V = {
  'A simulate.py: basket as % of account every day, month end any size': { ...G, extra: d => (T.get(d) || 0) + meAny(d), marg: mar },
  'B basket any size, but size fixed when opened': { ...G, extra: (d, E) => fixedAny(d, E) + meAny(d), marg: mar },
  'C basket whole contracts, fixed when opened': { ...G, extra: (d, E) => wholeB(d, E) + meAny(d), marg: mar },
  'D live25.js: C plus month end in whole contracts': liveMonth };
for (const [n, o] of Object.entries(V)) for (const from of [2018, 2003]) { const s = stat((x => x.P)(sim({ from, ...o })), dayNo(from)); console.log(n.padEnd(70), from, (100 * s.cagr).toFixed(1) + '%', 'dd', (100 * s.dd).toFixed(1), 'med', s.med, 'worst', s.worst, 'x5', s.x5, 'lost', s.lost, 'dbl', s.dbl); }
for (const [n, o] of Object.entries(V)) console.log(n.padEnd(70), 'strict 2018-26', f(many({ from: 2018, ...o }, 2018, end, 60)));

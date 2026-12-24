// Every version run many times with a random fifth of the setups missing, so one lucky or unlucky trade can't decide
const { sim, stat, coins, gold, dayNo } = require('./plan.js'), { basket } = require('./combo10.js'), { S, e, FINE } = require('./world3.js');
const rng = s => () => (s = (s * 1103515245 + 12345) % 2147483648) / 2147483648;
const names = ['kr5', 'tw5', 'ca2015', 'ca2021', 'jp2015', 'jp2021', 'au2017', 'au2021', 'eu2015', 'eu2021'];
const mk = (l, n) => ({ more: y => l.flatMap(k => S[k](y)), needBy: Object.fromEntries(names.map(z => [z, n])) });
const many = (o, from, to, N = 60) => { const c = [], d = [], s = []; for (let i = 0; i < N; i++) { const r = rng(1000 + 7919 * i); for (let q = 0; q < 5; q++) r(); const x = stat(...(z => [z.P, z.from])(sim({ from, to, ...o, pick: a => a.filter(() => r() > .2) }))); c.push(x.cagr); d.push(x.dd); s.push(x.sharpe); } const m = a => a.reduce((p, q) => p + q, 0) / a.length, q = (a, z) => [...a].sort((x, y) => x - y)[Math.floor(z * (a.length - 1))]; return { c: m(c), lo: q(c, .1), hi: q(c, .9), d: m(d), s: m(s) }; };
const f = x => `${(100 * x.c).toFixed(0).padStart(4)}% (${(100 * x.lo).toFixed(0)} to ${(100 * x.hi).toFixed(0)}) drop ${(100 * x.d).toFixed(0)} Sh ${x.s.toFixed(2)}`;
module.exports = { many, f, mk, names };
if (require.main === module) { const b = { extra: null };
  const row = (nm, o) => console.log(nm.padEnd(30), '2015-20', f(many(o, 2015, dayNo(2021))), '| 2021-26', f(many(o, 2021, e)), '| 2018-26', f(many(o, 2018, e)));
  row('plan', {}); for (const [nm, l] of [['kr', ['kr']], ['tw', ['tw']], ['ca', ['ca']], ['jp', ['jp']], ['au', ['au']], ['eu', ['eu']], ['kr tw', ['kr', 'tw']], ['kr tw jp', ['kr', 'tw', 'jp']], ['all six', Object.keys(S)]]) for (const n of nm.length > 2 ? [1.5, 2, 3, 4, 5] : [3, 4]) row(`+ ${nm} from ${n}x`, mk(l, n)); }

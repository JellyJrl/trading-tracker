const A = require('/home/claude/audit/audit1.js'), { reset, rng, live, sim, stat, dayNo, end } = A; reset();
const m = (nm, mkpick, from = 2018, to = end, N = 60) => { const c = [], d = [], n = []; for (let i = 0; i < N; i++) { const r = rng(1000 + 7919 * i); for (let q = 0; q < 5; q++) r(); const x = sim({ from, to, ...live(), pick: mkpick(r) }), s = stat(x.P, x.from); c.push(s.cagr); d.push(s.dd); n.push(x.n); } const a = z => z.reduce((p, q) => p + q, 0) / z.length; console.log(nm.padEnd(60), `${(100 * a(c)).toFixed(0)}% a year, worst drop ${(100 * a(d)).toFixed(0)}%, ${a(n).toFixed(0)} stock trades`); };
m('all trades', r => a => a, 2018, end, 1);
m('stricter test as built: a fifth of the candidates hidden', r => a => a.filter(() => r() > .2));
for (const q of [.1, .2, .4]) m(`${100 * q}% of the fills really missed (order placed, no trade)`, r => a => a.map(x => r() > q ? x : { ...x, F: null }));
// the best fills missed: what if the trades that go best are the ones a slow or thin market does not give you
m('a fifth of the winners missed, no loser missed', r => a => a.map(x => !x.F || x.F[0] <= .3 || r() > .2 ? x : { ...x, F: null }));

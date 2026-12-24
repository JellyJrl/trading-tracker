// The plan with the 24-market basket held as real contracts: sized when a position opens, left alone until the signal ends
const { sim, stat, show, coins, gold, dayNo } = require('./plan.js'); const fs = require('fs'); const B = JSON.parse(fs.readFileSync(__dirname + '/' + (process.env.BK || 'basket24.json')));
const DAY = new Map(B.days.map(x => [x[0], x]));
// tgt: yearly movement aimed for; E0: starting dollars; whole: whole contracts only; frac: smallest slice per market (for funds or CFDs)
const basket = ({ tgt = .1, E0 = 98418, whole = true, now = true, fine = {}, use = null, cost = .01, delay = 0, slip = 0 } = {}) => {
  const k = B.cols.length, q = new Array(k).fill(0), st = { n: 0, held: 0, days: 0, missed: 0, wantN: 0 }; let prev = null;
  // "now": pretend one contract always moved as many dollars as it does today, so rounding is as hard as it is now
  const f = (d, E) => { const x = DAY.get(d); if (!x) return 0; const [, pv, s, S, dp, w] = x, $ = E * E0; let pnl = 0;
    for (let i = 0; i < k; i++) { if (q[i]) pnl += q[i] * dp[i]; }
    for (let i = 0; i < k; i++) { const c = B.cols[i]; if (use && !use.includes(c)) continue; if (Math.sign(q[i]) === s[i] && s[i]) continue; let want = 0; if (s[i]) st.wantN++;
      if (s[i] && S[i] > 0) { const risk = Math.min(tgt / 16 / pv, 60) * w[i] * $; const one = now ? B.mult[i] * B.last_sd[i] / S[i] : B.mult[i]; const u = one * (fine[c] || 1); const lots = risk / (S[i] * u); want = s[i] * (whole ? Math.round(lots) : lots) * u; if (whole && !want) st.missed++; }
      if (want !== q[i]) { pnl -= Math.abs(want - q[i]) * S[i] * cost; st.n++; q[i] = want; } }
    st.days++; st.held += q.filter(z => z).length; return pnl / $; };
  f.st = st; return f; };
module.exports = { basket, B, DAY };
if (require.main === module) {
  const FINE = { SP500: .02, NASDAQ: .02, DAX: .02, NIKKEI: .02 };
  for (const from of [2003, 2018, 2024]) { show(`${from}-26 plan alone`, sim({ from }));
    for (const tgt of [.1, .2]) for (const [nm, o] of [['any size', { whole: false }], ['whole contracts', {}], ['whole, funds for indexes', { fine: FINE }]]) { const x = basket({ tgt, ...o }); show(`  +basket ${tgt * 100}% ${nm}`, sim({ from, extra: x })); if (from !== 2003 && o.whole !== false) console.log('      ', x.st.n / (2027 - from) | 0, 'orders a year,', (x.st.held / x.st.days).toFixed(1), 'positions on average,', (100 * x.st.missed / x.st.wantN).toFixed(0) + '% of signal days unfilled for size'); } }
}

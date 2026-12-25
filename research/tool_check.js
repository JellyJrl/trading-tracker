// Runs the live evening tool on every evening of 2003 to 2026 and compares it with the backtest
global.window = global; require('../tools/scan.js'); const fs = require('fs'), X = JSON.parse(fs.readFileSync('tool_px.json')), R = JSON.parse(fs.readFileSync('tool_ref.json'));
const T0 = Date.UTC(2001, 0, 1), iso = d => new Date(T0 + d * 864e5).toISOString().slice(0, 10), n = R.day.length, u = scanShut, ep = T0 / 864e5; scanMe.from = '2003-01-01';
const key = { ES: 'CME_MINI:ES1!', ZN: 'CBOT:ZN1!', ZB: 'CBOT:ZB1!' }; let bad = 0, seen = 0, worst = 0; const P = { sp: 0, zn: 0, zb: 0 }, E = {}, yr = {}, C = []; let evenings = 0, days = {};
const res = { sp: [], bo: [] }; let diffW = [];
for (let i = 250; i < n - 1; i++) {
  const H = new Map(Object.entries(key).map(([k, s]) => [s, { days: X[k].days.slice(Math.max(0, i - 1100), i), px: X[k].px.slice(Math.max(0, i - 1100), i), now: X[k].px[i], con: k + 'H2027', tick: k === 'ES' ? .25 : k === 'ZN' ? 1 / 64 : 1 / 32 }]));
  const today = iso(R.day[i]); if (u(ep + R.day[i])) { /* New York is shut: positions stay as they are */ } else {
    // skip the heavy sums when the month still has more than five days to go
    let left = 0; for (let d = ep + R.day[i] + 1; iso(d - ep).slice(0, 7) === today.slice(0, 7); d++) if (!u(d)) left++;
    if (left > 5 || left === 0) { P.sp = P.zn = P.zb = 0; } else { const c = scanMeCalc(H, today); evenings++; if (c.left.length !== left) throw 'days'; const g = R.gap[i]; seen++; const dg = Math.abs(c.gap - g); worst = Math.max(worst, dg); if (dg > .02) { bad++; if (diffW.length < 6) diffW.push([today, c.gap.toFixed(2), g]); }
      if (P.sp !== c.sp) { P.sp = c.sp; E.sp = [X.ES.px[i], c.S.sd]; } if (P.zn !== c.bonds) { P.zn = P.zb = c.bonds; E.zn = [X.ZN.px[i], c.N.sd]; E.zb = [X.ZB.px[i], c.B.sd]; } }
  }
  const y = iso(R.day[i + 1]).slice(0, 7), mv = (k, e, p) => p ? p * (X[k].px[i + 1] - X[k].px[i]) / e[0] / e[1] : 0; const m = yr[y] ??= { s: 0, b: 0 }; m.s += mv('ES', E.sp, P.sp); m.b += (mv('ZN', E.zn, P.zn) + mv('ZB', E.zb, P.zb)) / 2;
}
console.log('evenings inside the window', evenings, '| lead differs from the backtest by more than 0.02 on', bad, 'of', seen, '| biggest difference', worst.toFixed(3), JSON.stringify(diffW));
const st = (f, a, b) => { const v = Object.entries(yr).filter(([k]) => +k.slice(0, 4) >= a && +k.slice(0, 4) <= b).map(([, m]) => f(m)), M = v.reduce((p, q) => p + q, 0) / v.length, S = Math.sqrt(v.reduce((p, q) => p + (q - M) ** 2, 0) / (v.length - 1)); return `${(M * 12).toFixed(1)} Sh${(M / S * Math.sqrt(12)).toFixed(2)}`; };
for (const [nm, f] of [['bonds', m => m.b], ['S&P', m => m.s], ['both', m => m.b + m.s]]) console.log(nm.padEnd(6), [[2003, 2010], [2011, 2017], [2018, 2026], [2003, 2026]].map(([a, b]) => st(f, a, b)).join(' | '));

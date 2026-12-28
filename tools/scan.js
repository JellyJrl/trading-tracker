// The evening scan. Run inside the TradingView tab (Claude layout) with the "Claude dip scanner" settings window open.
// Load it with the three lines in the README (they fetch this file and run it), then use one call at a time (each has to stay under 40 seconds):
//   await scanLists()        today's members of the six stock markets, plus exchange rates
//   scanRun('US')            then 'GB', 'KR', 'TW', 'TH', 'ZA', one at a time. Poll scanShow('US') until done is true
//   scanTrends()             Bitcoin and Ether against their 50-day averages, gold against its 200-day average
//   scanOrders(98417.99)     the stock order tickets for tonight. scanOrders(98417.99, { risk: 0.025, max: 12 }) changes the risk or lists more
//   await scanFutures()      four years of prices for the 16 basket markets
//   scanBasket(98417.99)     what the basket should hold now, with sizes and stops for positions opened tonight. Never more than 5% at risk on one
//   scanMonth(98417.99, {})  the month-end trades: what to open or close tonight. It uses the prices from scanFutures
window.zz = ms => new Promise(r => setTimeout(r, ms));
// need: how many times the normal number of setups a market must have. min: smallest daily turnover in dollars. per: price units in one unit of the currency (pence, cents)
window.scanMk = {
  US: { name: 'US', need: 1.5, min: 1e7, cur: 'USD', per: 1, unit: '$', tz: 'America/New_York', close: '16:00', wait: 5 },
  GB: { name: 'UK', need: 1.5, val: 8, cur: 'GBP', per: 100, unit: 'p', tz: 'Europe/London', close: '16:30', wait: 5 },
  KR: { name: 'South Korea', need: 4, min: 5e6, cur: 'KRW', per: 1, unit: 'KRW', tz: 'Asia/Seoul', close: '15:30', wait: 30, api: 'korea', ok: x => (x.d[1] || []).some(i => i.proname === 'KRX:KOSPI'), steps: [[2e3, 1], [5e3, 5], [2e4, 10], [5e4, 50], [2e5, 100], [5e5, 500], [1e12, 1000]] },
  TW: { name: 'Taiwan', need: 4, min: 5e6, cur: 'TWD', per: 1, unit: 'TWD', tz: 'Asia/Taipei', close: '13:30', wait: 30, api: 'taiwan', ok: x => x.s.startsWith('TWSE:'), steps: [[10, .01], [50, .05], [100, .1], [500, .5], [1e3, 1], [1e12, 5]] },
  TH: { name: 'Thailand', need: 4, min: 3e6, cur: 'THB', per: 1, unit: 'THB', tz: 'Asia/Bangkok', close: '16:40', wait: 30, api: 'thailand', ok: x => x.s.startsWith('SET:'), steps: [[2, .01], [5, .02], [10, .05], [25, .1], [100, .25], [200, .5], [400, 1], [1e12, 2]] },
  ZA: { name: 'South Africa', need: 1.5, min: 1e6, cur: 'ZAR', per: 100, unit: 'ZAc', tz: 'Africa/Johannesburg', close: '17:00', wait: 30, api: 'rsa', ok: x => x.s.startsWith('JSE:'), steps: [[1e12, 1]] },
};
window.scanUsd = m => (scanFx[scanMk[m].cur] || NaN) / scanMk[m].per;                                             // dollars in one price unit
window.scanTick = (m, v, how) => { const S = scanMk[m].steps; if (!S) return +v.toFixed(2); const t = S.find(x => v < x[0])[1], k = v / t; return +((how === 'down' ? Math.floor(k + 1e-9) : Math.round(k)) * t).toFixed(2); };
// only the boxes in the scanner's own settings window, never the order panel's price and share boxes
window.scanIns = () => [...document.querySelectorAll('[data-name="indicator-properties-dialog"] input')].filter(i => i.type !== 'checkbox' && i.offsetParent !== null);
window.scanPut = (inp, v) => { const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; inp.focus(); set.call(inp, String(v)); inp.dispatchEvent(new Event('input', { bubbles: true })); inp.dispatchEvent(new Event('change', { bubbles: true })); inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', keyCode: 13, bubbles: true })); inp.blur(); };
// Pine logs vanish about a second after they appear, so record them the moment they are drawn. The pane only draws what fits, so make it very tall
if (typeof document !== 'undefined') {
  if (!document.getElementById('scan-css')) { const c = document.createElement('style'); c.id = 'scan-css'; c.textContent = '.container-dMzbDjnK{min-height:90000px!important;flex:none!important}'; document.head.append(c); }
  window.scanCap = new Map(); if (window.scanObs) window.scanObs.disconnect();
  window.scanObs = new MutationObserver(ms => { for (const m of ms) for (const n of m.addedNodes) { if (n.nodeType !== 1) continue; const L = n.matches('span[class^="msg-"]') ? [n] : [...n.querySelectorAll('span[class^="msg-"]')]; for (const e of L) window.scanCap.set(e.textContent.replace(/^\[[^\]]*\]:\s*/, ''), 1); } });
  window.scanObs.observe(document.body, { childList: true, subtree: true });
}
window.tvScan = async (market, body) => { const r = await fetch(`https://scanner.tradingview.com/${market}/scan`, { method: 'POST', credentials: 'include', headers: { 'Content-Type': 'text/plain;charset=UTF-8' }, body: JSON.stringify(body) }); return (await r.json()).data || []; };
window.scanLists = async () => {
  const wiki = async t => { const j = await (await fetch('https://en.wikipedia.org/w/api.php?action=query&prop=revisions&titles=' + encodeURIComponent(t) + '&rvprop=content&rvslots=main&redirects=1&format=json&formatversion=2&origin=*')).json(); return j.query.pages[0].revisions[0].slots.main.content; };
  const part = (c, from, to) => { const a = c.search(from); const b = c.slice(a + 5).search(to); return c.slice(a, b < 0 ? c.length : a + 5 + b); };
  const us = s => [...s.matchAll(/\{\{\s*(?:nyse|nasdaq|nyse american|bats|cboe)[^|}]*\|\s*([A-Za-z][A-Za-z.\-]{0,6})\s*(?:\||\}\})/gi)].map(m => m[1].toUpperCase().replace('-', '.'));
  const uk = s => s.split('\n|-').map(r => { const c = r.replace(/^\s*\|/, '').split(/\|\||\n\|/).map(z => z.trim()); return /\[\[/.test(c[0] || '') && /^[A-Z0-9][A-Z0-9.]{0,4}$/.test(c[1] || '') ? c[1].replace(/\.$/, '') : null; }).filter(Boolean).map(t => 'LSE:' + (t.length === 2 ? t + '.' : t));
  const cur = ['GBP', 'KRW', 'TWD', 'THB', 'ZAR'], [a, b, c, d, e, fx] = await Promise.all([...['List of S&P 500 companies', 'List of S&P 400 companies', 'List of S&P 600 companies', 'FTSE 100 Index', 'FTSE 250 Index'].map(wiki), tvScan('forex', { symbols: { tickers: cur.map(x => `FX_IDC:${x}USD`) }, columns: ['close'] })]);
  window.scanFx = { USD: 1, ...Object.fromEntries(fx.map(x => [x.s.slice(7, 10), x.d[0]])) };
  const comp = /==+[^=\n]*component stocks[^=\n]*==+/i, cons = /==+\s*Constituents[^\n]*==+/i, next = /\n==[^=]/;
  window.scanMembers = { US: [...new Set([a, b, c].flatMap(x => us(part(x, comp, next))))], GB: [...new Set([d, e].flatMap(x => uk(part(x, cons, next))))] };
  // the other four: every company on the main board that lately traded at least a third of the smallest turnover the plan accepts
  await Promise.all(Object.entries(scanMk).filter(([, k]) => k.api).map(async ([m, k]) => { const L = await tvScan(k.api, { columns: ['name', 'indexes', 'AvgValue.Traded_30d'], filter: [{ left: 'type', operation: 'in_range', right: ['stock', 'dr'] }, { left: 'is_primary', operation: 'equal', right: true }], options: { lang: 'en' }, markets: [k.api], range: [0, 3000], sort: { sortBy: 'AvgValue.Traded_30d', sortOrder: 'desc' } }); scanMembers[m] = L.filter(x => k.ok(x) && x.d[2] * scanUsd(m) >= k.min * .3 && !/[,|:~;]/.test(x.s.split(':')[1])).map(x => x.s); }));
  return { ...Object.fromEntries(Object.entries(scanMembers).map(([k, v]) => [k, v.length])), rates: scanFx };
};
window.scanOne = async (syms, ctry) => {
  const I = scanIns(); if (I.length < 8) return { err: 'settings dialog is not open' };
  if (I[1].value !== ctry) { scanPut(I[1], ctry); scanPut(scanIns()[5], (scanMk[ctry].val || Math.log10(scanMk[ctry].min / scanUsd(ctry))).toFixed(2)); await zz(900); }
  scanCap.clear(); scanPut(scanIns()[0], syms.join(',')); let t = Date.now(), tries = 0; const f = syms[0] + '|';
  while (tries < 6) { await zz(150); const K = [...scanCap.keys()]; const e = K.find(x => x.startsWith('END|' + f)), b = K.find(x => x.startsWith('B|' + f)), s = K.find(x => x.startsWith('S|' + f));
    const c = K.find(x => x.startsWith('C|')); if (c) window.scanC = c;
    if (e && b && s) return { e: e.split('|'), b: b.split('|')[2].split(',').map(Number), s: s.slice(2 + f.length) };
    if (Date.now() - t > 9000) { tries++; const c = scanIns()[7]; scanPut(c, c.value === '5' ? '6' : '5'); t = Date.now(); } }
  return { err: 'no answer' };
};
window.scanRes = {};
window.scanRun = async ctry => {
  const L = scanMembers[ctry]; const r = scanRes[ctry] = { prog: 0, of: L.length, valid: 0, days: Array(245).fill(0), sig: [], err: [], day: '' };
  for (let k = 0; k < L.length; k += 36) { const x = await scanOne(L.slice(k, k + 36), ctry); if (x.err) { r.err.push(k + ' ' + x.err); if (/dialog/.test(x.err)) break; } else { r.valid += +x.e[2]; if (x.e[4] > r.day && /^\d{8}$/.test(x.e[4])) r.day = x.e[4]; x.b.forEach((v, i) => r.days[i] += v); for (const t of x.s.split(';').filter(Boolean)) { const p = t.split(':'); const o = p.length === 9 ? 1 : 0; r.sig.push({ sym: o ? p[0] + ':' + p[1] : p[0], mkt: ctry, close: +p[1 + o], atr: +p[2 + o], rsi: +p[3 + o], mom: +p[4 + o], day: p[6 + o], now: +p[7 + o] }); } } r.prog = Math.min(k + 36, L.length); await zz(120); }
  const past = r.days.slice(1).sort((a, b) => a - b); r.normal = Math.max(1, past[Math.floor(past.length / 2)]); r.breadth = +(r.days[0] / r.normal).toFixed(2); r.done = true;
};
// the day most setups are from: one odd symbol or a suspended stock must not decide it
window.scanDay = r => { const n = {}; r.sig.forEach(x => n[x.day] = (n[x.day] || 0) + 1); return Object.keys(n).sort((a, b) => n[b] - n[a])[0] || r.day; };
window.scanShow = c => { const r = scanRes[c]; return { done: !!r.done, prog: r.prog + '/' + r.of, valid: r.valid, setups: r.days[0], normal: r.normal, breadth: r.breadth, needs: scanMk[c].need, decision: !r.done ? 'running' : r.breadth >= scanMk[c].need ? 'ORDERS' : 'no new orders', day: scanDay(r), last10: r.days.slice(0, 10).join(','), err: r.err }; };
window.scanTrends = () => { const c = window.scanC; if (!c) return 'run a stock scan first'; const v = c.split('|').slice(1).map(Number); return [['Bitcoin', 50], ['Ether', 50], ['Gold', 200]].map(([n, len], i) => { const [cl, av, now] = v.slice(i * 3, i * 3 + 3); return `${n} is at ${now}, ${len}-day average ${av}: ${now > av ? 'ON - hold a position' : 'off - no position'} (${(100 * (now / av - 1)).toFixed(1)}%). Last daily close ${cl}`; }); };
// when an order for the session after `day` should expire, in UK time: a few minutes after that market's close (more where prices are delayed). It skips weekends but not holidays
window.scanUntil = (m, day) => { const k = scanMk[m], [h, i] = k.close.split(':').map(Number), at = (t, tz) => Object.fromEntries(new Intl.DateTimeFormat('en-GB', { timeZone: tz, year: 'numeric', month: '2-digit', day: '2-digit', hour: '2-digit', minute: '2-digit', hourCycle: 'h23' }).formatToParts(t).map(x => [x.type, x.value])); let d = Date.UTC(+day.slice(0, 4), +day.slice(4, 6) - 1, +day.slice(6, 8)); do d += 864e5; while ([0, 6].includes(new Date(d).getUTCDay())); const want = d + (h * 60 + i + k.wait) * 6e4; let t = want; for (let n = 0; n < 2; n++) { const p = at(t, k.tz); t += want - Date.UTC(+p.year, +p.month - 1, +p.day, +p.hour, +p.minute); } const p = at(t, 'Europe/London'); return `${p.year}-${p.month}-${p.day} ${p.hour}:${p.minute} UK`; };
// the 5 strongest stocks from the markets that sold off enough; 5% of the account at risk on each
window.scanOrders = (equity, { risk = 0.05, max = 5 } = {}) => Object.entries(scanRes).filter(([m, r]) => r.done && r.breadth >= scanMk[m].need).flatMap(([, r]) => r.sig.filter(x => x.day === scanDay(r))).filter(x => x.mom >= 20).sort((a, b) => b.mom - a.mom).slice(0, max).map(x => { const m = x.mkt, k = scanMk[m], fx = scanUsd(m), lim = scanTick(m, x.close - x.atr, 'down'), tp = scanTick(m, lim + x.atr), sl = scanTick(m, lim - 3 * x.atr, 'down'), sh = Math.floor(equity * risk / ((lim - sl) * fx)); return `${x.sym} (${k.name}, ${k.unit}): buy limit ${lim}, target ${tp}, stop ${sl}, ${sh} shares (value $${Math.round(sh * lim * fx)}, risk $${Math.round(sh * (lim - sl) * fx)}), good till ${scanUntil(m, x.day)} | up ${x.mom}% in 6m, ATR ${(100 * x.atr / x.close).toFixed(1)}%, now ${x.now}`; });

// ---- The trend basket: 16 markets, 200-day highs and lows ----
// name, symbol the signal comes from, group, symbol to trade, dollars per 1.0 of its price, smallest step, sized on its own swings
window.scanBk = [
  ['S&P 500', 'CME_MINI:ES1!', 'Indexes', 'OANDA:SPX500USD', 1, .1], ['Nasdaq 100', 'CME_MINI:NQ1!', 'Indexes', 'OANDA:NAS100USD', 1, .1], ['Nikkei', 'CME:NKD1!', 'Indexes', 'OANDA:JP225USD', 1, .1],
  ['US 2-year bond', 'CBOT:ZT1!', 'Bonds', 'CBOT:ZT1!', 2000, 1], ['US 10-year bond', 'CBOT:ZN1!', 'Bonds', 'CBOT:MTN1!', 100, 1, true], ['US 30-year bond', 'CBOT:ZB1!', 'Bonds', 'CBOT:MWN1!', 100, 1, true],
  ['Euro', 'CME:6E1!', 'Currencies', 'CME_MINI:M6E1!', 12500, 1], ['Yen', 'CME:6J1!', 'Currencies', 'CME_MINI:MJY1!', 1250000, 1], ['Australian dollar', 'CME:6A1!', 'Currencies', 'CME_MINI:M6A1!', 10000, 1], ['Mexican peso', 'CME:6M1!', 'Currencies', 'CME:6M1!', 500000, 1],
  ['Gold', 'COMEX:GC1!', 'Metals', 'COMEX:1OZ1!', 1, 1], ['Copper', 'COMEX:HG1!', 'Metals', 'COMEX_MINI:MHG1!', 2500, 1],
  ['Crude oil', 'NYMEX:CL1!', 'Energy', 'NYMEX:MCL1!', 100, 1], ['Natural gas', 'NYMEX:NG1!', 'Energy', 'NYMEX:MNG1!', 1000, 1],
  ['Corn', 'CBOT:ZC1!', 'Crops', 'CBOT_MINI:MZC1!', 5, 1], ['Soybeans', 'CBOT:ZS1!', 'Crops', 'CBOT_MINI:MZS1!', 5, 1]];
window.scanRead = text => { const H = new Map(); for (const p of text.split('~').filter(Boolean)) { const f = p.split('|'); if (f[1] === 'none') continue; let d = +f[1], v = +f[3]; const tick = +f[2], days = [d], px = [v]; for (const t of (f[6] || '').split(',')) { if (!t) continue; const g = t[0] === '+' && t.includes(':') ? t.slice(1).split(':') : [1, t]; d += +g[0]; v += +g[1] * tick; days.push(d); px.push(v); } H.set(f[0], { days, px, now: +f[4], con: f[5], tick }); } return H; };
window.scanFutures = async () => {
  const syms = [...new Set(scanBk.flatMap(b => [b[1], b[3]]))], f = syms[0] + '|', I = scanIns(); if (I.length < 8) return 'settings dialog is not open';
  scanCap.clear(); if (I[1].value !== 'FUT') { scanPut(I[1], 'FUT'); await zz(600); } scanPut(scanIns()[0], syms.join(',')); let t = Date.now(); const t0 = t;
  while (Date.now() - t0 < 34000) { await zz(200); const K = [...scanCap.keys()], e = K.find(x => x.startsWith('FUT|' + f)); if (e) { const n = +e.split('|')[2], P = []; for (const x of K) if (x.startsWith('T|' + f)) { const j = x.indexOf('|', 2 + f.length); P[+x.slice(2 + f.length, j)] = x.slice(j + 1); } if (P.filter(x => x !== undefined).length >= n) { window.scanHist = scanRead(P.join('')); return { markets: scanHist.size, of: syms.length, missing: syms.filter(s => !scanHist.has(s)), lastDay: new Date(Date.UTC(2001, 0, 1) + Math.max(...[...scanHist.values()].map(h => h.days.at(-1))) * 864e5).toISOString().slice(0, 10) }; } }
    if (Date.now() - t > 11000) { const c = scanIns()[7]; scanPut(c, c.value === '5' ? '6' : '5'); t = Date.now(); } }
  return 'no answer, try again';
};
// The same sums as research/tvbook.py: position from 200-day closing highs and lows, swings as a 35-day average, whole basket scaled to move `tgt` a year
window.scanCalc = (H, tgt = .15) => {
  const S = scanBk.map(b => H.get(b[1])), lo = Math.min(...S.map(h => h.days[0])), hi = Math.max(...S.map(h => h.days.at(-1))), cal = []; for (let d = lo; d <= hi; d++) if (d % 7 < 5) cal.push(d);
  const fill = h => { const at = new Map(h.days.map((d, i) => [d, h.px[i]])); let v = NaN, gap = 0; return cal.map(d => { if (at.has(d)) { v = at.get(d); gap = 0; } else if (++gap > 5) v = NaN; return v; }); };
  const swing = P => { const a = 2 / 36; let W = 0, W2 = 0, M = 0, Q = 0, n = 0; return P.map((p, i) => { const x = i ? p - P[i - 1] : NaN; W *= 1 - a; W2 *= (1 - a) ** 2; M *= 1 - a; Q *= 1 - a; if (x === x) { W++; W2++; M += x; Q += x * x; n++; } if (n < 20) return NaN; const m = M / W; return Math.sqrt(Math.max(0, Q / W - m * m) * W * W / (W * W - W2)); }); };
  const grp = {}; for (const b of scanBk) grp[b[2]] = (grp[b[2]] || 0) + 1; const wt = scanBk.map(b => 1 / Object.keys(grp).length / grp[b[2]]), base = cal.map(() => 0);
  const out = scanBk.map((b, k) => { const P = fill(S[k]), sd = swing(P), pos = []; let s = 0, since = 0, hh = NaN, ll = NaN; for (let i = 0; i < P.length; i++) { if (i >= 199) { const w = P.slice(i - 199, i + 1); hh = Math.max(...w); ll = Math.min(...w); } const p = P[i], mid = (hh + ll) / 2; let q = s; if (p !== p) q = 0; else if (hh === hh) q = p >= hh ? 1 : p <= ll ? -1 : s > 0 && p < mid ? 0 : s < 0 && p > mid ? 0 : s; if (q !== s) since = i; s = q; pos.push(s); if (i && pos[i - 1]) { const z = (p - P[i - 1]) / sd[i - 1]; if (z === z) base[i] += pos[i - 1] * wt[k] * Math.max(-12, Math.min(12, z)); } }
    const own = b[6] ? swing(fill(H.get(b[3]))).filter(x => x === x).at(-1) : sd.at(-1), t = H.get(b[3]); return { name: b[0], sym: b[3], con: t.con, side: s, since: cal[since], close: P.at(-1), high: hh, low: ll, mid: (hh + ll) / 2, sd: sd.at(-1), own, mult: b[4], step: b[5], w: wt[k], now: t.now, tick: t.tick || 1e-9 }; });
  const B = base.slice(-250), m = B.reduce((a, b) => a + b, 0) / B.length, pv = Math.sqrt(B.reduce((a, b) => a + (b - m) ** 2, 0) / (B.length - 1)); return { out, pv, lev: tgt / 16 / pv, day: cal.at(-1) };
};
// bond prices the way the order ticket wants them: 102.7890625 is 102'25'2 (32nds, then the first decimal of a 32nd)
window.scanPx = (x, v) => { const c = x.sym.split(':')[1]; if (!/^(ZT|ZN|ZB|MTN|MWN)/.test(c)) return String(v); const w = Math.floor(v + 1e-9), r = (v - w) * 32 + 1e-7, n = Math.floor(r); return `${w}'${String(n).padStart(2, '0')}` + (c.startsWith('ZB') ? '' : `'${Math.floor((r - n) * 10)}`); };
window.scanBasket = (equity, tgt = .15) => {
  const c = scanCalc(scanHist, tgt), dt = d => new Date(Date.UTC(2001, 0, 1) + d * 864e5).toISOString().slice(0, 10), pr = v => +v.toPrecision(6); window.scanBkOut = c;
  return [`closes up to ${dt(c.day)}, multiplier ${c.lev.toFixed(4)}`, ...c.out.map(x => { if (!x.side) return `${x.name}: nothing. Buys at a daily close of ${pr(x.high)} or more, sells short at ${pr(x.low)} or less`; const far = Math.max(0, x.side * (x.close - x.mid) / x.sd) + 2, stop = +(Math.round((x.now - x.side * far * x.own) / x.tick) * x.tick).toFixed(8), one = Math.abs(x.now - stop) * x.mult, full = Math.round(c.lev * x.w * equity / x.own / x.mult / x.step), most = Math.floor(.05 * equity / one / x.step + 1e-9), lots = Math.min(full, most) * x.step, risk = one * lots; Object.assign(x, { lots: +lots.toFixed(2), most: +(most * x.step).toFixed(2), stop, risk }); return `${x.name}: ${x.side > 0 ? 'LONG' : 'SHORT'} since ${dt(x.since)}. ${x.side > 0 ? 'Buy' : 'Sell'} ${+lots.toFixed(2)} ${x.sym}${x.con ? ' (' + x.con + ')' : ''} at about ${pr(x.now)}, stop ${scanPx(x, stop)}, risk $${Math.round(risk)} (${(100 * risk / equity).toFixed(1)}%${full > most ? ', size cut to stay within 5%' : ''}). Leave at a daily close ${x.side > 0 ? 'below' : 'above'} ${pr(x.mid)} (${x.sym.split(':')[1] === scanBk.find(b => b[0] === x.name)[1].split(':')[1] ? 'same symbol' : 'price of ' + scanBk.find(b => b[0] === x.name)[1]})`; })];
};
// what to do with the basket tonight: paste the open futures positions as { 'ZTH2027': -1, 'MTNH2027': -4 } (minus = short). It ignores the month-end contracts MES, ZN and ZB
window.scanDo = held => { const root = c => c.replace(/[FGHJKMNQUVXZ]20\d\d$/, ''), H = Object.entries(held).map(([c, q]) => ({ c, q, root: root(c.split(':').pop()) })), out = []; for (const x of scanBkOut.out) { const r = x.sym.split(':')[1].replace(/1!$/, ''), h = H.find(z => z.root === r); if (h) h.seen = true; const have = h ? Math.sign(h.q) : 0; if (have && have !== x.side) out.push(`${x.name}: CLOSE ${h.c} (${h.q})`); if (x.side && have !== x.side) out.push(x.lots ? `${x.name}: OPEN ${x.side > 0 ? 'buy' : 'sell'} ${x.lots} ${x.sym.split(':')[0]}:${x.con || x.sym.split(':')[1]}, stop ${scanPx(x, x.stop)}` : `${x.name}: signal, but too small for one contract. Skip it`); if (have && have === x.side && x.con && x.con !== h.c.split(':').pop()) { const n = Math.abs(h.q), k = Math.min(n, x.most), to = `${x.sym.split(':')[0]}:${x.con}`; out.push(k >= n ? `${x.name}: ROLL ${h.c} (${h.q}) into ${to}, same number, stop ${scanPx(x, x.stop)}` : k > 0 ? `${x.name}: ROLL ${h.c} (${h.q}) into ${to}, but only ${k} of the ${n}, so the new stop risks no more than 5%. Stop ${scanPx(x, x.stop)}` : `${x.name}: CLOSE ${h.c} (${h.q}) and don't roll it: one contract would risk more than 5% at the new stop`); } } for (const h of H) if (!h.seen && !/^(MES|ZN|ZB)$/.test(h.root)) out.push(`${h.c}: not a basket market, check it`); return out.length ? out : ['basket: nothing to do']; };
// ---- The month-end part: bonds over the last five trading days of the month, and the S&P 500 against its lead over bonds ----
// New York holidays, worked out by rule. `d` counts days since 1 Jan 1970
window.scanShut = d => {
  const w = x => (x + 4) % 7, y = new Date(d * 864e5).getUTCFullYear(), D = (m, n) => Date.UTC(y, m - 1, n) / 864e5, nth = (m, k, n) => { const a = D(m, 1); return a + (k - w(a) + 7) % 7 + 7 * (n - 1); }, last = (m, k) => { const z = D(m + 1, 0); return z - (w(z) - k + 7) % 7; }, near = x => w(x) === 6 ? x - 1 : w(x) === 0 ? x + 1 : x;
  const a = y % 19, b = Math.floor(y / 100), c = y % 100, h = (19 * a + b - (b >> 2) - Math.floor((b - Math.floor((b + 8) / 25) + 1) / 3) + 15) % 30, l = (32 + 2 * (b % 4) + 2 * (c >> 2) - h - c % 4) % 7, n = h + l - 7 * Math.floor((a + 11 * h + 22 * l) / 451) + 114, easter = D(Math.floor(n / 31), n % 31 + 1);
  return w(d) === 0 || w(d) === 6 || [w(D(1, 1)) === 6 ? -1 : near(D(1, 1)), nth(1, 1, 3), nth(2, 1, 3), easter - 2, last(5, 1), near(D(6, 19)), near(D(7, 4)), nth(9, 1, 1), nth(11, 4, 4), near(D(12, 25))].includes(d);
};
window.scanMe = { S: 'CME_MINI:ES1!', N: 'CBOT:ZN1!', B: 'CBOT:ZB1!', from: '2026-12-28' };   // first evening it may trade
// everything the rule needs, as known on the evening of `today` ('2026-12-28'): closes of finished days plus the price now
window.scanMeCalc = (H, today) => {
  const E0 = Date.UTC(2001, 0, 1) / 864e5, t = Date.parse(today + 'T00:00:00Z') / 864e5, mon = d => new Date(d * 864e5).toISOString().slice(0, 7), left = []; for (let d = t + 1; mon(d) === mon(t); d++) if (!scanShut(d)) left.push(d);
  const one = k => { const h = H.get(k), P = [...h.px], D = h.days.map(d => d + E0); if (t > D.at(-1) && !scanShut(t)) { P.push(h.now); D.push(t); } const a = 2 / 61; let W = 0, W2 = 0, M = 0, Q = 0, sd = NaN, lead = 0; for (let i = 1; i < P.length; i++) { const r = P[i] / P[i - 1] - 1; if (mon(D[i]) === mon(t) && sd > 0) lead += Math.max(-8, Math.min(8, r / sd)); W = W * (1 - a) + 1; W2 = W2 * (1 - a) ** 2 + 1; M = M * (1 - a) + r; Q = Q * (1 - a) + r * r; const m = M / W; sd = Math.sqrt(Math.max(0, Q / W - m * m) * W * W / (W * W - W2)); } return { lead, sd, now: P.at(-1), con: h.con, tick: h.tick }; };
  const S = one(scanMe.S), N = one(scanMe.N), B = one(scanMe.B), gap = S.lead - N.lead, on = left.length >= 1 && left.length <= 5; return { S, N, B, gap, left, on, bonds: on ? 1 : 0, sp: on && Math.abs(gap) >= 1 ? -Math.sign(gap) : 0 };
};
// What to do tonight. held: the open futures positions, minus for shorts, { MESH2027: -2, ZNH2027: 2, ZBH2027: 1 } (it ignores the basket's contracts). stopped: the ones whose stop was hit this month, ['ZN']
window.scanMonth = (equity, held = {}, { stopped = [], today = new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/London' }).format(new Date()) } = {}) => {
  if (today >= scanMe.from && scanShut(Date.parse(today + 'T00:00:00Z') / 864e5)) return ['month end: New York is shut today, leave these trades as they are'];
  const c = window.scanMeOut = scanMeCalc(scanHist, today), nice = d => new Date(d * 864e5).toUTCString().slice(5, 11), out = [], cap = .05 * equity, U = .0125 * equity, sw = { MES: 5 * c.S.now * c.S.sd, ZN: 1000 * c.N.now * c.N.sd, ZB: 1000 * c.B.now * c.B.sd };
  const pos = {}; for (const [k, q] of Object.entries(held)) { const x = k.split(':').pop(), r = x.replace(/[FGHJKMNQUVXZ]20\d\d$/, ''); if (sw[r]) pos[r] = { c: x, q }; else if (!scanBk.some(b => b[3].split(':')[1].replace(/1!$/, '') === r)) out.push(`${x}: not one of these contracts, check it`); }
  if (today < scanMe.from) return [`month end: starts with the check on ${scanMe.from}`, ...out];
  // sizes: one usual day in each trade is worth 1.25% of the account, and all of it together never risks more than 5%
  const zb = Math.min(Math.round(U / 2 / sw.ZB), Math.floor(cap / 3 / sw.ZB)), zn = Math.max(0, Math.round((U - zb * sw.ZB) / sw.ZN)), far = (n, v) => Math.min(4, cap / (n * v)); let mes = Math.round(U / sw.MES); while (mes > 0 && far(mes, sw.MES) < 3) mes--; const bf = Math.min(4, cap / (zn * sw.ZN + zb * sw.ZB));
  const T = [['MES', 'CME_MINI', 'S&P 500', c.sp, mes, far(mes, sw.MES), c.S], ['ZN', 'CBOT', 'US 10-year bond', c.bonds, zn, bf, c.N], ['ZB', 'CBOT', 'US 30-year bond', c.bonds, zb, bf, c.B]];
  for (const [r, ex, name, want, n, f, x] of T) {
    const p = pos[r], have = p ? Math.sign(p.q) : 0; if (have && have !== want) out.push(`${name}: CLOSE ${p.c} (${p.q})`); if (!want || have === want) continue;
    if (stopped.includes(r)) { out.push(`${name}: its stop was hit this month, nothing more in it until next month`); continue; } if (!n) { out.push(`${name}: signal, but too small for one contract. Skip it`); continue; }
    const dist = f * x.now * x.sd, k = (x.now - want * dist) / x.tick, stop = +((want > 0 ? Math.ceil(k - 1e-6) : Math.floor(k + 1e-6)) * x.tick).toFixed(8), con = r + x.con.replace(/^[A-Z]+?(?=[FGHJKMNQUVXZ]20\d\d$)/, ''), risk = Math.abs(x.now - stop) * n * (r === 'MES' ? 5 : 1000);
    out.push(`${name}: OPEN ${want > 0 ? 'buy' : 'sell'} ${n} ${ex}:${con} at about ${scanPx({ sym: ex + ':' + con }, x.now)}, stop ${scanPx({ sym: ex + ':' + con }, stop)}, risk $${Math.round(risk)} (${(100 * risk / equity).toFixed(1)}%)`);
  }
  const say = !c.on ? (c.left.length ? `month end: not yet. The next one starts with the check in ${c.left.length - 5} trading day${c.left.length === 6 ? '' : 's'}` : 'month end: last trading day of the month, nothing stays open') : `month end: ${c.left.length} trading day${c.left.length > 1 ? 's' : ''} left (${c.left.map(nice).join(', ')}). The S&P is ${Math.abs(c.gap).toFixed(1)} usual days ${c.gap >= 0 ? 'ahead of' : 'behind'} bonds this month, so ${c.sp ? (c.sp > 0 ? 'hold it' : 'be short of it') : 'nothing in it'}. Bonds: hold them`;
  return [say, ...(out.length ? out : ['month end: nothing to do'])];
};
'scan ready';

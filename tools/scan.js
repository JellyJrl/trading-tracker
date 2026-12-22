// Tonight's dip-plan scan. Run inside the TradingView tab (Claude layout) with the "Claude dip scanner" settings dialog open.
// Paste the whole file into the browser tool in one go, then:
//   await scanLists()                      current S&P 1500, FTSE 350 and India (NSE) members, from Wikipedia
//   scanRun('US'); scanRun('GB')           one at a time, about 60 s and 12 s; poll scanShow('US') and so on (scanRun('IN') takes 75 s)
//   scanTrends()                           tonight's price of Bitcoin and Ether against their 50-day averages, gold against its 200-day average
//   scanOrders(98417.99, 1.30)             account size in USD and GBPUSD -> the order tickets for US and UK
//   scanOrders(98417.99, 1.30, 0.0108)     same with India added (give INRUSD). Only once the paper account accepts NSE stocks
const zz = ms => new Promise(r => setTimeout(r, ms));
// only the boxes in the scanner's own settings window, never the order panel's price and share boxes
window.scanIns = () => [...document.querySelectorAll('[data-name="indicator-properties-dialog"] input')].filter(i => i.type !== 'checkbox' && i.offsetParent !== null);
window.scanPut = (inp, v) => { const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; inp.focus(); set.call(inp, String(v)); inp.dispatchEvent(new Event('input', { bubbles: true })); inp.dispatchEvent(new Event('change', { bubbles: true })); inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', keyCode: 13, bubbles: true })); inp.blur(); };
// Pine logs vanish about a second after they appear, so record them the moment they are drawn.
window.scanCap = new Map(); if (window.scanObs) window.scanObs.disconnect();
window.scanObs = new MutationObserver(ms => { for (const m of ms) for (const n of m.addedNodes) { if (n.nodeType !== 1) continue; const L = n.matches('span[class^="msg-"]') ? [n] : [...n.querySelectorAll('span[class^="msg-"]')]; for (const e of L) window.scanCap.set(e.textContent.replace(/^\[[^\]]*\]:\s*/, ''), 1); } });
window.scanObs.observe(document.body, { childList: true, subtree: true });
window.scanLists = async () => {
  const wiki = async t => { const j = await (await fetch('https://en.wikipedia.org/w/api.php?action=query&prop=revisions&titles=' + encodeURIComponent(t) + '&rvprop=content&rvslots=main&redirects=1&format=json&formatversion=2&origin=*')).json(); return j.query.pages[0].revisions[0].slots.main.content; };
  const part = (c, from, to) => { const a = c.search(from); const b = c.slice(a + 5).search(to); return c.slice(a, b < 0 ? c.length : a + 5 + b); };
  const us = s => [...s.matchAll(/\{\{\s*(?:nyse|nasdaq|nyse american|bats|cboe)[^|}]*\|\s*([A-Za-z][A-Za-z.\-]{0,6})\s*(?:\||\}\})/gi)].map(m => m[1].toUpperCase().replace('-', '.'));
  const uk = s => s.split('\n|-').map(r => { const c = r.replace(/^\s*\|/, '').split(/\|\||\n\|/).map(z => z.trim()); return /\[\[/.test(c[0] || '') && /^[A-Z0-9][A-Z0-9.]{0,4}$/.test(c[1] || '') ? c[1].replace(/\.$/, '') : null; }).filter(Boolean).map(t => 'LSE:' + (t.length === 2 ? t + '.' : t));
  const [a, b, c, d, e, f] = await Promise.all(['List of S&P 500 companies', 'List of S&P 400 companies', 'List of S&P 600 companies', 'FTSE 100 Index', 'FTSE 250 Index', 'List of companies listed on the National Stock Exchange of India'].map(wiki));
  const nse = [...f.matchAll(/\{\{\s*NSE\s*\|\s*([A-Z0-9&\-]{1,14})\s*[|}]/g)].map(m => 'NSE:' + m[1].replace(/[&\-]/g, '_'));
  const comp = /==+[^=\n]*component stocks[^=\n]*==+/i, cons = /==+\s*Constituents[^\n]*==+/i, next = /\n==[^=]/;
  window.scanMembers = { US: [...new Set([a, b, c].flatMap(x => us(part(x, comp, next))))], GB: [...new Set([d, e].flatMap(x => uk(part(x, cons, next))))], IN: [...new Set(nse)] };
  return Object.fromEntries(Object.entries(window.scanMembers).map(([k, v]) => [k, v.length]));
};
window.scanOne = async (syms, ctry) => {
  const I = scanIns(); if (I.length < 8) return { err: 'settings dialog is not open' };
  if (I[1].value !== ctry) { scanPut(I[1], ctry); scanPut(scanIns()[5], { US: 7, GB: 8, IN: 8.4 }[ctry]); await zz(900); }
  scanCap.clear(); scanPut(scanIns()[0], syms.join(',')); let t = Date.now(), tries = 0; const f = syms[0] + '|';
  while (tries < 6) { await zz(150); const K = [...scanCap.keys()]; const e = K.find(x => x.startsWith('END|' + f)), b = K.find(x => x.startsWith('B|' + f)), s = K.find(x => x.startsWith('S|' + f));
    if (e && b && s) return { e: e.split('|'), b: b.split('|')[2].split(',').map(Number), s: s.slice(2 + f.length) };
    if (Date.now() - t > 9000) { tries++; const c = scanIns()[7]; scanPut(c, c.value === '5' ? '6' : '5'); t = Date.now(); } }
  return { err: 'no answer' };
};
window.scanRes = {};
window.scanRun = async ctry => {
  const L = scanMembers[ctry]; const r = scanRes[ctry] = { prog: 0, of: L.length, valid: 0, days: Array(245).fill(0), sig: [], err: [] };
  for (let k = 0; k < L.length; k += 36) { const x = await scanOne(L.slice(k, k + 36), ctry); if (x.err) { r.err.push(k + ' ' + x.err); if (/dialog/.test(x.err)) break; } else { r.valid += +x.e[2]; x.b.forEach((v, i) => r.days[i] += v); for (const t of x.s.split(';').filter(Boolean)) { const p = t.split(':'); const o = p.length === 9 ? 1 : 0; r.sig.push({ sym: o ? p[0] + ':' + p[1] : p[0], mkt: ctry, close: +p[1 + o], atr: +p[2 + o], rsi: +p[3 + o], mom: +p[4 + o], day: p[6 + o], now: +p[7 + o] }); } } r.prog = Math.min(k + 36, L.length); await zz(120); }
  const past = r.days.slice(1).sort((a, b) => a - b); r.normal = Math.max(1, past[Math.floor(past.length / 2)]); r.breadth = +(r.days[0] / r.normal).toFixed(2); r.done = true;
};
window.scanShow = c => { const r = scanRes[c]; return { done: !!r.done, prog: r.prog + '/' + r.of, valid: r.valid, setups: r.days[0], normal: r.normal, breadth: r.breadth, last10: r.days.slice(0, 10).join(','), day: (r.sig[0] || {}).day, err: r.err }; };
window.scanTrends = () => { const c = [...scanCap.keys()].filter(x => x.startsWith('C|')).pop(); if (!c) return 'run a scan first'; const v = c.split('|').slice(1).map(Number); return [['Bitcoin', 50], ['Ether', 50], ['Gold', 200]].map(([n, len], i) => { const [cl, av, now] = v.slice(i * 3, i * 3 + 3); return `${n} is at ${now}, ${len}-day average ${av}: ${now > av ? 'ON - hold a position' : 'off - no position'} (${(100 * (now / av - 1)).toFixed(1)}%). Last daily close ${cl}`; }); };
// the 5 strongest stocks from markets with at least 1.5x their normal number of setups; 5% of the account at risk on each
window.scanOrders = (equity, gbpusd, inrusd, need = 1.5, risk = 0.05, max = 5) => Object.entries(scanRes).filter(([m, r]) => r.done && r.breadth >= need && (m !== 'IN' || inrusd)).map(([, r]) => r).flatMap(r => r.sig).filter(x => x.mom >= 20).sort((a, b) => b.mom - a.mom).slice(0, max).map(x => { const lim = x.close - x.atr, fx = x.mkt === 'GB' ? gbpusd / 100 : x.mkt === 'IN' ? inrusd : 1, sh = Math.floor(equity * risk / (3 * x.atr * fx)); return `${x.sym}: buy limit ${lim.toFixed(2)}, target ${x.close.toFixed(2)}, stop ${(lim - 3 * x.atr).toFixed(2)}, ${sh} shares (value $${Math.round(sh * lim * fx)}, risk $${Math.round(sh * 3 * x.atr * fx)}) | up ${x.mom}% in 6m, ATR ${(100 * x.atr / x.close).toFixed(1)}%, now ${x.now}`; });
'scan ready';

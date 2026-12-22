// Runs inside the TradingView tab, with the "Claude dip scanner" settings dialog open.
// Feeds every current index member through the scanner in batches and ranks tonight's setups.
(() => {
  const zz = ms => new Promise(r => setTimeout(r, ms));
  const ins = () => [...document.querySelectorAll('input')].filter(i => i.type !== 'checkbox' && i.offsetParent !== null);
  const put = (inp, v) => { const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; inp.focus(); set.call(inp, String(v)); inp.dispatchEvent(new Event('input', { bubbles: true })); inp.dispatchEvent(new Event('change', { bubbles: true })); inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', keyCode: 13, bubbles: true })); inp.blur(); };
  // the log pane only draws what is visible, so make it very tall and record messages the moment they appear
  if (!document.getElementById('__logcss')) { const st = document.createElement('style'); st.id = '__logcss'; st.textContent = '[class^="container-dMzbDjnK"], [class*=" container-dMzbDjnK"]{height:60000px !important;min-height:60000px !important;flex:none !important}'; document.head.appendChild(st); }
  const cap = new Map(); if (window.__obsScan) window.__obsScan.disconnect();
  window.__obsScan = new MutationObserver(ms => { for (const m of ms) for (const n of m.addedNodes) { if (n.nodeType !== 1) continue; const L = n.matches('span[class^="msg-"]') ? [n] : [...n.querySelectorAll('span[class^="msg-"]')]; for (const e of L) cap.set(e.textContent.replace(/^\[[^\]]*\]:\s*/, ''), 1); } });
  window.__obsScan.observe(document.body, { childList: true, subtree: true });
  const wiki = async t => { const j = await (await fetch('https://en.wikipedia.org/w/api.php?action=query&prop=revisions&titles=' + encodeURIComponent(t) + '&rvprop=content&rvslots=main&redirects=1&format=json&formatversion=2&origin=*')).json(); return j.query.pages[0].revisions[0].slots.main.content; };
  const cut = (c, re) => { const i = c.search(re); return i > 0 ? c.slice(0, i) : c; };
  const us = c => [...c.matchAll(/\{\{\s*(?:nyse|nasdaq|nyse american|bats|cboe)\s*(?:symbol|link)?\s*\|\s*([A-Za-z][A-Za-z.\-]{0,6})\s*(?:\||\}\})/gi)].map(m => m[1].toUpperCase().replace('-', '.'));
  const uk = c => [...c.matchAll(/\]\]\s*(?:<[^>]*>)?\s*\|\|\s*(?:\{\{[^|}]*\|\s*)?([A-Z0-9][A-Z0-9.]{1,4})/g), ...c.matchAll(/\n\|\s*(?:\{\{\s*lse\s*\|\s*)?([A-Z0-9][A-Z0-9.]{1,3})\s*(?:\}\})?\s*(?:\n\||\|\|)/g)].map(m => m[1].replace(/\.$/, '')).filter(t => /[A-Z]/.test(t)).map(t => 'LSE:' + (t.length === 2 ? t + '.' : t));
  window.scanLists = async () => {
    const [a, b, c, d, e] = await Promise.all(['List of S&P 500 companies', 'List of S&P 400 companies', 'List of S&P 600 companies', 'FTSE 100 Index', 'FTSE 250 Index'].map(wiki));
    const chg = /==+\s*(?:Selected|Recent|Changes|Past)[^=]*==+/i;
    window.__scanLists = { US: [...new Set([...us(cut(a, chg)), ...us(cut(b, chg)), ...us(cut(c, chg))])], GB: [...new Set([...uk(d), ...uk(e)])] };
    return { US: window.__scanLists.US.length, GB: window.__scanLists.GB.length };
  };
  const one = async (syms, ctry) => {
    const I = ins(); if (I.length < 7) return { err: 'settings dialog is not open' };
    if (I[1].value !== ctry) { put(I[1], ctry); put(I[5], ctry === 'US' ? 7 : 8); await zz(700); }
    cap.clear(); put(ins()[0], syms.join(',')); let t = Date.now(), tries = 0;
    while (tries < 6) { await zz(150); const K = [...cap.keys()]; const e = K.find(x => x.startsWith('END|' + syms[0] + '|')); const b = K.find(x => x.startsWith('B|' + syms[0] + '|')); const s = K.find(x => x.startsWith('S|' + syms[0] + '|')); if (e && b && s) return { e: e.split('|'), b: b.split('|')[2].split(',').map(Number), s: s.slice(3 + syms[0].length) };
      if (Date.now() - t > 9000) { tries++; const c = ins()[6]; put(c, c.value === '5' ? '6' : '5'); t = Date.now(); } }
    return { err: 'no answer' };
  };
  window.scanRun = async ctry => {
    const L = window.__scanLists[ctry]; const R = window.__scan = window.__scan || {}; const r = R[ctry] = { prog: 0, of: L.length, valid: 0, days: Array(245).fill(0), sig: [], err: [], ref: {} };
    for (let k = 0; k < L.length; k += 38) { const x = await one(L.slice(k, k + 38), ctry); if (x.err) { r.err.push(k + ' ' + x.err); if (/dialog/.test(x.err)) break; } else { r.valid += +x.e[2]; r.ref[x.e[4]] = (r.ref[x.e[4]] || 0) + 1; x.b.forEach((v, i) => r.days[i] += v); for (const t of x.s.split(';').filter(Boolean)) { const p = t.split(':'); const off = p.length === 9 ? 1 : 0; r.sig.push({ sym: off ? p[0] + ':' + p[1] : p[0], close: +p[1 + off], atr: +p[2 + off], rsi: +p[3 + off], mom: +p[4 + off], dv: +p[5 + off], day: p[6 + off], now: +p[7 + off] }); } } r.prog = Math.min(k + 38, L.length); await zz(120); }
    const past = r.days.slice(1).filter((v, i) => i < 244).sort((a, b) => a - b); r.normal = Math.max(1, past[Math.floor(past.length / 2)]); r.breadth = +(r.days[0] / r.normal).toFixed(2); r.done = true;
    r.pick = r.sig.filter(x => x.mom >= 20).sort((a, b) => b.mom - a.mom); return r;
  };
  window.scanShow = ctry => { const r = window.__scan[ctry]; return { done: !!r.done, prog: r.prog + '/' + r.of, valid: r.valid, lastDay: r.ref, setups: r.days[0], normal: r.normal, breadth: r.breadth + 'x', last10: r.days.slice(0, 10).join(','), errors: r.err, top: (r.pick || []).slice(0, 14).map(x => `${x.sym} mom${x.mom} close ${x.close} atr ${x.atr} (${(100 * x.atr / x.close).toFixed(1)}%) rsi${x.rsi} now ${x.now} | limit ${(x.close - x.atr).toFixed(2)} target ${x.close.toFixed(2)} stop ${(x.close - 4 * x.atr).toFixed(2)}`) }; };
})();

// Runs a test script over a long list of symbols and collects what it writes to Pine logs.
// Needs the TradingView tab with the script on the chart, its settings window open and the Pine logs pane open.
// The script's first two inputs must be a tag and a symbol list. It must log "T|tag|n|text" pieces and then "END|tag|pieces|symbols".
//   trRun(list, map, per)   fills map: symbol -> [start, text]; watch trS for progress. Results can then be kept with trKeep(name, map)
window.trZz = ms => new Promise(r => setTimeout(r, ms));
window.trIns = () => [...document.querySelectorAll('[data-name="indicator-properties-dialog"] input')].filter(i => i.type !== 'checkbox' && i.offsetParent !== null);
window.trPut = (inp, v) => { const set = Object.getOwnPropertyDescriptor(HTMLInputElement.prototype, 'value').set; inp.focus(); set.call(inp, String(v)); inp.dispatchEvent(new Event('input', { bubbles: true })); inp.dispatchEvent(new Event('change', { bubbles: true })); inp.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', keyCode: 13, bubbles: true })); inp.blur(); };
// the log pane only draws what fits, so make it very tall, and record each line the moment it is drawn
if (!document.getElementById('tr-css')) { const c = document.createElement('style'); c.id = 'tr-css'; c.textContent = '.container-dMzbDjnK{min-height:90000px!important;flex:none!important}'; document.head.append(c); }
window.trCap = new Map(); if (window.trObs) window.trObs.disconnect();
window.trObs = new MutationObserver(ms => { for (const m of ms) for (const n of m.addedNodes) { if (n.nodeType !== 1) continue; const L = n.matches('span[class^="msg-"]') ? [n] : [...n.querySelectorAll('span[class^="msg-"]')]; for (const e of L) window.trCap.set(e.textContent.replace(/^\[[^\]]*\]:\s*/, ''), 1); } });
window.trObs.observe(document.body, { childList: true, subtree: true });
window.trOne = async (syms, wait = 20000) => {
  const I = trIns(); if (I.length < 2) return { err: 'settings window is closed' };
  const tag = 't' + (Date.now() % 1e8), t0 = Date.now(), a = 'T|' + tag + '|', z = 'END|' + tag + '|'; trCap.clear();
  trPut(I[1], syms.join(',')); await trZz(80); trPut(trIns()[0], tag);
  while (Date.now() - t0 < wait) { await trZz(120); const K = [...trCap.keys()], e = K.find(x => x.startsWith(z)); if (!e) continue; const n = +e.split('|')[2], P = []; for (const x of K) if (x.startsWith(a)) { const j = x.indexOf('|', a.length); P[+x.slice(a.length, j)] = x.slice(j + 1); } if (P.filter(x => x !== undefined).length >= n) return { s: P.join(''), ms: Date.now() - t0 }; }
  const er = document.querySelector('[data-role="statuses-pill"][title*="Runtime error"]'); return { err: er ? er.title : 'timeout' };
};
window.trRun = async (list, into, per = 12, wait = 20000) => {
  window.trS = { done: 0, of: list.length, err: [], t0: Date.now(), end: false };
  const put = s => { for (const p of s.split('~').filter(Boolean)) { const i = p.indexOf('|'), j = p.indexOf('|', i + 1); into.set(p.slice(0, i), [p.slice(i + 1, j), p.slice(j + 1)]); } };
  for (let k = 0; k < list.length; k += per) { const b = list.slice(k, k + per); let x = await trOne(b, wait); if (x.err && !/closed/.test(x.err)) x = await trOne(b, wait); if (x.err && /closed/.test(x.err)) { trS.err.push('closed'); break; }
    if (x.err) for (const s of b) { const y = await trOne([s], wait / 2); if (y.err) trS.err.push(s + ' ' + y.err); else put(y.s); } else put(x.s); trS.done = Math.min(k + per, list.length); }
  trS.end = true;
};
window.trKv = (mode, key, val) => new Promise((res, rej) => { const r = indexedDB.open('claude_tests'); r.onerror = () => rej(r.error); r.onsuccess = () => { const db = r.result, st = db.transaction('kv', mode === 'get' ? 'readonly' : 'readwrite').objectStore('kv'), q = mode === 'get' ? st.get(key) : st.put(val, key); q.onsuccess = () => { res(q.result); db.close(); }; q.onerror = () => { rej(q.error); db.close(); }; }; });
window.trKeep = (name, map) => trKv('put', name, [...map.entries()]);
// text of a saved result in pieces small enough for the browser tool: trText(map) once, then trPart(0), trPart(1), ...
window.trText = map => { window.trT = [...map].map(([s, v]) => s + '|' + v.join('|')).join('\n'); return [trT.length, Math.ceil(trT.length / 46000)]; };
window.trPart = (i, n = 46000) => { const s = trT.slice(i * n, (i + 1) * n), a = ['PART ' + i]; for (let k = 0; k < s.length; k += 900) a.push('|' + s.slice(k, k + 900) + '|'); return a; };
'runner ready';

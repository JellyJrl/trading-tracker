// The "Trading 212 version" of the live test: the same trades at the same share of the account, but only those a UK customer could make in a
// Trading 212 CFD account, with estimated charges taken off. Used by index.html. In a terminal: node tools/t212.js data.json
// It counts trades closed since the starting line of the live test. Positions already open then count from their price on that line.
(root => {
  const day = s => Date.parse(s + 'T00:00:00Z') / 864e5;
  // once = spread and dealing, % of the trade's value, there and back. night = % a year of the value for every night held
  const COST = { share: { once: .4, night: 7 }, gold: { once: .05, night: 6 }, other: { once: .05, night: 2.5 } }, FX = .5;    // FX = % of the result, when it isn't in pounds
  const where = t => {
    const no = why => ({ ok: false, why }), c = t.ccy, land = { KRW: 'South Korea', TWD: 'Taiwan', THB: 'Thailand', ZAc: 'South Africa' }[c];
    if (land) return no(land); if (t.setup === 'Coins') return no('coins'); if (/^ZT/.test(t.symbol)) return no('needs the full price as deposit');
    return { ok: true, kind: t.setup === 'Gold' ? 'gold' : t.setup === 'Trend basket' || t.setup === 'Month end' ? 'other' : 'share' };
  };
  const calc = d => {
    const L = d.live_test, b = L && L.baseline; if (!b || !b.equity) return null;
    const days = (L.days || []).filter(z => z.equity), worth = on => { const z = days.filter(q => q.date <= on && q.date >= b.date); return z.length ? z[z.length - 1].equity : b.equity; };
    const out = { start: b.date, equity: b.equity, paper: 1, t212: 1, charges: 0, counted: 0, left: 0, rows: [], open: 0, openOk: 0 };
    const live = d.trades.filter(t => t.status_date >= b.date);
    for (const t of d.trades) if (t.status === 'Filled') { out.open++; if (where(t).ok) out.openOk++; }
    for (const t of live.filter(t => t.status.startsWith('Closed') && t.pnl !== null).sort((p, q) => p.status_date.localeCompare(q.status_date))) {
      const old = b.positions.find(p => p.symbol === t.symbol && t.placed < b.date), pnl = t.pnl - (old ? old.open_pnl || 0 : 0), acc = old ? b.equity : worth(t.placed), w = where(t);
      const row = { placed: t.placed, closed: t.status_date, symbol: t.symbol, setup: t.setup, paper: pnl, ok: w.ok, why: w.why || null, charges: 0, result: null }; out.paper *= 1 + pnl / acc;
      if (w.ok) {
        const price = t.fill ?? t.entry, value = t.risk * price / Math.abs(t.entry - t.stop), from = old ? b.date : t.fill_date || t.placed;
        row.nights = Math.max(0, day(t.status_date) - day(from) - (!old && !t.fill_date && w.kind === 'share' ? 1 : 0));
        row.value = value; row.charges = value * (COST[w.kind].once * (old ? .5 : 1) + COST[w.kind].night * row.nights / 365) / 100 + (t.ccy ? Math.abs(pnl) * FX / 100 : 0);
        row.result = pnl - row.charges; out.t212 *= 1 + row.result / acc; out.charges += row.charges; out.counted++;
      } else out.left++;
      out.rows.push(row);
    }
    return out;
  };
  root.t212 = calc; root.t212Where = where;
  if (typeof module !== 'undefined' && typeof require !== 'undefined' && require.main === module) {
    const r = calc(JSON.parse(require('fs').readFileSync(process.argv[2] || 'data.json', 'utf8'))), f = v => (v < 0 ? '-' : '+') + '$' + Math.abs(v).toFixed(2), p = v => ((v - 1) * 100).toFixed(2) + '%';
    if (!r) console.log('The live test has no starting line yet, so there is nothing to count.');
    else { for (const x of r.rows) console.log(`${x.closed} ${x.symbol} (placed ${x.placed}): ${x.ok ? `charges ${x.charges.toFixed(2)}, result ${x.result.toFixed(2)}` : `Not on Trading 212: ${x.why}`} | paper ${f(x.paper)}`); console.log(`Closed trades since ${r.start}: paper ${p(r.paper)}, Trading 212 version ${p(r.t212)}, charges $${r.charges.toFixed(2)}, counted ${r.counted}, left out ${r.left}. Open now: ${r.openOk} of ${r.open} could be held there.`); }
  }
})(typeof window !== 'undefined' ? window : globalThis);

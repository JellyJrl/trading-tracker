// The live test at two real brokers: the same trades at the same share of the account, but only those a UK customer could make there, with
// estimated charges taken off. Used by index.html. In a terminal: node tools/brokers.js data.json
// It counts trades closed since the starting line of the live test. Positions already open then count from their price on that line.
(root => {
  const day = s => Date.parse(s + 'T00:00:00Z') / 864e5;
  // once = spread, dealing and share tax, % of the trade's value, there and back. night = % a year of the value for every night held
  // fx = % of the result, when it isn't in pounds. no = what can't be traded there, and why
  const B = {
    ibkr: { name: 'IBKR', fx: 0, cost: { us: { once: .3, night: 5.6 }, uk: { once: .8, night: 5.6 }, KRW: { once: .5, night: 5.6 }, TWD: { once: .6, night: 5.6 }, coins: { once: .36, night: 0 }, gold: { once: .05, night: 4.5 }, index: { once: .05, night: 2.5 }, futures: { once: .05, night: 0 } },
      no: { THB: 'Thailand', ZAc: 'South Africa' } },
    t212: { name: 'Trading 212', fx: .5, cost: { us: { once: .4, night: 7 }, uk: { once: .4, night: 7 }, gold: { once: .05, night: 6 }, index: { once: .05, night: 2.5 }, futures: { once: .05, night: 2.5 } },
      no: { KRW: 'South Korea', TWD: 'Taiwan', THB: 'Thailand', ZAc: 'South Africa', coins: 'coins', ZT: 'needs the full price as deposit' } } };
  const kind = t => t.setup === 'Coins' ? 'coins' : t.setup === 'Gold' ? 'gold' : t.setup === 'Trend basket' || t.setup === 'Month end' ? (/USD$/.test(t.symbol) ? 'index' : 'futures') : { KRW: 'KRW', TWD: 'TWD', THB: 'THB', ZAc: 'ZAc', USD: 'us' }[t.ccy] || 'uk';
  const where = (b, t) => B[b].no[kind(t)] || (/^ZT/.test(t.symbol) && B[b].no.ZT) || null;
  const calc = d => {
    const L = d.live_test, b = L && L.baseline; if (!b || !b.equity) return null;
    const days = (L.days || []).filter(z => z.equity), worth = on => { const z = days.filter(q => q.date <= on && q.date >= b.date); return z.length ? z[z.length - 1].equity : b.equity; };
    const out = { start: b.date, equity: b.equity, paper: 1, rows: [], open: d.trades.filter(t => t.status === 'Filled').length, at: {} };
    for (const k in B) out.at[k] = { name: B[k].name, total: 1, charges: 0, counted: 0, left: 0, open: d.trades.filter(t => t.status === 'Filled' && !where(k, t)).length };
    for (const t of d.trades.filter(t => t.status_date >= b.date && t.status.startsWith('Closed') && t.pnl !== null).sort((p, q) => p.status_date.localeCompare(q.status_date))) {
      const old = b.positions.find(p => p.symbol === t.symbol && t.placed < b.date), pnl = t.pnl - (old ? old.open_pnl || 0 : 0), acc = old ? b.equity : worth(t.placed), n = kind(t), share = !['coins', 'gold', 'index', 'futures'].includes(n);
      const value = t.risk * (t.fill ?? t.entry) / Math.abs(t.entry - t.stop), nights = Math.max(0, day(t.status_date) - day(old ? b.date : t.fill_date || t.placed) - (!old && !t.fill_date && share ? 1 : 0));
      const row = { placed: t.placed, closed: t.status_date, symbol: t.symbol, setup: t.setup, paper: pnl, value, nights, at: {} }; out.paper *= 1 + pnl / acc;
      for (const k in B) {
        const a = out.at[k], why = where(k, t); if (why) { a.left++; row.at[k] = { ok: false, why }; continue; }
        const c = B[k].cost[n], charges = value * (c.once * (old ? .5 : 1) + c.night * nights / 365) / 100 + (t.ccy ? Math.abs(pnl) * B[k].fx / 100 : 0), result = pnl - charges;
        a.total *= 1 + result / acc; a.charges += charges; a.counted++; row.at[k] = { ok: true, charges, result };
      }
      out.rows.push(row);
    }
    return out;
  };
  root.brokers = calc;
  if (typeof module !== 'undefined' && typeof require !== 'undefined' && require.main === module) {
    const r = calc(JSON.parse(require('fs').readFileSync(process.argv[2] || 'data.json', 'utf8'))), p = v => ((v - 1) * 100).toFixed(2) + '%';
    if (!r) console.log('The live test has no starting line yet, so there is nothing to count.');
    else {
      for (const x of r.rows) console.log(`${x.closed} ${x.symbol} (placed ${x.placed}), paper ${x.paper.toFixed(2)}` + Object.entries(x.at).map(([k, a]) => ` | ${r.at[k].name}: ${a.ok ? `charges ${a.charges.toFixed(2)}, result ${a.result.toFixed(2)}` : `Not there: ${a.why}`}`).join(''));
      console.log(`Closed trades since ${r.start}: paper ${p(r.paper)}` + Object.values(r.at).map(a => ` | ${a.name} ${p(a.total)}, charges $${a.charges.toFixed(2)}, counted ${a.counted}, left out ${a.left}, could hold ${a.open} of ${r.open} open now`).join(''));
    }
  }
})(typeof window !== 'undefined' ? window : globalThis);

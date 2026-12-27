const A = require('/home/claude/audit/audit1.js'), { run, line, all, reset, legs, L0, u, rng, live, sim, stat, dayNo, end, many, f, yearOf, by } = A;
const pre = {}; for (const [k, x] of all) { const p = x.sym.includes(':') ? x.sym.split(':')[0] : 'US'; pre[p] = (pre[p] || 0) + 1; } console.log('symbol prefixes', JSON.stringify(pre));
// taxes a real buyer pays on top of the 0.3%: UK 0.5% on purchases, South Korea 0.20% and Taiwan 0.3% on sales, South Africa 0.25% on purchases
const TAX = { LSE: .5, KRX: .2, TWSE: .3, JSE: .25 }, taxed = (s, c) => c + (TAX[s.includes(':') ? s.split(':')[0] : 'US'] || 0);
const clean = { more: y => y < 2021 ? [] : ['kr5', 'tw5', 'th3', 'za1'] };
const stops = x => { for (const [, o, r] of all) if (r <= -.9 * u(o.ap)) o.F[0] = r - x; };
const goldCarry = q => { for (const [d, v] of L0['TVC:GOLD/200/5/0']) legs['TVC:GOLD/200/5/0'].set(d, [v[0] - q / 252, v[1]]); };
const coinCost = q => { for (const k in L0) if (/BITSTAMP/.test(k)) for (const [d, v] of L0[k]) legs[k].set(d, [v[0] - ({ e: 1, x: 1, s: 1, b: 2 }[v[1]] || 0) * q / 100, v[1]]); };
reset(); line('documented live plan', live());
line('1. + share taxes in UK, KR, TW, ZA', { ...live(), costBy: taxed });
stops(1); line('2. + stops filled 1% worse', { ...live(), costBy: taxed });
goldCarry(.05); line('3. + 5% a year to carry the gold position', { ...live(), costBy: taxed });
coinCost(.3); line('4. + coins at 0.4% a side instead of 0.1%', { ...live(), costBy: taxed });
line('5. + newer countries only from 2021 on (clean list)', { ...live(), costBy: taxed, ...clean });
const n = {}; for (const k of ['BITSTAMP:BTCUSD/50/10/0', 'BITSTAMP:ETHUSD/50/10/0']) { let c = 0; for (const [d, v] of L0[k]) if (d >= dayNo(2018) && /[exsb]/.test(v[1])) c += v[1] === 'b' ? 2 : 1; n[k] = (c / 9).toFixed(0) + ' changes a year'; } console.log(JSON.stringify(n));
reset(); coinCost(.3); line('only coins at 0.4% a side', live()); reset(); goldCarry(.05); line('only 5% a year to carry gold', live()); reset(); stops(1); line('only stops 1% worse', live()); reset();
// evenings missed, all parts of the stock side

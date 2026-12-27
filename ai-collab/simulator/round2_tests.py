"""Claude's Round 2 tests, all run with plan_sim.py. Takes a few minutes."""
import sys, random, datetime as dt, statistics as st
from plan_sim import *
import plan_sim as P
q = lambda a, z: sorted(a)[int(z * (len(a) - 1))]; D = lambda o: str(dt.date.fromordinal(o))
def line(n, s, **k): print(f'{n:58s} one run {str(run(**s, **k)):34s} 2003-26 {str(run("2003-01-01", **s, **k)):34s} stricter {strict(**s, **k)}', flush=True)
print('A. from the documented test to the live rules, one step at a time'); s = dict(DOCUMENTED); line('documented', s)
for n, x in (('+ 5% limit on basket trades', {'cap': .05}), ('+ basket stops, on closes', {'stops': 'close'}), ('+ basket stops, during the day where known', {'stops': 'day'}), ('+ futures fee 5% of a usual day, not 1%', {'fut_cost': .05}), ('+ moving contracts = LIVE', {'rolls': True}),
             ('+ share taxes', {'taxes': True}), ('+ stock stops 1% worse', {'stop_slip': 1.0}), ('+ 5% a year to carry gold', {'gold_carry': .05}), ('+ coins 0.4% a side = REAL', {'coin_extra': .3}), ('+ newer countries only from 2021', {'new_from': 2021})): s.update(x); line(n, s)
print('B. a fifth of the fills really lost:', 'LIVE', strict(how='fills', **LIVE), '| REAL', strict(how='fills', **REAL))
print('C. basket stops'); x = run('2003-01-01', **LIVE).basket; h = [z for z in x if z[3] == 'stop']; print('  trades', len(x), 'stopped', len(h), [(D(z[1]), z[2]) for z in h])
save = {d: list(v) for d, v in BASKET.items()}
for adv in (1.0, 2.0):
    for d in BASKET: BASKET[d] = [z if z[8] is not None else (*z[:7], -z[3], adv * z[2], -adv * z[2]) for z in save[d]]
    y = run('2003-01-01', **LIVE); print(f'  if the other markets always swung {adv:.0f} usual day(s) past the close:', y, '| stopped', sum(z[3] == 'stop' for z in y.basket), '| 2018-26', run(**LIVE))
for d in BASKET: BASKET[d] = save[d]
print('D. risk to every stop, each evening 2018-26 (LIVE)'); L = run(**LIVE).log; tot = [sum(z[2:7]) for z in L]
print('   all parts: middle %.2f, busiest 5%% %.2f, highest %.2f on %s' % (q(tot, .5), q(tot, .95), max(tot), D(L[tot.index(max(tot))][0])))
for i, n in ((2, 'stocks'), (3, 'coins'), (4, 'gold'), (5, 'basket'), (6, 'month end')): v = [z[i] for z in L]; print(f'   {n:10s} middle {q(v, .5):.2f} busiest 5% {q(v, .95):.2f} highest {max(v):.2f}')
for lim in (.3, .4, .5, .6): print(f'   evenings over {lim:.0%}: {sum(t > lim for t in tot) / len(tot):.1%}')
print('   worst 7 days after an evening, by risk that evening:')
for lo, hi in ((0, .2), (.2, .3), (.3, .4), (.4, 9)):
    r = [L[i + 7][1] / L[i][1] - 1 for i in range(len(L) - 7) if lo <= tot[i] < hi]; print(f'     {lo:.0%} to {hi if hi < 9 else 1:.0%}: evenings {len(r)}, average {st.mean(r):+.1%}, worst 1 in 100 {q(r, .01):+.1%}, worst {min(r):+.1%}')
print('E. each basket trade at opening, risk: middle %.3f, over 3%% %d of %d, highest %.4f' % (q([z[4] for z in x], .5), sum(z[4] > .03 for z in x), len(x), max(z[4] for z in x)))
print('F. 12 months from $98K, starting every month'); 
for n, s in (('documented', DOCUMENTED), ('LIVE', LIVE), ('REAL', REAL), ('REAL, clean lists', {**REAL, 'new_from': 2021})):
    g = []
    for y in range(2018, 2026):
        for m in range(1, 13): r = run(f'{y}-{m:02d}-01', f'{y + 1}-{m:02d}-01' if (y, m) < (2025, 13) else END, **s); g.append((r.eq[-1] - 1, r.drop))
    a = [z[0] for z in g]; print(f'   {n:18s} middle {q(a, .5):+.0%}, worst tenth {q(a, .1):+.0%}, worst {min(a):+.0%}, best {max(a):+.0%}, reached 10x {sum(z >= 9.16 for z in a)} of {len(a)}, lost money {sum(z < 0 for z in a)}, middle worst drop {q([z[1] for z in g], .5):.0%}')

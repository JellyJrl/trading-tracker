"""How far could missing companies pull the result down? Turns a random share of the filled stock trades into trades that earn nothing on average."""
from plan_sim import *
import plan_sim as P
AVG = .149
share = lambda y: .50 if y < 2009 else .45 if y < 2015 else .40 if y < 2021 else .28
def go(edge, start='2018-01-01', N=40, **s):
    g = []; w = []
    for i in range(N):
        r = random.Random(500 + i); x = run(start, choose=lambda c: [{**z, 'res': z['res'] - (AVG - edge) * 3 * z['atr'] / (1 - z['atr'] / 100)} if z['filled'] and r.random() < share(YR[0]) else z for z in c], **s); g.append(x.gain); w.append(x.drop)
    return f'{100 * sum(g) / N:.0f}% a year, drop {100 * sum(w) / N:.0f}%'
YR = [2021]
for n, s in (('LIVE', LIVE), ('REAL, clean lists', {**REAL, 'new_from': 2021})):
    print(n, '| as is', run('2021-01-01', **s), '| missing 28% earn 0:', go(0, '2021-01-01', **s), '| lose 0.15R each:', go(-.149, '2021-01-01', **s))
YR = [2018]
for n, s in (('LIVE', LIVE), ('REAL, clean lists', {**REAL, 'new_from': 2021})): print(n, '2018-26 with 40% missing in every year, earning 0:', go(0, **s), '| losing 0.15R:', go(-.149, **s))

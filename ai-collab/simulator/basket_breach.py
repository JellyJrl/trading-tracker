# Which rolls and evenings have more than 5% at risk
import basket_replay as r, plan_sim as ps, datetime as dt, statistics as st, random, bisect, csv
x=r.run(start='2003-01-01',cost='real',stop='fresh'); L=[z for z in x.ev['risk'] if z[0]>.05]; print('rolls over 5%:',len(L)); 
for k,m,d in sorted(L,reverse=True)[:14]: print(f'  {100*k:.1f}% {m} {dt.date.fromordinal(d)}')
from collections import Counter; print(Counter(m for _,m,_ in L)); y=sorted(z[0] for z in x.ev['risk']); print('middle roll risk',round(100*st.median(y),1),'%, 95th',round(100*y[int(.95*len(y))],1),'%')
# evenings on which a position is over 5% if its stop is hit, measured from that evening's price, and from the price it was opened at
def share(**k):
    t=[]; x=r.run(start='2003-01-01',trace=t,**k); n=a=b=0
    for e in t:
        for m,p in e['fut'].items():
            one=ps.MARKETS[m]['usd_per_usual_day']*ps.MARKETS[m]['step']; run=p['side']*p['run']; n+=1; a+=max(0,run+p['far'])/p['ud']*p['lots']*one/(e['A']*ps.START)>.05; b+=p['far']/p['ud']*p['lots']*one/(e['A']*ps.START)>.05
    return n,a/n,b/n
for n,k in (('kept stops',dict(cost='real')),('fresh stops, live tool',dict(cost='real',stop='fresh')),('cut at a roll',dict(cost='real',stop='cut'))): s=share(**k); print(n,f'position-evenings {s[0]}, over 5% from that evening\'s price {100*s[1]:.1f}%, over 5% from its first price {100*s[2]:.1f}%')

"""Do the dips themselves make money on the two unseen boards?  python3 dips.py <folder>"""
import sys,numpy as np,pandas as pd, ranking as rk
W=sys.argv[1]
def ci(x,c='R'):
    g=x.groupby('month')[c].agg(['sum','size']).values; w=np.random.default_rng(1).multinomial(len(g),np.full(len(g),1/len(g)),size=4000)@g; r=w[:,0]/w[:,1]; return np.percentile(r,[5,95]),(r>0).mean()
for m,k,s,tax in rk.MK:
    q=rk.load(W,m,k,s); q=q[q.fill>0].copy(); u=3*q.ap/(1-q.ap/100); r=np.where(q.lockstop,np.minimum(q.lockres,q.res),q.res); q['hard']=(r-.3-tax)/u-np.where(q.how==2,(100+r)*.01/u,0)
    for n,x in (('busy days, all filled',q[q.busy>=4]),('busy days, five strongest',q[(q.busy>=4)&(q.up<=5)]),('other days, all filled',q[q.busy<4])):
        for c in('R','hard'): (a,b),p=ci(x,c); print(f"{m:7s} {n:26s} {c:4s} {len(x):6d} trades {x.date.nunique():5d} days {x[c].mean():+.3f}R (90% range {a:+.3f} to {b:+.3f}), above zero in {100*p:.0f}% of draws; wins {100*(x.res>.3).mean():.0f}%, {(x.res-.3).mean():+.2f}% each")
    x=q[(q.busy>=4)]; y=x.groupby(x.date.dt.year).R.agg(['mean','size']); print('   years with 20+ trades above zero:',int((y[y['size']>=20]['mean']>0).sum()),'of',int((y['size']>=20).sum()))

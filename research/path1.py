# After a dip order fills, does the first evening's close say anything about the rest of the trade?
import numpy as np, pandas as pd
from feat import table
A=table(['feat_a.txt']); C=table(['feat_b.txt'],cache='feat_oos.pkl'); D=pd.concat([A,C[C['set']=='us2021']],ignore_index=True)
D=D[~((D['set']=='us2003')&(D.y<2003))&~((D['set']=='us2009')&(D.y<2009))&~((D['set']=='us2015')&(D.y<2015))&~((D['set']=='us2021')&(D.y<2021))]
X=D[(D.tb>=1.5)&(D.mom>=20)].sort_values(['d','mom'],ascending=[True,False]).groupby('d').head(8); T=X[X.fill==1].copy(); u=T.ap/(1-T.ap/100)   # one ATR in % of the entry
T['per']=np.where(T.y<2009,'03-08',np.where(T.y<2015,'09-14',np.where(T.y<2021,'15-20','21-26')))
for day,prev in (('c0',None),('c1','c0'),('c2','c1'),('c3','c2'),('c5','c3')):
    o=T[T[day].notna()]; nd={'c0':0,'c1':1,'c2':2,'c3':3,'c5':5}[day]
    # still open that evening: exit later than that day (weekdays)
    ev=o.date+pd.offsets.BDay(1+nd); op=o[(o.date+pd.to_timedelta(o.h,'D'))>ev]; q=op[day]/(op.ap/(1-op.ap/100)); rest=((np.minimum(op.r,25)-op[day])/(op.ap/(1-op.ap/100)))
    print(day,'still open',len(op))
    for a,b in ((-9,-2),(-2,-1.5),(-1.5,-1),(-1,-.5),(-.5,0),(0,.5),(.5,1),(1,9)):
        m=(q>=a)&(q<b); 
        if m.sum()>15: print(f"   close {a:+.1f}..{b:+.1f} ATR from entry: {m.sum():4d} trades, rest of trade {rest[m].mean():+.3f} ATR (t{rest[m].mean()/rest[m].std()*np.sqrt(m.sum()):+.1f}), wins {100*(op.r[m]>.3).mean():.0f}%  ",' '.join(f"{p} {rest[m][op.per[m]==p].mean():+.2f}" for p in ('03-08','09-14','15-20','21-26')))

import numpy as np, pandas as pd
from feat import table, NM
D=table(['feat_a.txt']); D=D[(D.y>=2003)]; D=D[~((D['set']=='us2009')&(D.y<2009))&~((D['set']=='us2015')&(D.y<2015))]
D['per']=np.where(D.y<2009,'03-08',np.where(D.y<2015,'09-14','15-20'))
g=D.groupby('d'); day=pd.DataFrame({c:g[c].mean() for c in ['day5','day1','loc','rsi','pull','vol','gap','d52','ap','run','atrr']}); day['n']=g.size(); day['tb']=g.tb.first(); day['per']=g.per.first()
X=D[(D.tb>=1.5)&(D.mom>=20)].sort_values(['d','mom'],ascending=[True,False]).groupby('d').head(8).copy()
for c in day.columns.drop(['per','tb']): X['M_'+c]=X.d.map(day[c])
# how many busy days in a row
bd=np.array(sorted(D.d[D.tb>=1.5].unique())); streak={}; 
for i,d in enumerate(bd): streak[d]=streak.get(bd[i-1],0)+1 if i and d-bd[i-1]<=3 else 1
X['streak']=X.d.map(streak)
def ln(x): f=x[x.fill==1]; return f"{x.d.nunique():4d} days {len(f):4d} fills {100*(f.R>0).mean():3.0f}% {f.R.mean():+.3f}R" 
for c in ['tb','streak']+['M_'+c for c in day.columns.drop(['per','tb'])]:
    print(c); q=X.groupby('d')[c].first(); e=np.unique(np.quantile(q,[0,.2,.4,.6,.8,1]))
    for a,b in zip(e[:-1],e[1:]):
        h=X[(X[c]>=a)&((X[c]<b)|(b==e[-1]))]; print(f"   {a:7.2f}..{b:7.2f} {ln(h)}  ",' '.join(f"{p} {k.R.mean():+.3f}" for p,k in h[h.fill==1].groupby('per')))

import numpy as np, pandas as pd, tvfut
from feat import table; from dayf import add
F=tvfut.load(); D0,P,t=F['CME_MINI:ES1!']; b0=pd.Timestamp('2001-01-01'); es=pd.Series(P,index=b0+pd.to_timedelta(D0,'D')); es=es[~es.index.duplicated(keep='last')]; es=es[es.index.dayofweek<5]
# joined-up prices sit below real ones in early years: use changes against the level, fine for swings
ch=es.diff()/es.shift(1); M=pd.DataFrame({'rv10':ch.rolling(10).std()*np.sqrt(252)*100,'rv20':ch.rolling(20).std()*np.sqrt(252)*100,'rv60':ch.rolling(60).std()*np.sqrt(252)*100,'es5':es/es.shift(5)*100-100,'es1':ch*100,'es20':es/es.shift(20)*100-100,'es200':es/es.rolling(200).mean()*100-100,'hi':es/es.rolling(252).max()*100-100})
M.to_pickle('mkt.pkl')
D=add(table(['feat_a.txt'])); D=D[(D.y>=2003)]; D=D[~((D['set']=='us2009')&(D.y<2009))&~((D['set']=='us2015')&(D.y<2015))]; D['per']=np.where(D.y<2009,'03-08',np.where(D.y<2015,'09-14','15-20'))
for c in M: D[c]=M[c].reindex(D.date,method='ffill').values
X=D[(D.tb>=1.5)&(D.mom>=20)].sort_values(['d','mom'],ascending=[True,False]).groupby('d').head(8)
def ln(x): f=x[x.fill==1]; return f"{x.d.nunique():4d} days {len(f):4d} fills {100*(f.R>0).mean():3.0f}% {f.R.mean():+.3f}R" 
for c in list(M)+['streak','M_ap','n']:
    print(c); q=X.groupby('d')[c].first(); e=np.unique(np.quantile(q,[0,.1,.2,.4,.6,.8,.9,1]))
    for a,b in zip(e[:-1],e[1:]):
        h=X[(X[c]>=a)&((X[c]<b)|(b==e[-1]))]; print(f"   {a:7.2f}..{b:7.2f} {ln(h)}  ",' '.join(f"{p} {k.R.mean():+.3f}({len(k)})" for p,k in h[h.fill==1].groupby('per')))

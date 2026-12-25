# Does selling index futures against the dips (from the first close after the fill to the exit) make them steadier?
import numpy as np, pandas as pd, tvfut
from feat import table
from dayf import add
A=table(['feat_a.txt']); C=table(['feat_b.txt'],cache='feat_oos.pkl'); D=pd.concat([A,C[C.set=='us2021'] if False else C[C['set']=='us2021']],ignore_index=True)
D=D[~((D['set']=='us2003')&(D.y<2003))&~((D['set']=='us2009')&(D.y<2009))&~((D['set']=='us2015')&(D.y<2015))&~((D['set']=='us2021')&(D.y<2021))]
F=tvfut.load(); b0=pd.Timestamp('2001-01-01')
def ser(k): d,P,t=F[k]; s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; return s[s.index.dayofweek<5]
ES=ser('CME_MINI:ES1!'); NQ=ser('CME_MINI:NQ1!')
X=D[(D.tb>=1.5)&(D.mom>=20)].sort_values(['d','mom'],ascending=[True,False]).groupby('d').head(5); T=X[X.fill==1].copy()
wd=lambda s,k: s+pd.offsets.BDay(k)
T['fd']=T.date+pd.offsets.BDay(1); T['xd']=T.date+pd.to_timedelta(T.h,'D')
def ix(s,d): return s.reindex(d,method='ffill').values
for nm,s in (('ES',ES),('NQ',NQ)):
    a,b=ix(s,T.fd),ix(s,T.xd); T['i'+nm]=(b/a-1)*100; T.loc[T.xd<=T.fd,'i'+nm]=0
u=3*T.ap/(1-T.ap/100)
print('trades',len(T),'| R per trade',round(T.R.mean(),3),'sd',round(T.R.std(),3)); 
for p,g in T.groupby(np.where(T.y<2009,'03-08',np.where(T.y<2015,'09-14',np.where(T.y<2021,'15-20','21-26')))):
    uu=3*g.ap/(1-g.ap/100); print(p,len(g),'index move over the trade',round(g.iES.mean(),2),'%  corr of result with index',round(np.corrcoef(g.r,g.iES)[0,1],2),'beta',round(np.cov(g.r,g.iES)[0,1]/g.iES.var(),2),end=' | ')
    for b in (0,.5,1,1.5):
        r=(np.minimum(g.r,25)-.3-b*g.iES-.02*(b>0))/uu; print(f'hedge {b}: {r.mean():+.3f}R sd {r.std():.2f} ratio {r.mean()/r.std():.3f}',end=' ')
    print()
# all trades open at the same time move together: compare weekly sums
w=T.set_index('xd'); 
for b in (0,.5,1,1.5):
    r=((np.minimum(w.r,25)-.3-b*w.iES)/(3*w.ap/(1-w.ap/100))).resample('W').sum(); print('weekly sums, hedge',b,': mean',round(r.mean(),3),'sd',round(r.std(),2),'yearly Sharpe',round(r.mean()/r.std()*np.sqrt(52),2),'worst weeks',np.round(np.sort(r.values)[:4],1))

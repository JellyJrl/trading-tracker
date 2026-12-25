# "Basis momentum" (Boons and Prado 2019): raw materials whose nearest contract has beaten the next one over the past year keep doing better. And carry measured the same way
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvfut
b0=pd.Timestamp('2001-01-01')
def tab(path):
    X={}
    for k,(d,P,t) in tvfut.load(path).items():
        s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
    return pd.DataFrame(X).sort_index()
A,B=tab('tvfut/fut_ticks.txt'),tab('tvfut/fut2_ticks.txt'); cal=A['CME_MINI:ES1!'].dropna().index; roots=[c[:-2] for c in B if c[:-2]+'1!' in A]; P1=A[[r+'1!' for r in roots]].reindex(cal).ffill(limit=3); P2=B[[r+'2!' for r in roots]].reindex(cal).ffill(limit=3); P1.columns=P2.columns=roots
d1,d2=P1.diff(),P2.diff(); sd=d1.ewm(span=60,min_periods=40).std(); Z1=(d1/sd.shift(1)).clip(-10,10); Z2=(d2/sd.shift(1)).clip(-10,10); print(len(roots),'raw materials; typical correlation of the two contracts',round(np.nanmedian([Z1[r].corr(Z2[r]) for r in roots]),3))
us=[r for r in roots if r.split(':')[0] in ('NYMEX','COMEX','CBOT','CME')]
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(r):
    o=[]
    for a,b in per: y=r[a:b].dropna(); o.append(f"{y.mean()/y.std()*16:+.2f}" if len(y)>250 and y.std()>0 else '  -  ')
    return ' '.join(o)
me=pd.Series(cal,index=cal).groupby([cal.year,cal.month]).transform('max')==cal
def run(sig,Z,cols,cost=.02,monthly=True,top=None):
    s=sig[cols]; r=s.rank(axis=1,pct=True); w=(r-r.mean(axis=1).values[:,None])*2
    if top: k=s.rank(axis=1); n=s.notna().sum(axis=1); w=(k.gt(n.values[:,None]-top)*1.-(k<=top)*1.)
    if monthly: w=w.where(np.repeat(me.values[:,None],w.shape[1],axis=1)).ffill()
    w=w.div(w.abs().sum(axis=1).replace(0,np.nan),axis=0).fillna(0); x=(w.shift(1)*Z[cols]).sum(axis=1)-(w-w.shift(1)).abs().sum(axis=1).shift(1).fillna(0)*cost; return x.where(w.shift(1).abs().sum(axis=1)>0)
print('Sharpe 2003-10, 2011-17, 2018-26, all')
for n in (60,120,250):
    bm=(Z1-Z2).rolling(n,min_periods=int(n*.8)).sum(); mom=Z1.rolling(n,min_periods=int(n*.8)).sum()
    for nm,c in (('all '+str(len(roots)),roots),('US exchanges '+str(len(us)),us)): print(f'basis momentum, {n} days'.ljust(28),nm.ljust(18),'nearest contract',sh(run(bm,Z1,c)),'| spread between the two',sh(run(bm,Z1-Z2,c,cost=.04)),'| three best against three worst',sh(run(bm,Z1,c,top=3)),'| plain momentum',sh(run(mom,Z1,c)))
sp=(d1-d2).rolling(20).sum()  # what the nearest contract lost against the next one
for n in (1,5,20):
    bm=(Z1-Z2).rolling(250,min_periods=200).sum(); r=[]
    x=run(bm.shift(n),Z1,roots); print(f'basis momentum 250 days, acted on {n} days later',sh(x),'by year',(x.groupby(x.index.year).sum()).round(0).dropna().astype(int).to_dict())

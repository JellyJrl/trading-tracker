# Flows that repeat: pension funds putting 60/40 back in balance at month end, currency hedges, option expiry weeks, days before holidays
import numpy as np, pandas as pd, tvfut
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k,(d,P,t) in F.items():
    s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-06-01']; cal=P['CME_MINI:ES1!'].dropna().index; P=P.reindex(cal).ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std().shift(1); Z=(dP/sd).clip(-8,8)
d=cal; ym=pd.Series(d.year*12+d.month,index=d); k=ym.groupby(ym).cumcount(); left=ym.groupby(ym).cumcount(ascending=False)
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(x):
    o=[]
    for a,b in per: y=x[a:b].dropna(); n=int(b)-int(a)+1; o.append(f"{y.sum()/n/np.sqrt((y**2).sum()/n):+.2f}" if (y!=0).sum()>5 else '  -  ')
    return ' '.join(o)
es,zn=Z['CME_MINI:ES1!'],Z[['CBOT:ZF1!','CBOT:ZN1!','CBOT:ZB1!']].mean(axis=1)
cs=es.groupby(ym).cumsum(); cb=zn.groupby(ym).cumsum(); gap=(cs-cb)            # how far shares have run ahead of bonds this month, in daily swings
g1=gap.shift(1); same=(ym==ym.shift(1)); 
print('Sharpe 2003-10, 2011-17, 2018-26, all')
for n in (3,4,5,6):
    m=(left<n)&same; print(f'last {n} days: shares against the gap ',sh((-np.sign(g1)*es).where(m)),'| bonds with the gap',sh((np.sign(g1)*zn).where(m)),'| both',sh((np.sign(g1)*(zn-es)/1.4).where(m)))
    big=g1.abs()>3; print(f'          only when the gap is over 3 swings: shares',sh((-np.sign(g1)*es).where(m&big)),'| bonds',sh((np.sign(g1)*zn).where(m&big)))
pg=gap.groupby(ym).last().shift(1); prev=ym.map(pg)      # last month's final gap
for n in (1,2,3,5): m=(k<n); print(f'first {n} days, back again: shares with last month\'s gap',sh((np.sign(prev)*es).where(m)),'| bonds against it',sh((-np.sign(prev)*zn).where(m)))
fx=Z[['CME:6E1!','CME:6B1!','CME:6A1!','CME:6C1!','CME:6J1!','CME:6S1!']]; mes=cs.shift(1)
for n in (1,2,3): m=(left<n)&same; print(f'last {n} days: other currencies up if US shares rose this month',sh((np.sign(mes)*fx.mean(axis=1)*1.5).where(m)),'| euro only',sh((np.sign(mes)*fx['CME:6E1!']).where(m)))
# third Friday week
fri3=[x for x in d if x.dayofweek==4 and 15<=x.day<=21]; wk=pd.Series(False,index=d)
for f in fri3: wk[(d>f-pd.Timedelta(days=5))&(d<=f)]=True
print('week of the third Friday: S&P',sh(es.where(wk)),'| Nasdaq',sh(Z['CME_MINI:NQ1!'].where(wk)),'| other weeks S&P',sh(es.where(~wk)))
wk2=pd.Series(False,index=d)
for f in fri3: wk2[(d>f)&(d<=f+pd.Timedelta(days=7))]=True
print('week after the third Friday: S&P',sh(es.where(wk2)))
nx=pd.Series(d,index=d).shift(-1); gapd=(nx-pd.Series(d,index=d)).dt.days; exp=np.where(d.dayofweek==4,3,1); pre=pd.Series((gapd.values>exp),index=d); post=pre.shift(1,fill_value=False)
print('day before a holiday: S&P',sh(es.where(pre)),' day after',sh(es.where(post)),' count a year',round(pre.sum()/24.5,1))

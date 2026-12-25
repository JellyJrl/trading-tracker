# Rebalancing pressure (Harvey, Mazzoleni, Melone 2025): funds near 60/40 sell what has run ahead. "Threshold" = whenever weights drift too far, "calendar" = at the month end
import numpy as np, pandas as pd, tvfut
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k,(d,P,t) in F.items():
    s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-06-01']; cal=P['CME_MINI:ES1!'].dropna().index; P=P.reindex(cal).ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std().shift(1); Z=(dP/sd).clip(-8,8); R=(dP/P.shift(1))
d=cal; ym=pd.Series(d.year*12+d.month,index=d); k=ym.groupby(ym).cumcount(); left=ym.groupby(ym).cumcount(ascending=False)
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(x):
    o=[]
    for a,b in per: y=x[a:b].dropna(); n=int(b)-int(a)+1; o.append(f"{y.sum()/n/np.sqrt((y**2).sum()/n):+.2f}")
    return ' '.join(o)
rs,rb=R['CME_MINI:ES1!'].fillna(0).values,R['CBOT:ZN1!'].fillna(0).values; es=Z['CME_MINI:ES1!']; zn=Z['CBOT:ZN1!']; pair=(es-zn)/1.4
def thr(delta):
    w=.6; out=np.zeros(len(rs)); reb=False
    for i in range(len(rs)):
        if reb: w=.6
        a=w*(1+rs[i]); w=a/(a+(1-w)*(1+rb[i])); out[i]=w-.6; reb=abs(w-.6)>=delta
    return out
T=np.mean([thr(x/1000) for x in range(0,26)],axis=0); T=pd.Series(T,index=d); t1=T.shift(1); s1=t1/t1.abs().rolling(250,min_periods=60).mean()
print('threshold signal, next day. S&P against it',sh(-np.sign(t1)*es),'| scaled',sh(-s1.clip(-3,3)*es),'| bonds with it',sh(s1.clip(-3,3)*zn),'| pair',sh(-s1.clip(-3,3)*pair))
for q in (1,1.5,2): m=s1.abs()>q; print(f'   only when the pressure is over {q}x normal: S&P',sh((-np.sign(t1)*es).where(m)),f'({m.mean()*252:.0f} days a year)')
# calendar signal: drift since the last month end
w=np.zeros(len(rs)); x=.6; y=ym.values
for i in range(len(rs)):
    if i and y[i]!=y[i-1]: x=.6
    a=x*(1+rs[i]); x=a/(a+(1-x)*(1+rb[i])); w[i]=x-.6
C=pd.Series(w,index=d); c1=C.shift(1); same=ym==ym.shift(1); cs=(c1/c1.abs().rolling(250,min_periods=60).mean()).clip(-3,3)
for n in (3,4,5,6,7): m=(left<n)&same; print(f'calendar, last {n} days: S&P sign',sh((-np.sign(c1)*es).where(m)),'| scaled',sh((-cs*es).where(m)),'| Nasdaq',sh((-np.sign(c1)*Z["CME_MINI:NQ1!"]).where(m)),'| Dax',sh((-np.sign(c1)*Z["EUREX:FDAX1!"]).where(m)),'| Russell',sh((-np.sign(c1)*Z["CME_MINI:RTY1!"]).where(m)),'| Nikkei',sh((-np.sign(c1)*Z["CME:NKD1!"]).where(m)))
last=ym.map(C.groupby(ym).last().shift(1))
for n in (1,2,3,4,5,7): m=k<n; print(f'new month, first {n} days: S&P with last month',sh((np.sign(last)*es).where(m)),'| Nasdaq',sh((np.sign(last)*Z["CME_MINI:NQ1!"]).where(m)),'| Russell',sh((np.sign(last)*Z["CME_MINI:RTY1!"]).where(m)))
m=(left>=5)&(k>=5); print('middle of the month, against the drift so far',sh((-np.sign(c1)*es).where(m)))

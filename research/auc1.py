# Bond auctions: prices sag before the ten and thirty year sales (second week of the month) and recover after them (Lou, Yan, Zhang 2013). The ten year is sold around the second Wednesday
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvfut
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k in ('CBOT:ZT1!','CBOT:ZF1!','CBOT:ZN1!','CBOT:ZB1!','CME_MINI:ES1!'):
    d,P,t=F[k]; s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-06-01']; cal=P['CME_MINI:ES1!'].dropna().index; P=P.reindex(cal).ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std().shift(1); Z=(dP/sd).clip(-8,8)
w2=[x for x in cal if x.dayofweek==2 and 8<=x.day<=14]; ix={x:i for i,x in enumerate(cal)}; rel=np.full(len(cal),99)
for x in w2:
    i=ix[x]
    for j in range(-7,11):
        if 0<=i+j<len(cal): rel[i+j]=j
rel=pd.Series(rel,index=cal); per=[('2003','2008'),('2009','2017'),('2018','2026'),('2003','2026')]
def sh(x):
    o=[]
    for a,b in per: y=x[a:b].dropna(); n=int(b)-int(a)+1; o.append(f"{y.sum()/n/np.sqrt((y**2).sum()/n):+.2f}")
    return ' '.join(o)
for m in ('CBOT:ZF1!','CBOT:ZN1!','CBOT:ZB1!'):
    z=Z[m]; print(m)
    for a,b in per: print('  ',a,b,' '.join(f"{j:+d}:{z[a:b][rel[a:b]==j].mean():+.2f}" for j in range(-7,11)))
    print('   short 5 days to the sale',sh((-z).where((rel>=-4)&(rel<=0))),'| long 5 days after',sh(z.where((rel>=2)&(rel<=6))),'| both',sh((z*np.where(rel>=2,1,-1)).where(((rel>=-4)&(rel<=0))|((rel>=2)&(rel<=6)))))

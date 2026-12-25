# Shares around the month end, day by day, and the "dash for cash" pattern (Etula and others 2020): weak from day -8 to -4, strong from -3 to +3
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvfut
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k,(d,P,t) in F.items():
    s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-06-01']; cal=P['CME_MINI:ES1!'].dropna().index; P=P.reindex(cal).ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std().shift(1); Z=(dP/sd).clip(-8,8)
d=cal; ym=pd.Series(d.year*12+d.month,index=d); k=ym.groupby(ym).cumcount(); left=ym.groupby(ym).cumcount(ascending=False)
pos=pd.Series(np.where(left<=9,-(left+1),k+1),index=d); per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(x):
    o=[]
    for a,b in per: y=x[a:b].dropna(); n=int(b)-int(a)+1; o.append(f"{y.sum()/n/np.sqrt((y**2).sum()/n):+.2f}")
    return ' '.join(o)
G={'S&P':['CME_MINI:ES1!'],'US shares':['CME_MINI:ES1!','CME_MINI:NQ1!','CBOT_MINI:YM1!'],'Europe':['EUREX:FDAX1!','EUREX:FESX1!','ICEEUR:Z1!'],'Asia':['CME:NKD1!','HKEX:HSI1!','ASX24:AP1!']}
for g,c in G.items():
    z=Z[c].mean(axis=1); print(g)
    for a,b in per: q=z[a:b]; p=pos[a:b]; print('  ',a,b,' '.join(f"{j:+d}:{q[p==j].mean():+.2f}" for j in list(range(-10,0))+list(range(1,9))))
    print('   short -8..-4',sh((-z).where((pos>=-8)&(pos<=-4))),'| long -3..+3',sh(z.where((pos>=-3)&(pos<=3))),'| both',sh((z*np.where((pos>=-3)&(pos<=3),1,-1)).where(((pos>=-8)&(pos<=3)))))
# after a strong or weak month so far, on the days before the window we use
es=Z['CME_MINI:ES1!']; zn=Z['CBOT:ZN1!']; gap=(es-zn).groupby(ym).cumsum().shift(1).where(ym==ym.shift(1))
print('S&P against the gap, by day of month position:',' '.join(f"{j:+d}:{(-np.sign(gap)*es)[pos==j].mean():+.3f}" for j in list(range(3,9))+list(range(-10,0))))
for a,b in per[:3]: print('   ',a,b,' '.join(f"{j:+d}:{(-np.sign(gap)*es)[a:b][pos[a:b]==j].mean():+.2f}" for j in list(range(3,9))+list(range(-10,0))))

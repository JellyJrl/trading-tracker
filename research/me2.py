# Is the month-end giveback wider than the S&P? Every market against its own month so far, and against bonds
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvfut
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k,(d,P,t) in F.items():
    s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-06-01']; cal=P['CME_MINI:ES1!'].dropna().index; P=P.reindex(cal).ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std().shift(1); Z=(dP/sd).clip(-8,8)
d=cal; ym=pd.Series(d.year*12+d.month,index=d); k=ym.groupby(ym).cumcount(); left=ym.groupby(ym).cumcount(ascending=False); same=ym==ym.shift(1)
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(x):
    o=[]
    for a,b in per: y=x[a:b].dropna(); y=y; n=int(b)-int(a)+1; q=(y**2).sum(); o.append(f"{y.sum()/n/np.sqrt(q/n):+.2f}" if q>0 and len(y)>30 else '  -  ')
    return ' '.join(o)
zn=Z['CBOT:ZN1!']; m5=(left<5)&same
C=Z.groupby(ym).cumsum(); own=C.shift(1); lead=C.sub(C['CBOT:ZN1!'],axis=0).shift(1)
print('last 5 days: against its own month | against its lead over US bonds | always long')
for c in Z.columns: print(c.ljust(16),sh((-np.sign(own[c])*Z[c]).where(m5)),'|',sh((-np.sign(lead[c])*Z[c]).where(m5)),'|',sh(Z[c].where(left<5)))
G={'US shares':['CME_MINI:ES1!','CME_MINI:NQ1!','CBOT_MINI:YM1!','CME_MINI:RTY1!'],'other shares':['EUREX:FDAX1!','EUREX:FESX1!','EURONEXT:FCE1!','ICEEUR:Z1!','CME:NKD1!','HKEX:HSI1!','ASX24:AP1!'],'currencies':['CME:6E1!','CME:6B1!','CME:6J1!','CME:6A1!','CME:6C1!','CME:6S1!','CME:6N1!','CME:6M1!'],'metals':['COMEX:GC1!','COMEX:SI1!','COMEX:HG1!','NYMEX:PL1!'],'energy':['NYMEX:CL1!','ICEEUR:BRN1!','NYMEX:NG1!','NYMEX:RB1!','NYMEX:HO1!'],'farm':['CBOT:ZC1!','CBOT:ZW1!','CBOT:ZS1!','ICEUS:SB1!','ICEUS:KC1!','ICEUS:CC1!','ICEUS:CT1!']}
for g,c in G.items():
    c=[x for x in c if x in Z]; print(g.ljust(14),'own month',sh((-np.sign(own[c])*Z[c]).mean(axis=1).where(m5)),'| lead over bonds',sh((-np.sign(lead[c])*Z[c]).mean(axis=1).where(m5)))

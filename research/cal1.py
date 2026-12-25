# Calendar habits in futures: month ends in bonds, turn of the month in shares, days of the week. Return per unit of that market's own daily swing, so every market counts the same
import numpy as np, pandas as pd, tvfut
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k,(d,P,t) in F.items():
    s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-06-01'].ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std().shift(1); Z=(dP/sd).clip(-8,8)
d=P.index; ym=pd.Series(d.year*12+d.month,index=d); k=ym.groupby(ym).cumcount(); left=ym.groupby(ym).cumcount(ascending=False)
G={'US bonds':['CBOT:ZT1!','CBOT:ZF1!','CBOT:ZN1!','CBOT:ZB1!'],'EU bonds':['EUREX:FGBL1!','EUREX:FGBM1!','EUREX:FGBS1!','ICEEUR:R1!'],'US shares':['CME_MINI:ES1!','CME_MINI:NQ1!','CBOT_MINI:YM1!','CME_MINI:RTY1!'],'other shares':['EUREX:FDAX1!','EUREX:FESX1!','ICEEUR:Z1!','CME:NKD1!','HKEX:HSI1!','ASX24:AP1!'],'currencies':['CME:6E1!','CME:6B1!','CME:6J1!','CME:6A1!','CME:6C1!','CME:6S1!'],'gold':['COMEX:GC1!'],'silver':['COMEX:SI1!'],'copper':['COMEX:HG1!'],'oil':['NYMEX:CL1!','ICEEUR:BRN1!'],'gas':['NYMEX:NG1!'],'grains':['CBOT:ZC1!','CBOT:ZW1!','CBOT:ZS1!']}
per=[('2003','2010'),('2011','2017'),('2018','2026')]
def line(z,m):
    o=[]
    for a,b in per: x=z[a:b][m[a:b].astype(bool)]; yrs=(int(b)-int(a)+1); o.append(f"{x.mean():+.3f} (Sh {x.sum()/yrs/np.sqrt((x**2).sum()/yrs):+.2f})")
    return ' | '.join(o)
print('average move per day in swings, and yearly Sharpe of holding only then; 2003-10 | 2011-17 | 2018-26')
for g,c in G.items():
    z=Z[[x for x in c if x in Z]].mean(axis=1); z=z/z.rolling(250,min_periods=60).std().shift(1)
    print(g); print('   always        ',line(z,pd.Series(True,index=d)))
    for nm,m in {'last 5 days':left<=4,'last 3 + first 1':(left<=2)|(k<=0),'last 4 + first 3':(left<=3)|(k<=2),'days 2-6':(k>=1)&(k<=5),'mid month 8-14':(k>=7)&(k<=13)}.items(): print('   '+nm.ljust(14),line(z,m))
    print('   weekdays M-F  ',' '.join(f"{'MTWTF'[w]}{line(z,pd.Series(d.dayofweek==w,index=d))}" for w in range(5)))

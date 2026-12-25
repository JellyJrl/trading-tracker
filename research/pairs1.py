# Related markets that drift apart: do they come back together? Futures, daily closes, each side the same risk, the gap measured against its own 60 or 120 days
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvfut
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k,(d,P,t) in F.items():
    s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
print(sorted(X)); P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-06-01']; cal=P['CME_MINI:ES1!'].dropna().index; P=P.reindex(cal).ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std().shift(1); Z=(dP/sd).clip(-8,8)
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(r):
    o=[]
    for a,b in per: y=r[a:b].dropna(); o.append(f"{y.mean()/y.std()*16:+.2f}" if len(y)>250 and y.std()>0 else '  -  ')
    return ' '.join(o)
pairs=[('NYMEX:CL1!','ICEEUR:BRN1!'),('NYMEX:CL1!','NYMEX:RB1!'),('NYMEX:CL1!','NYMEX:HO1!'),('COMEX:GC1!','COMEX:SI1!'),('COMEX:GC1!','NYMEX:PL1!'),('NYMEX:PL1!','NYMEX:PA1!'),('CBOT:ZC1!','CBOT:ZW1!'),('CBOT:ZC1!','CBOT:ZS1!'),('CBOT:ZW1!','CBOT:KE1!'),('CBOT:ZS1!','CBOT:ZM1!'),('CBOT:ZS1!','CBOT:ZL1!'),('CBOT:ZM1!','CBOT:ZL1!'),('CBOT:ZN1!','CBOT:ZT1!'),('CBOT:ZN1!','CBOT:ZB1!'),('CBOT:ZN1!','EUREX:FGBL1!'),('EUREX:FGBL1!','ICEEUR:R1!'),('CME_MINI:ES1!','CME_MINI:NQ1!'),('CME_MINI:ES1!','CBOT_MINI:YM1!'),('CME_MINI:ES1!','CME_MINI:RTY1!'),('EUREX:FDAX1!','EUREX:FESX1!'),('EUREX:FDAX1!','ICEEUR:Z1!'),('CME:6A1!','CME:6C1!'),('CME:6E1!','CME:6S1!'),('CME:6E1!','CME:6B1!'),('CME:6A1!','CME:6N1!'),('CME:LE1!','CME:GF1!'),('CME:LE1!','CME:HE1!'),('COMEX:HG1!','COMEX:SI1!'),('COMEX:HG1!','CME:6A1!')]
pairs=[p for p in pairs if p[0] in Z and p[1] in Z]
def one(a,b,n,cost=.02,wait=0):
    beta=1.0; x=(Z[a]-beta*Z[b]); v=x.ewm(span=120,min_periods=60).std().shift(1); x=x/v; L=x.fillna(0).cumsum(); z=(L-L.rolling(n).mean())/L.rolling(n).std(); pos=(-z/2).clip(-1,1).where(z.abs()>.5,0).shift(1+wait).fillna(0); return pos*x-cost/v*(pos-pos.shift(1).fillna(0)).abs()
print(len(pairs),'pairs. Sharpe 2003-10, 2011-17, 2018-26, all')
for n in (10,20,60,120):
    R=pd.DataFrame({p:one(*p,n) for p in pairs}); print(f'{n:3d} days, all pairs together',sh(R.mean(axis=1)),'| one day later',sh(pd.DataFrame({p:one(*p,n,wait=1) for p in pairs}).mean(axis=1)))
R=pd.DataFrame({p:one(*p,20) for p in pairs})
for p in pairs: print(f'   {p[0]} / {p[1]}'.ljust(40),sh(R[p]),'| trend instead',sh(-one(*p,120,cost=-.02)))
print('no costs at all:'); 
for n in (10,20,60,120): print(f'{n:3d} days',sh(pd.DataFrame({p:one(*p,n,cost=0) for p in pairs}).mean(axis=1)),'| one day later',sh(pd.DataFrame({p:one(*p,n,cost=0,wait=1) for p in pairs}).mean(axis=1)))
for p in (('CBOT:ZN1!','EUREX:FGBL1!'),('COMEX:HG1!','CME:6A1!'),('CME:6A1!','CME:6C1!')): print(p,'acted on at once',sh(one(*p,20)),'| a day later',sh(one(*p,20,wait=1)))

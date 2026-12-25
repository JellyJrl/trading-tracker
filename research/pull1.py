# Pullbacks inside a trend, in futures: buy a 3-day dip while the market is above its 200-day average (sell a 3-day pop while below), hold until it bounces or 5 days pass
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvfut
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k,(d,P,t) in F.items():
    s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-01-02']; cal=P['CME_MINI:ES1!'].dropna().index; P=P.reindex(cal).ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std(); Z=(dP/sd.shift(1)).clip(-8,8)
G={'shares':['CME_MINI:ES1!','CME_MINI:NQ1!','CBOT_MINI:YM1!','CME_MINI:RTY1!','EUREX:FDAX1!','EUREX:FESX1!','ICEEUR:Z1!','CME:NKD1!','HKEX:HSI1!','ASX24:AP1!','EURONEXT:FCE1!'],'bonds':['CBOT:ZT1!','CBOT:ZF1!','CBOT:ZN1!','CBOT:ZB1!','EUREX:FGBL1!','EUREX:FGBM1!','ICEEUR:R1!','EUREX:FBTP1!'],'currencies':['CME:6E1!','CME:6B1!','CME:6J1!','CME:6A1!','CME:6C1!','CME:6S1!','CME:6N1!','CME:6M1!'],'metals':['COMEX:GC1!','COMEX:SI1!','COMEX:HG1!','NYMEX:PL1!','NYMEX:PA1!'],'energy':['NYMEX:CL1!','ICEEUR:BRN1!','NYMEX:RB1!','NYMEX:HO1!','NYMEX:NG1!'],'farm':['CBOT:ZC1!','CBOT:ZW1!','CBOT:KE1!','CBOT:ZS1!','CBOT:ZM1!','CBOT:ZL1!','CME:LE1!','CME:HE1!','CME:GF1!','ICEUS:SB1!','ICEUS:KC1!','ICEUS:CC1!','ICEUS:CT1!']}
G={g:[c for c in v if c in P] for g,v in G.items()}; per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(r):
    o=[]
    for a,b in per: y=r[a:b].dropna(); o.append(f"{y.mean()/y.std()*16:+.2f}" if len(y)>250 and y.std()>0 else '  -  ')
    return ' '.join(o)
def rule(c,k=3,dip=1.5,ma=200,hold=5,wait=0,cost=.02,side='both'):
    p=P[c].values; s=sd[c].values; m=P[c].rolling(ma).mean().values; z=Z[c].values; n=len(p); pos=np.zeros(n); q=0; t=0; e=0
    mv=np.full(n,np.nan); mv[k:]=(p[k:]-p[:-k])/s[k:]/np.sqrt(k)
    for i in range(ma,n):
        if q:
            t+=1
            if (q>0 and z[i]>0.5) or (q<0 and z[i]<-0.5) or t>=hold: q=0
        if not q and mv[i]==mv[i] and m[i]==m[i]:
            if p[i]>m[i] and mv[i]<=-dip and side!='short': q=1; t=0
            elif p[i]<m[i] and mv[i]>=dip and side!='long': q=-1; t=0
        pos[i]=q
    x=pd.Series(pos,index=cal).shift(1+wait).fillna(0); return x*Z[c].fillna(0)-cost/2*(x-x.shift(1).fillna(0)).abs()*2, x
print('Sharpe 2003-10, 2011-17, 2018-26, all')
for g,v in list(G.items())+[('everything',sum(G.values(),[]))]:
    o=[]
    for kw in (dict(),dict(dip=2),dict(k=5),dict(side='long'),dict(wait=1)): R=pd.DataFrame({c:rule(c,**kw)[0] for c in v}); o.append(sh(R.mean(axis=1)))
    print(g.ljust(12),'dip 1.5:',o[0],'| dip 2:',o[1],'| 5-day dip:',o[2],'| buys only:',o[3],'| a day later:',o[4])

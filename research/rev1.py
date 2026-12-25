# Share indexes: do laggards catch up? Closing times differ between countries, so also with a day's wait and inside groups that close together
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvbook as T
T.use(T.PT); P=T.PT; dP=P.diff(); sd=dP.ewm(span=35,min_periods=20).std(); Z=(dP/sd.shift(1)).clip(-12,12)
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(r):
    o=[]
    for a,b in per: y=r[a:b].dropna(); o.append(f"{y.mean()/y.std()*16:+.2f}" if len(y)>200 and y.std()>0 else '  -  ')
    return ' '.join(o)
US=['SP500','NASDAQ','DOW','RUSSELL']; EU=['DAX','EUROSTX','CAC','FTSE100','AEX','SMI']; AS=['NIKKEI_OSE','HANG','SPI200']; ALL=US+EU+AS; WEST=US+EU
def xs(df,c): r=df[c].rank(axis=1,pct=True); return (r-r.mean(axis=1).values[:,None])*2
def run(sig,c,lag=1,cost=0.0):
    s=sig[c].where(P[c].notna()).fillna(0); r=(s.shift(lag)*Z[c]).sum(axis=1)-(s-s.shift(1)).abs().sum(axis=1).shift(lag)*cost; v=r.rolling(250,min_periods=100).std().shift(1); return (r/v*.01).where(np.isfinite(v))
print('Sharpe 2003-10, 2011-17, 2018-26, all. No costs. lag 1 = trade at the close, lag 2 = a day later')
for n in (1,3,5,10,20,60,120,250):
    S=-(P-P.shift(n))/(sd*np.sqrt(n)); print(f'{n}-day laggards'.ljust(18),' | '.join(f"{nm} {sh(run(xs(S,c),c,lag))}" for nm,c,lag in (('all',ALL,1),('all, day later',ALL,2),('US',US,1),('US, day later',US,2),('Europe',EU,1),('Europe, day later',EU,2))))
print(P[ALL].notna().sum().to_dict())
# which part of the one-day effect is the US moving after the others have closed
us=Z['SP500']; 
for c in ALL[1:]: 
    x=pd.concat([us.shift(1),Z[c]],axis=1).dropna(); print(c.ljust(11),'follows yesterday\'s S&P move: correlation',' '.join(f"{x[a:b].corr().iloc[0,1]:+.2f}" for a,b in per[:3]))

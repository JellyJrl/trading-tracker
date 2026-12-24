from fut import P,dP,CL,cls,m
import numpy as np, pandas as pd
raw={}
# percentage returns need the true price level: rebuild it from the end of the back-adjusted series using the last price
EQ=CL['Equity']
Q=P[EQ].copy(); sd20=dP[EQ].rolling(20).std()
lvl=Q.copy()
# adjusted futures: use price change over (adjusted price floored at 20% of its latest) - fine for the last 20 years of index futures
ret=(dP[EQ]/Q.shift(1)).clip(-.2,.2)
def rsi(p,n=2):
    d=p.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False,min_periods=n).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False,min_periods=n).mean(); return 100-100/(1+u/v)
R2=rsi(Q); S200=Q.rolling(200).mean(); S5=Q.rolling(5).mean()
def dips(lim=10,ex='sma5',trend=True,cols=EQ):
    A=Q[cols].values; r=R2[cols].values; t=(Q[cols]>S200[cols]).values if trend else np.ones(A.shape,bool); s5=S5[cols].values; pos=np.zeros(len(cols)); out=np.zeros(A.shape)
    for i in range(len(A)):
        x=A[i]>s5[i] if ex=='sma5' else r[i]>65
        pos=np.where((pos>0)&x,0,pos); pos=np.where((pos==0)&(r[i]<lim)&t[i],1,pos); out[i]=pos
    return pd.DataFrame(out,index=Q.index,columns=cols)
def go(pos,cost=0.0002,w=1.0):
    r=(pos.shift(1)*ret[pos.columns]*w).sum(axis=1)-(pos-pos.shift(1)).abs().sum(axis=1).shift(1)*cost*w; return r.fillna(0)
def line(nm,r):
    o=[]
    for a,b in (('2003-01-01','2024-03-28'),('2003-01-01','2012-12-31'),('2013-01-01','2017-12-31'),('2018-01-01','2024-03-28')): x=m(r,a,b); o.append(f"{100*x[0]:4.0f}% dd{100*x[1]:3.0f} Sh{x[2]:5.2f}")
    print(f"{nm:40s}",' | '.join(o))
for lim in (5,10,20):
    for ex in ('sma5','rsi'): line(f'SP500 rsi2<{lim} exit {ex}',go(dips(lim,ex,cols=['SP500'])))
line('NASDAQ rsi2<10',go(dips(10,cols=['NASDAQ']))); line('RUSSELL rsi2<10',go(dips(10,cols=['RUSSELL']))); line('DAX rsi2<10',go(dips(10,cols=['DAX'])))
line('16 indexes rsi2<10, 1/16 each',go(dips(10),w=1/16)); line('16 indexes rsi2<10 no trend filter',go(dips(10,trend=False),w=1/16)); line('16 indexes rsi2<20',go(dips(20),w=1/16))
us=['SP500','NASDAQ','DOW','RUSSELL']; line('4 US indexes rsi2<10, 1/4 each',go(dips(10,cols=us),w=1/4))
# turn of the month: long from the 4th last to the 3rd trading day
d=Q.index; ym=pd.Series(d.year*12+d.month,index=d); k=ym.groupby(ym).cumcount(); left=ym.groupby(ym).cumcount(ascending=False)
tom=((left<=3)|(k<=1)).astype(float)
for c in (['SP500'],['NASDAQ'],us,EQ): line('turn of month '+(c[0] if len(c)==1 else str(len(c))),go(pd.DataFrame({i:tom for i in c}),w=1/len(c)))
line('buy and hold SP500',go(pd.DataFrame({'SP500':pd.Series(1.0,index=d)}))); line('buy and hold NASDAQ',go(pd.DataFrame({'NASDAQ':pd.Series(1.0,index=d)})))
line('SP500 above 200-day',go((Q[['SP500']]>S200[['SP500']]).astype(float))); line('NASDAQ above 200-day',go((Q[['NASDAQ']]>S200[['NASDAQ']]).astype(float)))

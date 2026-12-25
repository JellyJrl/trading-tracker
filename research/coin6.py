# Coin legs for the account runs: same coins as the plan (Bitcoin plus XRP in 2018-19, Ether from 2020), bought in one go or in three thirds on different speeds. Sizes set at purchase and left alone, stop 10% under the entry
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, json
A=pd.read_pickle('coins_P.pkl'); P=A[['btc','eth','xrp']].copy(); z0=pd.Timestamp('1990-01-01')
def sig_sma(p,n): return (p>p.rolling(n).mean()).values
def sig_don(p,n):
    hi=p.rolling(n).max().values; lo=p.rolling(n).min().values; m=(hi+lo)/2; v=p.values; o=np.zeros(len(v),bool); s=False
    for i in range(len(v)): s=True if v[i]>=hi[i] else False if (s and v[i]<m[i]) else s; o[i]=s
    return o
def leg(p,sg,w,stop=.10,cost=.0015):
    """share of the account gained each day, position sized w of the account at purchase (account taken as flat between), closes only"""
    v=p.values; out=np.zeros(len(v)); on=False; e=0; q=0; wait=False
    for i in range(1,len(v)):
        if on:
            g=q*(v[i]/v[i-1]-1); out[i]+=g; q+=g
            if v[i]<=e*(1-stop): on=False; wait=True; out[i]-=q*cost/2
            elif not sg[i]: on=False; out[i]-=q*cost/2
        if not sg[i]: wait=False
        if not on and sg[i] and not wait: on=True; e=v[i]; q=w; out[i]-=q*cost/2
    return pd.Series(out,index=p.index)
def book(f,w):
    t=0
    for c,a,b in (('btc','2018-01-01','2026-12-31'),('xrp','2018-01-01','2019-12-31'),('eth','2020-01-01','2026-12-31')):
        p=P[c].dropna(); s=0
        for sg in f(p): s=s+leg(p[a:b],sg[p.index.get_indexer(p[a:b].index)],w/len(f(p)))
        t=t+s.reindex(pd.date_range('2018-01-01',P.index[-1]),fill_value=0)
    return t
V={'sma50':(lambda p:[sig_sma(p,50)],.25),'sma3':(lambda p:[sig_sma(p,n) for n in (20,50,100)],.25),'don3':(lambda p:[sig_don(p,n) for n in (20,50,100)],.25),'don3b':(lambda p:[sig_don(p,n) for n in (20,50,100)],.3),'don3c':(lambda p:[sig_don(p,n) for n in (20,50,100)],.375),'don20':(lambda p:[sig_don(p,20)],.25)}
for n,(f,w) in V.items():
    x=book(f,w); y=x['2018':'2026-05-20']; e=(1+y).cumprod(); print(n.ljust(8),w,f"{100*(e.iloc[-1]**(365/len(y))-1):.0f}% a year drop {100*(1-e/e.cummax()).max():.0f}% Sharpe {y.mean()/y.std()*np.sqrt(365):.2f}",' by year',(y.groupby(y.index.year).apply(lambda z:round(100*((1+z).prod()-1)))).to_dict())
    json.dump({int((i-z0).days):round(float(v),6) for i,v in x.items() if v!=0},open(f'leg_c_{n}.json','w'))

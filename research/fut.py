import numpy as np, pandas as pd, glob, os, sys
B='pst/data/futures/adjusted_prices_csv/'
CL={'Equity':'SP500 NASDAQ DOW RUSSELL DAX EUROSTX CAC FTSE100 NIKKEI HANG SPI200 IBEX AEX SMI FTSECHINAA SGX'.split(),
 'Bond':'US2 US5 US10 US30 BUND GILT'.split(),
 'FX':'EUR GBP JPY AUD CAD CHF NZD MXP SEK NOK ZAR PLN SGD CNH'.split(),
 'Metal':'GOLD SILVER PLAT PALLAD COPPER'.split(),
 'Energy':'CRUDE_W BRENT-LAST GAS_US'.split(),
 'Ags':'CORN WHEAT SOYBEAN SUGAR11'.split()}
X={}
for a,l in CL.items():
    for i in l:
        d=pd.read_csv(B+i+'.csv'); d['DATETIME']=pd.to_datetime(d.iloc[:,0]); s=d.groupby(d['DATETIME'].dt.normalize())[d.columns[1]].last(); X[i]=s[s.index.dayofweek<5]
P=pd.DataFrame(X); P=P[P.index>='1995-01-01'].ffill(limit=5)
dP=P.diff(); sd=dP.ewm(span=35,min_periods=20).std(); Z=dP/sd.shift(1)  # daily move in units of yesterday's volatility
Z=Z.clip(-12,12)
cls={i:a for a,l in CL.items() for i in l}
def ewmac(f):
    s=f*4; raw=(P.ewm(span=f,min_periods=s).mean()-P.ewm(span=s,min_periods=s).mean())/sd
    return (raw/raw.abs().expanding(250).mean().shift(1).mean(axis=1).to_frame().values).clip(-2,2) if False else (raw/{2:0.53,4:0.75,8:1.05,16:1.48,32:2.1,64:3.0}[f]*1.0).clip(-2,2)
def brk(n):
    hi=P.rolling(n,min_periods=n//2).max(); lo=P.rolling(n,min_periods=n//2).min(); return (4*(P-(hi+lo)/2)/(hi-lo)).ewm(span=max(1,n//4)).mean().clip(-2,2)
def sma(n): return np.sign(P-P.rolling(n,min_periods=n).mean())
def don(n):
    hi=P.rolling(n,min_periods=n).max().values; lo=P.rolling(n,min_periods=n).min().values; A=P.values; mid=(hi+lo)/2; pos=np.zeros(A.shape[1]); out=np.zeros(A.shape)
    for i in range(len(A)):
        a=A[i]; pos=np.where(a>=hi[i],1,np.where(a<=lo[i],-1,np.where((pos>0)&(a<mid[i]),0,np.where((pos<0)&(a>mid[i]),0,pos)))); pos=np.where(np.isnan(a),0,pos); out[i]=pos
    return pd.DataFrame(out,index=P.index,columns=P.columns)
def weights(cols):
    k=pd.Series({i:cls[i] for i in cols}); n=k.value_counts(); return pd.Series({i:1/len(n)/n[k[i]] for i in cols})
def port(sig,cols=None,long_only=False,cost=0.01,tgt=0.2,eqw=False):
    cols=cols or list(P.columns); s=sig[cols].where(P[cols].notna()); s=s.clip(lower=0) if long_only else s
    w=pd.Series(1/len(cols),index=cols) if eqw else weights(cols)
    live=P[cols].notna().astype(float); ww=live.mul(w,axis=1); ww=ww.div(ww.sum(axis=1),axis=0)
    pos=(s.fillna(0)*ww); r=(pos.shift(1)*Z[cols]).sum(axis=1)-(pos-pos.shift(1)).abs().sum(axis=1).shift(1)*cost
    v=r.rolling(250,min_periods=120).std().shift(1); lev=(tgt/np.sqrt(256)/v).clip(upper=60); return (r*lev).fillna(0),lev
def m(r,a,b):
    r=r[(r.index>=a)&(r.index<=b)]; e=(1+r).cumprod(); return e.iloc[-1]**(256/len(r))-1,(1-e/e.cummax()).max(),r.mean()/r.std()*16
def show(nm,r):
    o=[]
    for a,b in (('2003-01-01','2024-03-28'),('2003-01-01','2012-12-31'),('2013-01-01','2017-12-31'),('2018-01-01','2024-03-28')): x=m(r,a,b); o.append(f"{100*x[0]:4.0f}% dd{100*x[1]:3.0f} Sh{x[2]:5.2f}")
    print(f"{nm:34s}",' | '.join(o))
if __name__=='__main__':
    print(P.shape,P.notna().sum(axis=1).loc['2003-01-02'],P.notna().sum(axis=1).iloc[-1])
    for f in (8,16,32,64): show(f'ewmac {f}/{f*4}',port(ewmac(f))[0])
    for n in (20,40,80,160,320): show(f'breakout {n}',port(brk(n))[0])
    for n in (50,100,200): show(f'sma {n} sign',port(sma(n))[0])
    for n in (20,50,100,200): show(f'donchian {n} mid exit',port(don(n))[0])
    mix=(ewmac(16)+ewmac(32)+ewmac(64)+brk(40)+brk(80)+brk(160)+brk(320))/7; show('blend',port(mix)[0]); show('blend long only',port(mix,long_only=True)[0]); show('blend equal weight',port(mix,eqw=True)[0])
    for a,l in CL.items(): show('blend '+a,port(mix,l)[0])

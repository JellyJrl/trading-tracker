# The dip rules of dips_any.pine on price tables (days x tickers). C, O, H, L split-adjusted, V turnover in dollars.
import numpy as np, pandas as pd, datetime as dt
from numba import njit
@njit
def orders(O,H,L,C,V,ok,turn):
    """every setup: day, ticker, ATR %, six-month gain %, filled, result %, day closed (index), how it ended (1 target, 2 stop, 3 time, 4 prices ended), borrowed bar used"""
    n,m=C.shape; R=[]
    for j in range(m):
        idx=np.where(~np.isnan(C[:,j]))[0]
        if len(idx)<220: continue
        c=C[idx,j]; o=O[idx,j]; h=H[idx,j]; l=L[idx,j]; v=V[idx,j]; k=ok[idx,j]; N=len(idx)
        # Wilder averages as TradingView does them: first value is the plain average
        atr=np.full(N,np.nan); tr=np.empty(N); tr[0]=h[0]-l[0]
        for i in range(1,N): tr[i]=max(h[i]-l[i],abs(h[i]-c[i-1]),abs(l[i]-c[i-1]))
        atr[13]=tr[:14].mean()
        for i in range(14,N): atr[i]=(atr[i-1]*13+tr[i])/14
        u=0.0; d=0.0; rsi=np.full(N,50.0)
        for i in range(1,N):
            x=c[i]-c[i-1]; up=max(x,0); dn=max(-x,0)
            if i<=2: u+=up/2; d+=dn/2
            else: u=(u+up)/2; d=(d+dn)/2
            if i>=2: rsi[i]=100.0 if d==0 else (0.0 if u==0 else 100-100/(1+u/d))
        cs=np.zeros(N+1); vs=np.zeros(N+1)
        for i in range(N): cs[i+1]=cs[i]+c[i]; vs[i+1]=vs[i]+(v[i] if not np.isnan(v[i]) else 0)
        for i in range(200,N):
            a=atr[i]; ap=100*a/c[i]
            if not(c[i]>(cs[i+1]-cs[i-199])/200 and 3<=ap<=10 and rsi[i]<30 and c[i]>=c[i-126]): continue
            to=(vs[i+1]-vs[i-19])/20
            if not np.isnan(v[i]) and to<turn: continue
            mom=100*(c[i]/c[i-126]-1); fill=0.0; res=np.nan; close=-1; how=0; b=0.0
            if i+1<N and idx[i+1]-idx[i]==1:
                e=i+1; lim=c[i]-a
                if l[e]<lim:
                    fill=1.0; p=min(o[e],lim); stop=p-3*a; tgt=p+a; b=0.0 if k[e] else 1.0
                    if l[e]<=stop: res=100*(stop/p-1); close=idx[e]; how=2
                    else:
                        x=False
                        for q in range(e+1,N):
                            if not k[q]: b=1.0
                            if x: res=100*(o[q]/p-1); close=idx[q]; how=3; break
                            if l[q]<=stop: res=100*(min(o[q],stop)/p-1); close=idx[q]; how=2; break
                            if h[q]>=tgt: res=100*(max(o[q],tgt)/p-1); close=idx[q]; how=1; break
                            if q-e>=10: x=True
                        if close<0: res=100*(c[N-1]/p-1); close=idx[N-1]; how=4
            R.append((float(idx[i]),float(j),ap,mom,fill,res,float(close),float(how),b))
    return R
def borrow(O,H,L,C,ok,D,seed=1,mask=None):
    """days without open, high and low: shape of the day from another stock on the same date, one of the 5 with the nearest move against its own usual day"""
    O,H,L=O.copy(),H.copy(),L.copy(); real=ok if mask is None else ok&~mask; rng=np.random.default_rng(seed)
    P=pd.DataFrame(C).ffill().shift(1).values; r=C/P-1; sd=pd.DataFrame(np.where(np.isfinite(r),r,np.nan)).ewm(span=30,min_periods=10,ignore_na=True).std().shift(1).values; z=r/sd
    need=np.isfinite(C)&~real; n=0
    for t in np.where(need.any(1))[0]:
        don=np.where(real[t]&np.isfinite(z[t]))[0]
        for j in np.where(need[t])[0]:
            c=C[t,j]
            if len(don)<20 or not np.isfinite(z[t,j]): O[t,j]=P[t,j] if np.isfinite(P[t,j]) else c; H[t,j]=max(c,O[t,j]); L[t,j]=min(c,O[t,j]); continue
            q=don[np.argsort(np.abs(z[t,don]-z[t,j]))[:5]]; q=q[rng.integers(len(q))]; s=sd[t,j]/sd[t,q]; pj,pq=P[t,j],P[t,q]
            O[t,j]=pj*(1+s*(O[t,q]/pq-1)); H[t,j]=max(pj*(1+s*(H[t,q]/pq-1)),c,O[t,j]); L[t,j]=max(1e-9,min(pj*(1+s*(L[t,q]/pq-1)),c,O[t,j])); n+=1
    return O,H,L,n
def frame(R,D,S):
    q=pd.DataFrame(R,columns=['i','j','ap','mom','fill','res','end','how','b']); q['date']=D[q.i.astype(int)]; q['sym']=S[q.j.astype(int)]; q['days']=np.where(q.fill>0,(D[np.maximum(q.end,0).astype(int)]-q.date.values)/np.timedelta64(1,'D'),np.nan); return q
def busy(q):
    """setups that day against the median of the past 250 weekdays, from the list's first setup on"""
    c=q.groupby('date').size(); cal=pd.bdate_range(c.index.min(),c.index.max()); a=c.reindex(cal,fill_value=0).values; b=np.zeros(len(cal))
    for i in range(60,len(cal)): w=np.sort(a[max(0,i-250):i]); b[i]=a[i]/max(1,w[len(w)//2])
    return q.date.map(pd.Series(b,index=cal)).fillna(0).values
def netR(q): return (q.res-.3)/(3*q.ap/(1-q.ap/100))

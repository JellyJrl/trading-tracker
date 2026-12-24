import numpy as np, pandas as pd
z=np.load('uss_panel.npz'); px=z['px'].astype(float); r=z['r'].astype(float); vo=z['vo'].astype(float); ca=z['ca'].astype(float); bad=z['bad']; dates=pd.to_datetime(pd.read_csv('uss_dates.csv',header=None)[0]); M=pd.read_csv('uss_meta.csv',index_col=0); T,N=px.shape
big=(np.abs(r)>1)&~((np.abs(np.vstack([np.zeros((1,N)),px[1:]/px[:-1]-1])-r)<0.1)); r=np.where(big,0,r)
alive=np.isfinite(px); R=np.where(alive,np.nan_to_num(r),0.0)
# split-adjusted price index of every stock
adj=np.where(alive,np.exp(np.cumsum(np.log1p(np.clip(R,-0.99,20)),axis=0)),np.nan); age=np.cumsum(alive,axis=0)
def rmean(x,n,minp=None):
    minp=minp or n; f=np.isfinite(x); c=np.cumsum(np.where(f,x,0),axis=0); k=np.cumsum(f,axis=0); a=c.copy(); b=k.copy(); a[n:]-=c[:-n]; b[n:]-=k[:-n]
    with np.errstate(all='ignore'): return np.where(b>=minp,a/b,np.nan)
def shift(x,n): o=np.full(x.shape,np.nan); o[n:]=x[:-n]; return o
sma200=rmean(adj,200); sma50=rmean(adj,50); dv=rmean(px*vo,20,10); mar=rmean(np.abs(np.where(alive,R,np.nan)),14); atr=1.35*mar
with np.errstate(all='ignore'): mom126=adj/shift(adj,126)-1; mom252=adj/shift(adj,252)-1; mom21=adj/shift(adj,21)-1
def rsi2(a):
    d=np.vstack([np.zeros((1,N)),np.diff(a,axis=0)]); up=np.zeros(N); dn=np.zeros(N); o=np.full(a.shape,np.nan)
    for i in range(T):
        x=np.nan_to_num(d[i]); up=up*0.5+np.maximum(x,0)*0.5; dn=dn*0.5+np.maximum(-x,0)*0.5
        with np.errstate(all='ignore'): o[i]=100*up/(up+dn)
    return o
RS=rsi2(adj); common=~bad
last=np.where(alive.any(0),T-1-np.argmax(alive[::-1],axis=0),-1); gone=last<T-6
def fwd(n):  # return from this close to the close n days later, or to the last price if it disappears
    o=np.full(px.shape,np.nan)
    A=pd.DataFrame(adj).ffill().values
    with np.errstate(all='ignore'): o[:-n]=np.where(alive[:-n],A[n:]/adj[:-n]-1,np.nan)
    return o

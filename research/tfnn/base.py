import warnings; warnings.filterwarnings('ignore')
import os,sys,numpy as np,pandas as pd,datetime as dt
from numba import njit
os.chdir('/home/claude/research'); sys.path[:0]=['/home/claude/research']
from tvbook import PT,CLS
import ohlc
F=PT[PT.index>='2002-01-01']; cols=[c for c in F.columns if F[c].notna().sum()>1500]
def prep(x):
    """price in 'usual days': cumulative move divided by the usual day known the evening before"""
    d=x.diff(); s=d.ewm(span=35,min_periods=20).std().shift(1); z=(d/s).clip(-8,8); return z
Z={c:prep(F[c].dropna()).dropna() for c in cols}
z=np.load('uss_panel.npz'); D=pd.to_datetime(pd.read_csv('uss_dates.csv',header=None)[0]).values; r=z['r'].astype(float); px=z['px'].astype(float); vo=z['vo'].astype(float); bad=z['bad']; dv=px*vo
S={}
for i in np.where(~bad)[0]:
    q=pd.Series(r[:,i],index=D).dropna(); q=q[abs(q)<.6]
    if len(q)<150: continue
    v=pd.Series(dv[:,i],index=D).rolling(20,min_periods=10).median().reindex(q.index); p=pd.Series(px[:,i],index=D).reindex(q.index)
    if (v>2e7).sum()<100: continue
    s=q.ewm(span=35,min_periods=20).std().shift(1); x=(q/s).clip(-8,8); ok=(v.shift(1)>2e7)&(p.shift(1)>5); S[i]=(x[s.notna()],ok[s.notna()])
print('futures',len(Z),'stocks',len(S))
@njit
def abc(P,lev,thr,minab,H):
    """uptrend A(low) to B(high), first close at or below B-lev*(B-A). Returns index, forward move over H bars. P is the price in usual days"""
    n=len(P); out=[]; lo=P[0]; hi=P[0]; up=False; A=P[0]; B=P[0]; done=False
    for i in range(1,n):
        p=P[i]
        if not up:
            if p<lo: lo=p
            if p-lo>=thr: up=True; A=lo; B=p; done=False
        else:
            if p>B:
                B=p; done=False
            elif not done and B-A>=minab and p<=B-lev*(B-A):
                done=True
                if i+H<n: out.append((i,P[i+H]-p))
            if p<A or B-p>=max(thr,(B-A)): up=False; lo=p
    return out
@njit
def abcd(P,k,thr,H,lo_r,hi_r):
    """fall A(high) to B(low), bounce to C (lo_r..hi_r of AB), then first close at or below C-k*(A-B): buy"""
    n=len(P); out=[]; piv=[0]; # zigzag
    d=1; ext=P[0]; exi=0; pv=[(0,P[0],0)]
    for i in range(1,n):
        p=P[i]
        if d>=0 and p>ext: ext=p; exi=i
        elif d<=0 and p<ext: ext=p; exi=i
        if d>=0 and ext-p>=thr: pv.append((exi,ext,1)); d=-1; ext=p; exi=i
        elif d<=0 and p-ext>=thr: pv.append((exi,ext,-1)); d=1; ext=p; exi=i
        # now falling: last confirmed pivot is a high C, before it low B and high A
        if d==-1 and len(pv)>=4 and pv[-1][2]==1:
            C=pv[-1][1]; Bb=pv[-2][1]; Aa=pv[-3][1]; ab=Aa-Bb
            if ab>0 and lo_r<=(C-Bb)/ab<=hi_r:
                t=C-k*ab
                if p<=t and min(P[pv[-1][0]:i])>t and i+H<n: out.append((i,P[i+H]-p))
    return out
def stat(rows,split='2014-01-01'):
    d=pd.DataFrame(rows,columns=['t','y']); 
    if not len(d): return 'none'
    m=d.groupby(d.t.dt.to_period('Q')).y.agg(['sum','size']); mu=d.y.mean(); e=np.sqrt(((m['sum']-mu*m['size'])**2).sum())/m['size'].sum()
    a=d[d.t<split].y; b=d[d.t>=split].y; return f'{len(d):6d}  {mu:+.2f} (t {mu/e:+.1f})  early {a.mean():+.2f}  late {b.mean():+.2f}'

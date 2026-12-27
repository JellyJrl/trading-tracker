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
def run(fn,args,H):
    A=[];B=[]
    for c,x in Z.items():
        for sg in(1,-1):
            P=sg*x.cumsum().values; dr=x.mean()*0
            for i,y in fn(P,*args): A.append((x.index[i],y))
    for c,(x,ok) in S.items():
        o=ok.values
        P=x.cumsum().values
        for i,y in fn(P,*args):
            if o[i]: B.append((x.index[i],y))
    return A,B
# base: what a random stock day earns in usual days over 10 days
bs=np.nanmean(np.concatenate([(x.cumsum().shift(-10)-x.cumsum())[ok].values for x,ok in S.values()])); print('any stock, any day, next 10 days:',round(bs,2),'usual days')
print('\nABC pullback: trend A to B, bought after giving back this share of it. Next 10 days, in usual days')
for lv in(.2,.25,.3,.35,.382,.42,.46,.5,.55,.618,.68,.72,.786,.85):
    a,b=run(abc,(lv,6.,8.,10),10); print(f'  {lv:5.3f} futures {stat(a)}   | stocks {stat(b,"2024-01-01")}')
print('\nABCD: second fall is this many times the first. Bought there, next 10 days')
for k in(.6,.7,.8,.9,1.,1.1,1.2,1.272,1.4,1.618,1.8):
    a,b=run(abcd,(k,3.,10,.382,.786),10); print(f'  {k:5.3f} futures {stat(a)}   | stocks {stat(b,"2024-01-01")}')
print('\nTrading it the way they teach: enter at the level, stop past 78.6% of the swing, target D = C + AB, out after 40 days. Average result per trade in R (1 = the amount risked), costs 0.05 usual days')
@njit
def trade(P,lev,stop,thr,minab,maxd,cost):
    n=len(P); out=[]; lo=P[0]; up=False; A=P[0]; B=P[0]; done=False; e=0.; st=0.; tg=0.; t0=-1; rk=1.
    for i in range(1,n):
        p=P[i]
        if t0>=0:
            if p<=st or p>=tg or i-t0>=maxd: out.append((t0,(p-e-cost)/rk)); t0=-1
        if not up:
            if p<lo: lo=p
            if p-lo>=thr: up=True; A=lo; B=p; done=False
        else:
            if p>B: B=p; done=False
            elif not done and B-A>=minab and p<=B-lev*(B-A):
                done=True
                if t0<0 and p>B-stop*(B-A): e=p; st=B-stop*(B-A); rk=e-st; tg=p+(B-A); t0=i
            if p<A or B-p>=max(thr,(B-A)): up=False; lo=p
    return out
def rstat(rows,split):
    d=pd.DataFrame(rows,columns=['t','y']); d['y']=d.y.clip(-3,20); return stat(d.values.tolist(),split)+f'  wins {100*(d.y>0).mean():.0f}%'
for lv,sp in((.3,.786),(.382,.786),(.45,.786),(.5,.786),(.382,1.),(.5,1.),(.618,1.)):
    a,b=run(trade,(lv,sp,6.,8.,40,.05),0); print(f'  enter {lv:.3f} stop {sp:.3f} futures {rstat(a,"2014-01-01")} | stocks {rstat(b,"2024-01-01")}')

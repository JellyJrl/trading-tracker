import sys,os,warnings,json,datetime as dt; warnings.filterwarnings('ignore')
os.chdir('/home/claude/research'); sys.path.insert(0,'/home/claude/research')
import numpy as np,pandas as pd
from feat import table
R='/home/claude/research/'; W='/root/claude-science-work/claude-042486f3/.cache/'
z=np.load(R+'uss_panel.npz'); P=z['px'].astype(float); Vo=z['vo'].astype(float); Ca=z['ca'].astype(float); bad=z['bad']; Rr=z['r'].astype(float)
ud=pd.to_datetime(pd.read_csv(R+'uss_dates.csv',header=None)[0]); a=np.load(W+'panel_adj.npz'); A=a['adjp'].astype(float); alive=a['alive']; cols=pd.read_pickle(W+'cols.pkl').to_dict(); T,N=A.shape
RR=np.full(A.shape,np.nan); RR[1:]=A[1:]/A[:-1]-1
def rmean(x,n,mp=None):
    mp=mp or n; f=np.isfinite(x); c=np.cumsum(np.where(f,x,0),0); k=np.cumsum(f,0); a=c.copy(); b=k.copy(); a[n:]-=c[:-n]; b[n:]-=k[:-n]
    with np.errstate(all='ignore'): return np.where(b>=mp,a/b,np.nan)
sma=rmean(A,200); dv=rmean(P*Vo,20,10); atr=1.35*rmean(np.abs(RR),14); m126=np.full(A.shape,np.nan); m126[126:]=A[126:]/A[:-126]-1
up=np.zeros(N);dn=np.zeros(N);rs=np.full(A.shape,np.nan); d_=np.vstack([np.zeros((1,N)),np.diff(A,axis=0)])
for i in range(T):
    x=np.nan_to_num(d_[i]); up=up*.5+np.maximum(x,0)*.5; dn=dn*.5+np.maximum(-x,0)*.5
    with np.errstate(all='ignore'): rs[i]=100*up/(up+dn)
bare=lambda s:str(s).split(':')[-1].replace('.','').replace('/','').replace('-','')
F=table(['feat_b.txt'],cache='feat_oos.pkl'); U=F[(F.set=='us2021')&(F.date>='2021-03-01')].copy(); U['c']=[cols.get(bare(s),-1) for s in U.sym]; ds={d:i for i,d in enumerate(ud.dt.normalize())}; U['i']=[ds.get(d,-1) for d in U.date]; U=U[(U.c>=0)&(U.i>30)&(U.i<T-1)]
i,c=U.i.values,U.c.values; q=np.abs(rs[i,c]-U.rsi/3); print('3.1 ALL setups, filled or not:',len(U),'RSI within 3 on the day',round((q<=3).mean(),3))
nx=A[i+1,c]/A[i,c]-1; lim=-U.ap.values/100; uf=(U.fill==0).values; print('   orders marked unfilled',uf.sum(),'whose next close was under the limit by >0.5pt (should be 0):',round((nx[uf]<lim[uf]-.005).mean(),4),'| filled:',round((nx[~uf]<lim[~uf]-.005).mean(),3))
tv={cols[bare(s)] for s in F[F.set=='us2021'].sym.unique() if bare(s) in cols}; have=set(zip(U.i,U.c)); S=(~bad)&(A>sma*1.03)&(atr>.036)&(atr<.085)&(rs<20)&(m126>.05)&(dv>1.5e7)
n=f=0
for k in range(230,T-3):
    for j in np.flatnonzero(S[k]):
        if j in tv: n+=1; f+=(k,j) in have
print('   clear setups in the second source',n,'also in our list',round(f/n,3))
# 3.3
liq=(~bad)&(Ca>1e9)&(dv>1e7)&(P>3); sig=liq&(A>sma)&(atr>.03)&(atr<.1)&(rs<30)&(m126>=0); cnt=sig.sum(1); br=np.array([cnt[k]/max(1,np.median(cnt[k-250:k])) if k>=260 else 0 for k in range(T)])
last=np.where(alive.any(0),T-1-np.argmax(alive[::-1],0),-1); gone=last<T-6; ff=pd.DataFrame(A).ffill().values.copy(); bust=[cols[x] for x in('SIVB','FRC','SBNY') if x in cols]
for j in bust: ff[last[j]+1:,j]=0
rec=[]
for k in range(260,T-11):
    if br[k]<1.5: continue
    for j in np.flatnonzero(sig[k]&(m126[k]>=.2)):
        rec.append((k,j,gone[j],(ff[k+10,j]/A[k,j]-1)/(3*atr[k,j]),(ff[k+5,j]/A[k,j]-1)/(3*atr[k,j]),ff[k+1,j]/A[k,j]-1< -atr[k,j]))
Q=pd.DataFrame(rec,columns=['k','j','gone','r10','r5','fill']); Q['tv']=Q.j.isin(tv)
def cm(x,v):
    g=x.groupby('k')[v].agg(['sum','size']); m=x[v].mean(); return m,np.sqrt(((g['sum']-m*g['size'])**2).sum())/len(x)
print('3.3 every busy-day setup, bought at the close, no condition on the next day')
for v in('r5','r10','fill'):
    g=cm(Q[Q.gone],v); s=cm(Q[~Q.gone],v); print('  ',v,f'vanished {g[0]:+.4f} (n {Q.gone.sum()}) others {s[0]:+.4f} (n {(~Q.gone).sum()}) difference {g[0]-s[0]:+.4f} se {np.hypot(g[1],s[1]):.4f}')
V=F[(F.set=='us2021')&(F.fill==1)&(F.tb>=1.5)&(F.mom>=20)&(F.date>='2021-03-01')]; b=V.c0<0; print('   real fills that close under the buying price that day',round(b.mean(),3),'their average',round(V.R[b].mean(),3),'win',round((V.R[b]>0).mean(),2),'| the rest',round(V.R[~b].mean(),3),'| all',round(V.R.mean(),3))
print('   average the missing 28%% would need to wipe out the edge: %.2fR'%(-.72*.149/.28), '| if they earn nothing: %.3fR'%(.72*.149))
# joint falls of the kind of stock the plan holds
K=liq&(A>sma)&(m126>=.2)&(atr>.03)&(atr<.1); nr=np.full(T,np.nan)
for k in range(230,T-1):
    j=np.flatnonzero(K[k]); j=j[np.isfinite(RR[k+1,j])]
    if len(j)>20: nr[k]=np.clip(RR[k+1,j],-1,1).mean()
o=np.argsort(np.where(np.isfinite(nr),nr,9))[:6]; print('5.5 worst days since 2021 for strong lively US stocks as a group:',[(str(ud[k+1].date()),round(100*nr[k],1)) for k in o])
s=RR[1:][K[:-1]]; s=s[np.isfinite(s)]; print('   single stock days',len(s),'share falling over 10/20/30%:',[(x,round(100*(s<-x).mean(),3)) for x in(.1,.2,.3)])

# ChatGPT's two requests: (a) really missed fills, the same missed orders for every version, (b) S&P 500 additions apart from the smaller companies
import sys, zlib, numpy as np, pandas as pd, time
sys.argv=[sys.argv[0]]
import account2 as a, plan_sim as ps
from multiprocessing import Pool
def load(v,seed):
    ps.DIPS.clear()
    for d,L in a.OLD.items(): ps.DIPS[d]=list(L)
    if v=='old': return
    X=a.extra(seed,small=v!='sp500'); five=set(a.extra(seed,small=False).sym)
    if v=='small': X=X[X.v.eq('B')&~X.sym.isin(five)]
    for r in X.itertuples():
        d=r.date.toordinal(); k=a.RATIO.get((d,f'us{r.per}'))
        if k: f=r.fill==1 and r.res==r.res; ps.DIPS[d].append(dict(list=f'us{r.per}',sym='+'+r.sym,sell=k,atr=r.ap,gain=r.mom,filled=f,res=r.res if f else None,days=int(r.days) if f else 0))
def missed(start,s,n=60):
    """a fifth of all orders never fills. Which ones depends only on the run, the day and the company, so every version misses the same ones"""
    keep={d:list(L) for d,L in ps.DIPS.items()}; g=[];w=[]
    for i in range(n):
        for d,L in keep.items(): ps.DIPS[d]=[{**z,'filled':False} if z['filled'] and zlib.crc32(f"{i}/{d}/{z['list']}/{z['sym']}".encode())%1000<200 else z for z in L]
        x=ps.run(start,**s); g.append(x.gain); w.append(x.drop)
    for d,L in keep.items(): ps.DIPS[d]=L
    return np.mean(g),np.mean(w)
def one(j):
    start,n,v,seed=j; load(v,seed); s=getattr(ps,n); x=ps.run(start,**s); c=a.runs((start,ps.END),s); f=missed(start,s); return dict(start=start[:4],costs=n,v=v,seed=seed,gain=x.gain,drop=x.drop,list_gain=c[0],list_drop=c[1],missed_gain=f[0],missed_drop=f[1])
if __name__=='__main__':
    t=time.time(); J=[(s,n,v,sd) for s in('2018-01-01','2003-01-01') for n in('DOCUMENTED','REAL') for v,S in(('old',(0,)),('sp500',(1,2,3)),('small',(1,2,3)),('all',(1,2,3))) for sd in S]
    with Pool(2) as p: T=pd.DataFrame(p.map(one,J,chunksize=1))
    T.to_csv('account3.csv',index=False); print((100*T.groupby(['start','costs','v'],sort=False)[['gain','drop','list_gain','list_drop','missed_gain','missed_drop']].mean()).round(1).to_string()); print(round(time.time()-t),'s')

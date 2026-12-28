# Step 4: the old orders with their real prices, plus the orders of every company the old test did not have. Average of five draws of borrowed days.
import sys, pandas as pd, numpy as np, time, random
sys.path.insert(0,'/home/claude/collab/ai-collab/simulator')
import plan_sim as ps
from multiprocessing import Pool
OLD={d:list(v) for d,v in ps.DIPS.items()}; RATIO={(d,z['list']):z['sell'] for d,L in OLD.items() for z in L}
def extra(seed,small=True):
    R=pd.read_pickle(f'versions{seed}.pkl'); R=R[R.mom>=20]; o=[]
    for p in (2003,2009,2015,2021):
        a=set(R[(R.v=='A')&(R.per==p)].sym); b=R[(R.v=='B')&(R.per==p)&~R.sym.isin(a)]; o.append(b)
    m21=set(pd.read_csv('members21.csv').t); W=pd.read_csv('same.csv',keep_default_na=False); five=set(W[W.sp500.isin(m21)].small)|{t.split('-')[0].replace('.','/') for t in m21}
    if small: Q=pd.read_pickle(f'small{seed}.pkl'); Q=Q[(Q.v=='B')&~Q.had&(Q.mom>=20)&~Q.sym.isin(five)].assign(per=2021); o.append(Q)
    return pd.concat(o)
def load(seed):
    ps.DIPS.clear(); n=0
    for d,L in OLD.items(): ps.DIPS[d]=list(L)
    if not seed: return 0
    for r in extra(seed).itertuples():
        d=r.date.toordinal(); k=RATIO.get((d,f'us{r.per}'))
        if not k: continue
        f=r.fill==1 and r.res==r.res; n+=1; ps.DIPS[d].append(dict(list=f'us{r.per}',sym='+'+r.sym,sell=k,atr=r.ap,gain=r.mom,filled=f,res=r.res if f else None,days=int(r.days) if f else 0))
    return n
def runs(span,s,runs=60,miss=.2):
    g=[];w=[]
    for i in range(runs):
        r=random.Random(1000+i); x=ps.run(*span,**s,choose=lambda c:[z for z in c if r.random()>miss]); g.append(x.gain); w.append(x.drop)
    return np.mean(g),np.mean(w)
J=[(span,n,seed) for span in (('2003-01-01','2015-01-01'),('2015-01-01',ps.END),('2018-01-01',ps.END),('2003-01-01',ps.END)) for n in ('DOCUMENTED','REAL') for seed in (0,1,2,3,4,5)]
def one(j):
    span,n,seed=j; k=load(seed); s=getattr(ps,n); x=ps.run(*span,**s); a=[t for t in x.trades if t[2].startswith('us')]; m=[t for t in a if t[3][0]=='+']; g,w=runs(span,s)
    return dict(span=span[0][:4]+'-'+span[1][:4],costs=n,seed=seed,added=k,gain=x.gain,drop=x.drop,us=len(a),us_R=np.mean([t[4] for t in a]),missing=len(m),missing_R=np.mean([t[4] for t in m]) if m else np.nan,strict_gain=g,strict_drop=w)
if __name__=='__main__':
    t=time.time()
    with Pool(2) as p: T=pd.DataFrame(p.map(one,J,chunksize=1))
    T.to_csv('account2.csv',index=False); T['v']=np.where(T.seed==0,'0 old','1 old + missing'); print(T.groupby(['span','costs','v'])[['gain','drop','strict_gain','strict_drop','us','us_R','missing','missing_R']].mean().round(3).to_string()); print('range over draws'); print(T[T.seed>0].groupby(['span','costs'])[['gain','drop','strict_gain','strict_drop']].agg(['min','max']).round(2).to_string()); print(round(time.time()-t),'s')

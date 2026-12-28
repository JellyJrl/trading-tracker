# Step 3: the whole plan as one account, with the old US orders swapped for version A, B or C
import sys, pandas as pd, time
sys.path.insert(0,'/home/claude/collab/ai-collab/simulator')
import plan_sim as ps
from multiprocessing import Pool
OLD={d:list(v) for d,v in ps.DIPS.items()}; R=pd.read_pickle(f'versions{sys.argv[1] if len(sys.argv)>1 else 1}.pkl')
def load(v,years):
    """years = periods (first year) whose US orders are replaced"""
    ps.DIPS.clear(); kill={f'us{y}' for y in years} if v!='old' else set()
    for d,L in OLD.items():
        k=[z for z in L if z['list'] not in kill]
        if k: ps.DIPS[d]=k
    if v=='old': return
    X=R[(R.v==v)&R.per.isin(years)&(R.mom>=20)&(R.ratio>=1.2)]
    for r in X.itertuples(): ps.DIPS[r.date.toordinal()].append(dict(list=f'us{r.per}',sym=r.sym,sell=r.ratio,atr=r.ap,gain=r.mom,filled=r.fill==1 and r.res==r.res,res=r.res if r.fill==1 and r.res==r.res else None,days=int(r.days) if r.fill==1 and r.days==r.days else 0))
J=[]
for span,yrs in ((('2003-01-01','2015-01-01'),(2003,2009)),(('2018-01-01',ps.END),(2015,2021)),(('2003-01-01',ps.END),(2003,2009)),(('2003-01-01',ps.END),(2003,2009,2015,2021))):
    for v in ('old','A','B','C'):
        for n,s in (('documented',ps.DOCUMENTED),('real costs',ps.REAL)): J.append((span,yrs,v,n,s))
def one(j):
    span,yrs,v,n,s=j; load(v,yrs); x=ps.run(*span,**s); us=[t for t in x.trades if t[2].startswith('us')]
    return f"{span[0][:4]}-{span[1][:4]} swapped {'/'.join(str(y)[2:] for y in yrs):12s} {v:4s}{n:11s} one run {x}; US trades {len(us)}, {sum(t[4] for t in us)/max(1,len(us)):+.3f}R | missing a fifth: {ps.strict(start=span[0],end=span[1],**s)}"
if __name__=='__main__':
    ps.check(); t=time.time()
    with Pool(2) as p:
        for r in p.imap(one,J): print(r,flush=True)
    print(round(time.time()-t),'s')

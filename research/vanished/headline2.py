# The smaller facts on the site, old lists against complete ones
import sys, random, datetime as dt, numpy as np
sys.argv=[sys.argv[0]]
import account3 as a3, plan_sim as ps
from multiprocessing import Pool
D=ps.DOCUMENTED; NEW=('kr5','tw5','th3','za1')
def one(j):
    v,seed=j; a3.load(v,seed); g=lambda **k: ps.run(**{**D,**k}).gain; o={}
    o['whole']=g(); o['no month end']=g(month=False); o['no basket']=g(basket=0); o['double stock cost']=g(stock_cost=.6)
    t=dict(ps.TAX); ps.TAX.clear(); ps.TAX.update({k:.7 for k in NEW}); o['new countries cost 1%']=g(taxes=True); ps.TAX.clear(); ps.TAX.update(t)
    m=[]
    for i in range(40): r=random.Random(i); m.append(ps.run(**D,choose=lambda c:[] if r.random()<.4 else c).gain)
    o['40% of evenings missed']=np.mean(m); o['US and UK dips alone']=g(coin=0,gold=0,basket=0,month=False,new_from=2099); o['no new countries']=g(new_from=2099)
    x=ps.run(**D); e=[1.0]+x.eq; w=[]; ds=[]
    for y in range(2018,2027):
        for k in range(1,13): a=dt.date(y,k,1).toordinal()-x.start; b=min(dt.date(y+(k==12),k%12+1,1).toordinal()-x.start,len(e)-1); w.append(e[b]/e[a]-1) if b>a+15 else 0
    w=np.array(w); o['months up']=(w>0).mean(); o['typical month']=np.median(w); o['best month']=w.max(); o['worst month']=w.min(); r=np.array(e[365:])/np.array(e[:-365])-1; o['tens']=sorted({str(dt.date.fromordinal(x.start+int(i)))[:7] for i in np.where(r>=9)[0]}); 
    pk=max(range(300),key=lambda i:e[i]); k=int(np.argmax(np.maximum.accumulate(e)/np.array(e))); top=max(e[:k+1]); o['drop']=(str(dt.date.fromordinal(x.start+k)),str(dt.date.fromordinal(x.start+next(i for i in range(k,len(e)) if e[i]>=top)))); s=[t for t in ps.run('2003-01-01',**D).trades]; o['trades a year 2018-26']=len(x.trades)/(len(x.eq)/365.25); o['days held']=np.mean([t[1]-t[0] for t in s]); return o
if __name__=='__main__':
    with Pool(2) as p: L=p.map(one,[('old',0)]+[('all',s) for s in (1,2,3,4,5)],chunksize=1)
    for k in L[0]:
        if isinstance(L[0][k],(float,np.floating)): print(f"{k:26s} old {L[0][k]*(1 if 'held' in k or 'trades' in k else 100):7.1f}   complete {np.mean([o[k] for o in L[1:]])*(1 if 'held' in k or 'trades' in k else 100):7.1f}")
        else: print(k,'old',L[0][k],'complete',L[1][k])

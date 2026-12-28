# US and UK trades in numbers, and the stress tests with orders really missed. Complete US lists, five draws
import sys, random, numpy as np
sys.argv=['x']
import account3 as a3, plan_sim as ps
from multiprocessing import Pool
D=ps.DOCUMENTED; NEW=('kr5','tw5','th3','za1'); src=None
def one(seed):
    a3.load('all' if seed else 'old',seed); o={}; T=[t for t in ps.run('2003-01-01',**D).trades if t[2][:2] in('us','uk')]; R=np.array([t[4] for t in T]); w=R>0; l=b=0
    for z in w: l=0 if z else l+1; b=max(b,l)
    o['us uk']=(len(T),w.mean(),R[w].mean(),R[~w].mean(),R.mean(),b,min(t[5] for t in T)); S='2018-01-01'; o['double']=a3.missed(S,{**D,'stock_cost':.6})
    t=dict(ps.TAX); ps.TAX.clear(); ps.TAX.update({k:.7 for k in NEW}); o['new 1%']=a3.missed(S,{**D,'taxes':True}); ps.TAX.clear(); ps.TAX.update(t)
    g=[]; r0=ps.run
    for i in range(1): 
        rr=random.Random(99); o['evenings']=a3.missed(S,{**D,'choose':lambda c:[] if rr.random()<.4 else c})
    return o
if __name__=='__main__':
    with Pool(2) as p: L=p.map(one,range(6),chunksize=1)
    for k in L[0]: print(k,'old',np.round(L[0][k],3),'complete',np.round(np.mean([o[k] for o in L[1:]],axis=0),3))

# The plan cut down to what Trading 212 can do in the UK. Complete US lists, a fifth of the orders missed, "real" stock costs.
import sys, inspect, numpy as np
sys.argv=['x']
import account3 as a3, plan_sim as ps
from multiprocessing import Pool
S='2018-01-01'; BK={d:list(v) for d,v in ps.BASKET.items()}
# overnight interest on borrowed-style share CFDs: charged on the full position for every calendar day held
src=inspect.getsource(ps.run); a="c = o['stock_cost'] + (TAX.get(p['list'], 0) if o['taxes'] else 0)"; assert src.count(a)==1
src=src.replace(a,a+" + X['night'] * (d - p['placed']) / 365"); X={'night':0.0}; ns=dict(vars(ps)); ns['X']=X; exec(src,ns)
R=dict(ps.REAL)
def world(name,seed):
    """returns settings; stock cost in %, night in % a year, which basket markets, margin"""
    k=dict(R); X['night']=0; ps.BASKET.clear(); ps.BASKET.update({d:list(v) for d,v in BK.items()}); T=dict(taxes=False,new_from=2099)
    if name=='plan as tested on paper': return k
    if name=='no four new countries': return {**k,'new_from':2099}
    if name=='no four countries, no coins': return {**k,'new_from':2099,'coin':0}
    nobonds={'US2','US10','US30'}
    if name.startswith('CFD'):
        X['night']=7.0; k.update(T,coin=0,stock_cost=.4,month=False,gold_carry=.07)
        keep={'SP500','NASDAQ','NIKKEI','EUR','JPY','AUD','MXP','GOLD','CRUDE_W','GAS_US'}
        for d in list(ps.BASKET): ps.BASKET[d]=[z for z in ps.BASKET[d] if z[0] in keep]
        if 'no basket' in name: k['basket']=0
        if '3x' in name: k['max_lev']=3
        if 'only shares' in name: k.update(basket=0,gold=0)
        return k
    if name.startswith('Invest/ISA'):
        k.update(coin=0,gold=0,basket=0,month=False,new_from=2099,stock_cost=.3+.3,taxes=True,max_lev=1); 
        if 'gold' in name: k.update(gold=.25,gold_carry=0,max_lev=.75)
        return k
def one(j):
    n,s=j; a3.load('all',s); f=ps.run; k=world(n,s); ns['BASKET']=ps.BASKET; ps.run=ns['run']; x=ps.run(S,**k); y=ps.run('2003-01-01',**k); m=a3.missed(S,k); ps.run=f; return n,x.gain,x.drop,*m,y.gain,y.drop,len([t for t in x.trades])/9
N=['plan as tested on paper','no four new countries','no four countries, no coins','CFD: shares, gold, 10 basket markets','CFD: shares and gold, no basket','CFD: only shares','Invest/ISA: shares, no borrowing','Invest/ISA: shares and a quarter in a gold fund']
if __name__=='__main__':
    with Pool(2) as p: L=p.map(one,[(n,s) for n in N for s in(1,2,3)],chunksize=1)
    print('2018-26 one run | a fifth missed | 2003-26 one run | stock trades a year')
    for n in N: v=np.mean([z[1:] for z in L if z[0]==n],axis=0); print(f'{n:48s} {100*v[0]:5.0f}% {100*v[1]:3.0f}% | {100*v[2]:5.0f}% {100*v[3]:3.0f}% | {100*v[4]:5.0f}% {100*v[5]:3.0f}% | {v[6]:.0f}')

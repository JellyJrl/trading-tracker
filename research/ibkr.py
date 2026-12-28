# The plan at Interactive Brokers (UK retail) against the paper account and Trading 212, and how much the size of the account matters
import sys, inspect, numpy as np
sys.argv=['x']
import account3 as a3, plan_sim as ps
from multiprocessing import Pool
import t212b as t                                             # nightly charges, deposits for coins and gold
S='2018-01-01'; X=t.X; X.update(lf=4,gm=.02,full=())
src=t.src
def sub(a,b):
    global src; assert src.count(a)==1,(src.count(a),a); src=src.replace(a,b)
sub("lev = 4 * (1 - sum(","lev = X['lf'] * (1 - sum("); sub("(.05 if X['cfd'] else .02)","X['gm']")
# markets where the full price has to be paid use up lf times as much room
sub("inv = sum(p['size'] for p in held) / A","inv = sum(p['size'] * (X['lf'] if p['list'] in X['full'] else 1) for p in held) / A")
sub("inv + size > lev","inv + size * (X['lf'] if z['list'] in X['full'] else 1) > lev"); sub("inv += size","inv += size * (X['lf'] if z['list'] in X['full'] else 1)")
MK={k:dict(v) for k,v in ps.MARKETS.items()}; ns=dict(vars(ps)); ns.update(X=X,fm=t.fm,notional=t.notional,MARKETS=MK); exec(src,ns)
def one(j):
    n,k,x,drop,lists,step,money,s=j; a3.load('all',s); X.update(dict(night=0,mark=0,coin=.1,monthm=.19,cfd=False,lf=4,gm=.02,full=())); X.update(x)
    for d in list(ps.DIPS): ps.DIPS[d]=[z for z in ps.DIPS[d] if z['list'] not in lists]
    ps.BASKET.clear(); ps.BASKET.update({d:[z for z in v if z[0] not in drop] for d,v in t.BK.items()})
    for m in MK: MK[m]['step']=step.get(m,ps.MARKETS[m]['step'])
    ns['START']=money; kk={**ps.REAL,**k}; o=ps.run; ps.run=ns['run']; r=ps.run(S,**kk); m=a3.missed(S,kk,30); ps.run=o; e=np.array([1.0]+r.eq); return n,r.gain,r.drop,*m,np.median(e[365:]/e[:-365]-1),len(r.basket)/9
ST=dict(SP500=.2,NASDAQ=.5,NIKKEI=.02); FAR=('th3','za1'); ASIA=('th3','za1','kr5','tw5')
I=dict(coin=1.0,gm=.08,lf=2,night=3,full=('kr5','tw5')); K=dict(gold_carry=.045); C=dict(coin=1.0,gm=.08,lf=3.5,night=5.6,full=('kr5','tw5'))
V=[('paper account, careful costs',{},{},(),(),{},98418),
('IBKR, shares with up to 2x',K,I,(),FAR,ST,98418),
('IBKR, US and UK shares as CFDs, up to 3.5x',K,C,(),FAR,ST,98418),
('  the same without South Korea and Taiwan',K,C,(),ASIA,ST,98418),
('Trading 212 CFD (as before)',t.B,{**t.C,'gm':.05},('US2',),(),{},98418)]
V+=[(f'IBKR CFDs, start with ${m:,}',K,C,(),FAR,ST,m) for m in(2500,5000,10000,25000,50000)]
if __name__=='__main__':
    with Pool(2) as p: L=p.map(one,[(*v,s) for v in V for s in(1,2)],chunksize=1)
    print('2018-26 one run | a fifth of orders missed | typical 12 months | basket trades a year')
    for v in V: a=np.mean([z[1:] for z in L if z[0]==v[0]],axis=0); print(f'{v[0]:46s} {100*a[0]:4.0f}% {100*a[1]:3.0f}% | {100*a[2]:4.0f}% {100*a[3]:3.0f}% | {100*a[4]:4.0f}% | {a[5]:.0f}')

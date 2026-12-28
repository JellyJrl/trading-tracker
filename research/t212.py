# The plan on a Trading 212 CFD account (UK retail): its margin rules, nightly charges on every position, no Asia or South Africa, no coins (or coins as unborrowed ETNs)
import sys, inspect, numpy as np
sys.argv=['x']
import account3 as a3, plan_sim as ps
from multiprocessing import Pool
S='2018-01-01'; BK={d:list(v) for d,v in ps.BASKET.items()}
# one usual day as a share of the price (late 2026), and margin: index, gold and minor currency 5%, major currency 3.33%, commodities 10%, US bonds 20%
PC=dict(SP500=.0143,NASDAQ=.02,NIKKEI=.022,US2=.00096,US10=.00305,US30=.0053,EUR=.0042,JPY=.0031,AUD=.0054,MXP=.0074,GOLD=.017,COPPER=.018,CRUDE_W=.029,GAS_US=.042,CORN=.0106,SOYBEAN=.013)
MR=dict(SP500=.05,NASDAQ=.05,NIKKEI=.05,US2=1,US10=.2,US30=.2,EUR=.0333,JPY=.0333,AUD=.05,MXP=.05,GOLD=.05,COPPER=.1,CRUDE_W=.1,GAS_US=.1,CORN=.1,SOYBEAN=.1)
X=dict(night=0,mark=0,coin=.1,monthm=.19,cfd=False)
def notional(fut,money): return {m:p['lots']*ps.MARKETS[m]['usd_per_usual_day']*ps.MARKETS[m]['step']/PC[m]/money for m,p in fut.items()}
def fm(fut,money,d,b): return sum(v*MR[m] for m,v in notional(fut,money).items()) if X['cfd'] else (ps.MARGIN[d]*b/.15 if b else 0)
src=inspect.getsource(ps.run)
def sub(a,b):
    global src; assert src.count(a)==1,(src.count(a),a); src=src.replace(a,b)
sub("c = o['stock_cost'] + (TAX.get(p['list'], 0) if o['taxes'] else 0)","c = o['stock_cost'] + (TAX.get(p['list'], 0) if o['taxes'] else 0) + X['night'] * (d - p['placed']) / 365")
sub("v / A / (50 if k == 'gold' else 10)","v / A * ((.05 if X['cfd'] else .02) if k == 'gold' else X['coin'])")
sub("(MARGIN[d] * basket / .15 if basket else 0) - (.19 if w and month else 0)","fm(fut, A * START, d, basket) - (X['monthm'] if w and month else 0)")
sub("pnl += bk / START","pnl += bk / START - (d in BASKET) * X['mark'] / 252 * A * (sum(notional(fut, A * START).values()) + (4.1 if month and MONTH.get(d, (False,))[0] else 0))")
ns=dict(vars(ps)); ns.update(X=X,fm=fm,notional=notional); exec(src,ns); ORIG=ps.run
def one(j):
    n,k,x,drop,s=j; a3.load('all',s); X.update(dict(night=0,mark=0,coin=.1,monthm=.19,cfd=False)); X.update(x); ps.BASKET.clear(); ps.BASKET.update({d:[z for z in v if z[0] not in drop] for d,v in BK.items()}); kk={**ps.REAL,**k}; ps.run=ns['run']; r=ps.run(S,**kk); y=ps.run('2003-01-01',**kk); m=a3.missed(S,kk,30); ps.run=ORIG; e=np.array([1.0]+r.eq); t=np.median(e[365:]/e[:-365]-1); return n,r.gain,r.drop,*m,y.gain,y.drop,t,len(r.trades)/9
C=dict(cfd=True,night=7,mark=.025,monthm=.69); B=dict(new_from=2099,taxes=False,stock_cost=.4,gold_carry=.06,coin=0,whole=False)
V=[('check: plan on paper, careful costs',{},{},()),('T212 CFD: shares, gold, basket, month end',B,C,('US2',)),('  the same, nightly charge 10% a year',B,{**C,'night':10,'mark':.04},('US2',)),('  the same without month end',{**B,'month':False},C,('US2',)),('  the same without bonds in the basket',B,C,('US2','US10','US30')),('  plus coins as ETNs (own cash, no borrowing)',{**B,'coin':.25},{**C,'coin':1.0},('US2',)),('  coins as ETNs at 10% each',{**B,'coin':.10},{**C,'coin':1.0},('US2',))]
if __name__=='__main__':
    with Pool(2) as p: L=p.map(one,[(*v,s) for v in V for s in(1,2)],chunksize=1)
    print('2018-26 one run | a fifth missed | 2003-26 | typical 12 months | stock trades a year')
    for v in V: a=np.mean([z[1:] for z in L if z[0]==v[0]],axis=0); print(f'{v[0]:48s} {100*a[0]:4.0f}% {100*a[1]:3.0f}% | {100*a[2]:4.0f}% {100*a[3]:3.0f}% | {100*a[4]:4.0f}% {100*a[5]:3.0f}% | {100*a[6]:4.0f}% | {a[7]:.0f}')

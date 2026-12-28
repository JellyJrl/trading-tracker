# Highs and lows borrowed for the ten markets that have none, the overnight charge on index positions, and everything together with the missing US companies.
# The last two need files that are not in this folder (research/vanished on the main branch).
import basket_replay as r, plan_sim as ps, random, datetime as dt, bisect, sys, csv, statistics as st
from multiprocessing import Pool
KEEP={d:list(v) for d,v in ps.BASKET.items()}; HAVE={'SP500','NASDAQ','NIKKEI','US2','US10','US30'}
# donors: day shape in usual days of that day, sorted by the size of the move
DON=sorted((mv/ud,op/ud,hi/ud,lo/ud) for L in KEEP.values() for m,s,ud,mv,room,w,sp,op,hi,lo in L if op is not None and ud>0); MV=[z[0] for z in DON]
def fill(seed,wide=1.0):
    rnd=random.Random(seed)
    for d,L in KEEP.items():
        o=[]
        for z in L:
            m,s,ud,mv,room,w,sp,op,hi,lo=z
            if op is None and ud>0:
                i=min(len(DON)-1,max(0,bisect.bisect_left(MV,mv/ud)+rnd.randint(-25,25))); _,a,b,c=DON[i]; op,hi,lo=a*ud*wide,b*ud*wide,c*ud*wide
            o.append((m,s,ud,mv,room,w,sp,op,hi,lo))
        ps.BASKET[d]=o
def job(j):
    seed,wide,start,again=j; fill(seed,wide); x=r.run(start=start,cost='real',stop='fresh',again=again); g,w=r.strict(start=start,cost='real',stop='fresh',again=again,n=30); return (wide,start[:4],again),(x.gain,x.drop,g,w,x.ev['stops'],x.ev['still'],x.ev['again'])
def index_cost(start,markup=.025):
    """overnight markup on index positions held as CFDs: share of the account a year. Usual day of an index taken as its share of the S&P price that day"""
    import pandas as pd; q_=pd.read_parquet('/home/claude/surv/dl/rel/prices.parquet',columns=['date','ticker','close'],filters=[('ticker','==','SPY')]); px={ps.day(str(z.date)[:10]):10*z.close for z in q_.itertuples()}; t=[]; x=r.run(start=start,cost='real',stop='fresh',trace=t); ud={(d,z[0]):z[2] for d,L in KEEP.items() for z in L}; tot=[];pct=[]
    for e in t:
        d=e['d']; p=px.get(d)
        if not p: continue
        day=ud.get((d,'SP500'),0)*ps.MARKETS['SP500']['usd_per_usual_day']/5/p
        if not day: continue
        pct.append(day); tot.append(sum(q['lots']*ps.MARKETS[m]['usd_per_usual_day']*ps.MARKETS[m]['step']/(e['A']*ps.START)/day*(ud[d,m]/q['ud'] if (d,m) in ud else 1) for m,q in e['fut'].items() if m in('SP500','NASDAQ','NIKKEI')))
    return st.mean(tot),st.mean(pct),markup*st.mean(tot)
def both(j):
    start,seed=j; sys.argv=['x','1']; sys.path.insert(0,'/home/claude/surv'); import os; os.chdir('/home/claude/surv'); import account2; account2.load(seed); a=r.run(start=start,cost='real',stop='fresh'); g,w=r.strict(start=start,cost='real',stop='fresh'); return start[:4],a.gain,a.drop,g,w
if __name__=='__main__':
    for s in('2018-01-01','2003-01-01'): a,b,c=index_cost(s); print(s[:4],f'index positions on average {a:.2f} of the account, usual S&P day {100*b:.2f}%, markup of 2.5% a year costs {100*c:.2f}% a year')
    J=[(sd,w,s,a) for s in('2018-01-01','2003-01-01') for w in(1.0,1.5) for a in('now','next','off') for sd in(1,2,3)]
    with Pool(2) as p: R=p.map(job,J,chunksize=1)
    K={}
    for k,v in R: K.setdefault(k,[]).append(v)
    print('borrowed highs and lows for the other ten markets (range x1 or x1.5), average of 3 draws')
    for k,v in K.items(): a=[sum(z[i] for z in v)/len(v) for i in range(7)]; print(k,f'one run {100*a[0]:.1f}% {100*a[1]:.1f}% | 30 runs {100*a[2]:.1f}% {100*a[3]:.1f}% | stops {a[4]:.0f}, signal still on {a[5]:.0f}, back in {a[6]:.0f}')
    with Pool(2) as p: B=p.map(both,[(s,sd) for s in('2018-01-01','2003-01-01') for sd in(1,2,3,4,5)],chunksize=1)
    for s in('2018','2003'): v=[b[1:] for b in B if b[0]==s]; print(s,'real rolls, live stops and the missing companies: one run %.0f%% %.0f%%, 60 runs %.0f%% %.0f%%'%tuple(100*sum(z[i] for z in v)/len(v) for i in range(4)))

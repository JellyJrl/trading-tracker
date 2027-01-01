"""Test 5 as written in PLAN.md.  python3 ranking.py <folder with orders_kr.parquet, orders_tw.parquet>"""
import sys,os,zlib,numpy as np,pandas as pd; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','vanished')); import engine
MK=(('KOSDAQ','kr',2003,.2),('TPEX','tw',2015,.3))
def load(W,market,k,start):
    q=pd.read_parquet(f'{W}/orders_{k}.parquet'); q=q[q.market==market].copy(); q['busy']=engine.busy(q); q=q[(q.mom>=20)&(q.date>=f'{start}-01-01')].copy()
    q['R']=np.where(q.fill>0,engine.netR(q),0.0); q['mk']=market; q['n']=q.groupby('date').sym.transform('size'); q['up']=q.groupby('date').mom.rank(ascending=False,method='first'); q['dn']=q.groupby('date').mom.rank(ascending=True,method='first'); q['month']=q.date.dt.year*12+q.date.dt.month; return q
def parts(x):
    """per month: sums for the five strongest and for the average random five"""
    t=x.up<=5; p=5/x.n; g=pd.DataFrame(dict(m=x.month,a=x.R*t,b=x.fill*t,c=x.R*p,d=x.fill*p)).groupby('m').sum(); return g
def gap(g): return g.a.sum()/g.b.sum()-g.c.sum()/g.d.sum()
def boot(g,n=4000,seed=1):
    v=g.values; r=np.random.default_rng(seed); w=r.multinomial(len(v),np.full(len(v),1/len(v)),size=n)@v; return w[:,0]/w[:,1]-w[:,2]/w[:,3]
def draws(x,n=2000,seed=1):
    r=np.random.default_rng(seed); s=np.zeros(n); c=np.zeros(n)
    for _,d in x.groupby('date'):
        R=d.R.values; f=d.fill.values; z=np.argpartition(r.random((n,len(d))),5,axis=1)[:,:5]; s+=R[z].sum(1); c+=f[z].sum(1)
    return s/c
def line(name,x,show=True):
    g=parts(x); b=boot(g); f=x[x.fill>0]; t=f[f.up<=5]; w=f[f.dn<=5]; o=f[f.up>5]; rnd=g.c.sum()/g.d.sum(); v=(gap(g),*np.percentile(b,[5,95]))
    if show: print(f"  {name:34s} {x.date.nunique():4d} days {len(t):5d} trades | strongest {t.R.mean():+.3f}R random {rnd:+.3f} left out {o.R.mean():+.3f} weakest {w.R.mean():+.3f} | difference {v[0]:+.3f} (90% range {v[1]:+.3f} to {v[2]:+.3f}), chance above zero {100*(b>0).mean():.0f}%")
    return v
if __name__=='__main__':
    W=sys.argv[1]; Q={m:load(W,m,k,s) for m,k,s,_ in MK}; A=pd.concat(Q.values()); test=lambda x:x[(x.busy>=4)&(x.n>5)]
    for m,q in Q.items(): b=q[q.busy>=4]; f=b[b.fill>0]; print(f"{m}: busy days with an order {b.date.nunique()}, of those with more than five {b[b.n>5].date.nunique()}, orders {len(b)}, filled {len(f)}, all filled {f.R.mean():+.3f}R, the plan's choice (up to five a day) {f[f.up<=5].R.mean():+.3f}R on {len(f[f.up<=5])} trades, {100*((f[f.up<=5].res-.3)>0).mean():.0f}% win")
    both=pd.concat(Q.values()); both['date']=both.date.astype(str)+both.mk
    print('MAIN TEST'); [line(m,test(q)) for m,q in Q.items()]; line('both together',test(both))
    for m,q in Q.items(): x=test(q); d=draws(x); t=x[(x.up<=5)&(x.fill>0)].R.mean(); print(f'  {m}: 2,000 random picks average {d.mean():+.3f}R, the strongest beat {100*(d<t).mean():.0f}% of them')
    print('SIDE CHECKS')
    for m,q in Q.items():
        for a,b in ((2003,2014),(2015,2020),(2021,2026)) if m=='KOSDAQ' else ((2015,2020),(2021,2026)): line(f'{m} {a}-{b}',test(q[q.date.dt.year.between(a,b)]))
    for m,q in Q.items(): line(f'{m}, busy from 1.5x',q[(q.busy>=1.5)&(q.n>5)])
    line('both, busy from 1.5x',both[(both.busy>=1.5)&(both.n>5)])
    for m,k,s,tax in MK:
        x=test(Q[m]).copy(); f=x.fill>0; base=x.R.copy(); u=3*x.ap/(1-x.ap/100)
        x['R']=np.where(f,(x.res-.3)/10,0); line(f'{m} in % of the trade / 10',x)
        x['R']=np.where(f,base-tax/u,0); line(f'{m} with share tax {tax}%',x)
        x['R']=np.where(f,base-tax/u-np.where(x.how==2,(100+x.res)*.01/u,0),0); line(f'{m} + stops 1% worse',x)
        r=np.where(x.lockstop,np.minimum(x.lockres,x.res),x.res); x['R']=np.where(f,(r-.3-tax)/u-np.where(x.how==2,(100+r)*.01/u,0),0); line(f'{m} + no sale on limit days',x); print(f'     stops {int((x.how==2).sum())}, on a limit day {int(x.lockstop.sum())}')
    for m,q in Q.items():
        x=test(q); d=x.groupby('date').apply(lambda d:d[(d.up<=5)&(d.fill>0)].R.sum()-(d.R*5/d.n).sum(),include_groups=False).sort_values(); print(f'  {m}: best days for the ranking', {str(k.date()):round(v,1) for k,v in d.tail(4).items()},'worst',{str(k.date()):round(v,1) for k,v in d.head(4).items()})

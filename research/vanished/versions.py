# Step 2: versions A, B and C of PLAN.md. Saves every order with its sell-off ratio.
import numpy as np, pandas as pd, json, sys
from engine import *
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 1
z=np.load('mat.npz',allow_pickle=True); D=z['D'];S=z['S'];M=z['M'];O,H,L,C,V,ok=[z[k].copy() for k in('O','H','L','C','V','ohl')]
nt=pd.read_csv('dl/rel/no_trade_days.csv',parse_dates=['date']); a=np.searchsorted(D,nt.date.values); j=np.searchsorted(S,nt.ticker.values.astype(str)); g=(a<len(D))&(j<len(S)); a,j,t,dt_=a[g],j[g],nt.ticker.values[g],nt.date.values[g]; g=(D[a]==dt_)&(S[j]==t.astype(str)); a,j=a[g],j[g]
was=np.isfinite(C[a,j]).sum()
for X in(O,H,L,C,V): X[a,j]=np.nan
ok[a,j]=False
O2,H2,L2,n=borrow(O,H,L,C,ok,D,SEED); q=frame(orders(O2,H2,L2,C,V,ok,10e6),D,S)
q['member']=M[q.i.astype(int),q.j.astype(int)]; q['base']=q.sym.str.split('-').str[0].str.replace('.','-',regex=False)
last=pd.Series({S[k]:D[np.where(np.isfinite(C[:,k]))[0][-1]] for k in range(len(S))}); q['gone']=q.sym.map(last)<np.datetime64('2026-12-01')
old=pd.read_csv('/home/claude/collab/ai-collab/simulator/data/dips.csv.gz',parse_dates=['date']); old['base']=old.symbol.str.split(':').str[-1].str.replace('.','-',regex=False).str.replace('/','-',regex=False)
P=[(2003,2008),(2009,2014),(2015,2020),(2021,2026)]; out=[]
for a,b in P:
    o=old[old.list==f'us{a}']; lo=o.date.min(); start=np.searchsorted(D,np.datetime64(f'{a}-01-02')); mem=set(S[M[start]]); Q=q[q.sym.isin(mem)&(q.date.dt.year>=a)&(q.date.dt.year<=b)].copy()
    # found = same day, same ATR and same six-month gain (names change). Days with 25 orders were cut off, so only gains above that day's lowest should be there
    by={d:g[['atr_pct','six_month_gain_pct']].values for d,g in o.groupby('date')}; Q['ratio']=busy(Q)
    def look(d,ap,mom):
        g=by.get(d)
        if g is None or(len(g)>=25 and mom<g[:,1].min()+1.5): return np.nan
        return float(((np.abs(g[:,0]-ap)<.11)&(np.abs(g[:,1]-mom)<1.6)).any())
    chk=Q[Q.mom>=21]; hit=pd.Series([look(*k) for k in zip(chk.date,chk.ap,chk.mom)],index=chk.index).groupby(chk.sym).mean().dropna()
    # a company the old test did not have: it should have appeared on busy days and never did, or it is gone and gave no sign
    had={s for s in mem if (hit[s]>.5 if s in hit.index else last[s]>=np.datetime64('2026-12-01'))}
    A=Q[Q.sym.isin(had)].copy(); A['ratio']=busy(A); out+=[A.assign(v='A',per=a),Q.assign(v='B',per=a)]
    miss=mem-had; print(a,'first old order',str(lo)[:10],'members',len(mem),'old test had',len(had),'missing',len(miss),'of them gone',sum(last[s]<np.datetime64('2026-12-01') for s in miss),'still trading:',[s for s in miss if last[s]>=np.datetime64('2026-12-01')][:12])
Q=q[q.member&(q.date.dt.year>=2002)].copy(); Q['ratio']=busy(Q); Q=Q[Q.date.dt.year>=2003]; Q['per']=np.select([Q.date.dt.year<=2008,Q.date.dt.year<=2014,Q.date.dt.year<=2020],[2003,2009,2015],2021); out.append(Q.assign(v='C'))
R=pd.concat(out); R['R']=netR(R); R['ret']=R.res-.3; R.to_pickle(f'versions{SEED}.pkl'); print('no-trade rows blanked',was,'orders saved',len(R))

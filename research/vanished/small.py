# Second step of PLAN.md: the lists of January 2021 with the S&P 400 and 600, every US stock incl. vanished. Closing prices only, so days borrow their shape from S&P 500 members.
import numpy as np, pandas as pd, json, sys, os
from engine import *
SEED=int(sys.argv[1]) if len(sys.argv)>1 else 1
os.chdir('/home/claude/research'); sys.path.insert(0,'.')
import uss_lib as u
os.chdir('/home/claude/surv'); UD=u.dates.values.astype('datetime64[ns]'); TK=u.M.index.astype(str).values
z=np.load('mat.npz',allow_pickle=True); D5=z['D'].astype('datetime64[ns]'); S5=z['S']
L={t.replace('.','/') for f in('sp400','sp600') for t in open(f'lists/{f}_jan2021.txt').read().split()}|{t.replace('.','/').replace('-','/') for t in json.load(open('/home/claude/trading-tracker/backtest/data/sp500_members.json'))['2021']}
old=pd.read_csv('/home/claude/collab/ai-collab/simulator/data/dips.csv.gz',parse_dates=['date']); o=old[old.list=='us2021'].copy(); o['base']=o.symbol.str.split(':').str[-1].str.replace('.','/',regex=False).str.replace('-','/',regex=False)
print('names on the pages',len(L),'old symbols on them',f'{100*o.base.drop_duplicates().isin(L).mean():.0f}%',list(o.base.drop_duplicates()[~o.base.drop_duplicates().isin(L)])[:15])
pos={t:i for i,t in enumerate(TK)}; j=[pos[t] for t in sorted(L) if t in pos and np.isfinite(u.px[:10,pos[t]]).any()]; j=np.array(j); sy=TK[j]; print('trading in February 2021',len(j),'gone since',int(u.gone[j].sum()),'not found',len(L)-len(j))
# common days
days=np.intersect1d(UD,D5); a=np.searchsorted(UD,days); b=np.searchsorted(D5,days); print('days',len(UD),'in both',len(days),str(days[0])[:10],str(days[-1])[:10])
C=u.adj[a][:,j]; V=(u.px*u.vo)[a][:,j]; don=[k for k in range(len(S5)) if z['ohl'][b,k].mean()>.99]; X={f:z[f][b][:,don] for f in 'OHLC'}
C2=np.hstack([C,X['C']]); ok=np.hstack([np.zeros_like(C,bool),z['ohl'][b][:,don]]); n=len(j); E=np.full_like(C,np.nan)
# SAME: a company that the S&P 500 data also has, under any name: same daily moves
c5=z['C'][b]; r5=c5[1:]/c5[:-1]-1; rs=C[1:]/C[:-1]-1; same=[]
for k in range(n):
    with np.errstate(all='ignore'): d_=np.abs(r5-rs[:,[k]]); cnt=np.isfinite(d_).sum(0); md=np.where(cnt>60,np.nanmedian(np.where(np.isfinite(d_),d_,9),axis=0),9)
    q_=np.argmin(md)
    if md[q_]<2e-4: same.append((sy[k],str(S5[q_])))
pd.DataFrame(same,columns=['small','sp500']).to_csv('same.csv',index=False); print('in the S&P 500 data too',len(same),'under another name',[s_ for s_ in same if s_[0].replace('/','-')!=s_[1].split('-')[0].replace('.','-')])
O2,H2,L2,nb=borrow(np.hstack([E,X['O']]),np.hstack([E,X['H']]),np.hstack([E,X['L']]),C2,ok,days,SEED); q=frame(orders(O2[:,:n],H2[:,:n],L2[:,:n],C,V,ok[:,:n],10e6),days,sy); q['gone']=q.sym.isin(sy[u.gone[j]])
had=set(o.base); q=q[q.date>='2021-12-01'].copy(); Q=q.copy(); Q['ratio']=busy(Q)
by={d:g.six_month_gain_pct.values for d,g in o.groupby('date')}
def look(d,mom):
    g=by.get(d)
    if g is None or(len(g)>=25 and mom<g.min()+1.5): return np.nan
    return float((np.abs(g-mom)<.8).any())
chk=Q[Q.mom>=21]; hit=pd.Series([look(*k) for k in zip(chk.date,chk.mom)],index=chk.index).groupby(chk.sym).mean().dropna(); gone=set(sy[u.gone[j]])
# had: found under its own or another name, or still trading and never tested by the 25-a-day limit
keep={s for s in sy if s in had or(hit[s]>.6 if s in hit.index else s not in gone)}; pd.Series(sorted(set(sy)-keep)).to_csv('small_missing.csv',index=False); print('old test had',len(keep),'missing',len(sy)-len(keep),'of them gone',len(gone-keep))
A=q[q.sym.isin(keep)].copy(); A['ratio']=busy(A); R=pd.concat([A.assign(v='A'),Q.assign(v='B')]); R['R']=netR(R); R['had']=R.sym.isin(keep); R['ret']=R.res-.3; R.to_pickle(f'small{SEED}.pkl'); R=R[R.date>='2022-04-01']
def line(x): d=x.groupby('date').R.agg(['sum','size']); m=x.R.mean(); return f'{len(x):5d} trades {100*(x.ret>0).mean():.0f}% win {x.ret.mean():+.2f}% {m:+.3f}R (se {np.sqrt(((d["sum"]-m*d["size"])**2).sum())/len(x):.3f})'
oo=o[(o.date>='2022-04-01')&(o.selloff_ratio>=1.5)]; f=oo[oo.filled==1]; print('OLD, real highs and lows: all busy',len(f),f'{((f.result_pct_before_costs-.3)/(3*f.atr_pct/(1-f.atr_pct/100))).mean():+.3f}R','fill rate',round(oo.filled.mean(),3))
f=oo.sort_values(['date','six_month_gain_pct'],ascending=[True,False]).groupby('date').head(5); f=f[f.filled==1]; print('OLD five strongest',len(f),f'{((f.result_pct_before_costs-.3)/(3*f.atr_pct/(1-f.atr_pct/100))).mean():+.3f}R')
for v in 'AB':
    x=R[(R.v==v)&(R.ratio>=1.5)&(R.mom>=20)]; t=x.sort_values(['date','mom'],ascending=[True,False]).groupby('date').head(5); f=lambda y:y[(y.fill==1)&y.R.notna()]; print(v,'companies',len(keep) if v=='A' else len(j),'all busy',line(f(x)),'| five strongest',line(f(t)),'| fill rate',round(x.fill.mean(),3))
    if v=='B': g=f(x); print('  still trading',line(g[~g.gone]),'\n  gone since   ',line(g[g.gone])); g=f(t); print('  five strongest: still trading',line(g[~g.gone]),'\n                  gone since   ',line(g[g.gone]))
# same orders in both: how good is the borrowed day for small companies?
m=oo.merge(Q,left_on=['date','base'],right_on=['date','sym'],how='inner'); print('orders in both',len(m),'of',len(oo),'ATR real',round(m.atr_pct.mean(),2),'borrowed',round(m.ap.mean(),2),'filled real',round(m.filled.mean(),3),'borrowed',round(m.fill.mean(),3))

# Step 1: does the new engine repeat the orders already behind the website?
import numpy as np, pandas as pd, json, sys
from engine import *
z=np.load('mat.npz',allow_pickle=True); D=z['D'];S=z['S'];M=z['M'];O,H,L,C,V,ok=[z[k] for k in('O','H','L','C','V','ohl')]
O2,H2,L2,n=borrow(O,H,L,C,ok,D); print('borrowed bars',n)
q=frame(orders(O2,H2,L2,C,V,ok,10e6),D,S); q.to_pickle('all_orders.pkl'); print('setups',len(q),'filled',int(q.fill.sum()))
old=pd.read_csv('/home/claude/collab/ai-collab/simulator/data/dips.csv.gz',parse_dates=['date']); old=old[old.list.str.startswith('us')]
q['base']=q.sym.str.split('-').str[0].str.replace('.','-',regex=False)
old['base']=old.symbol.str.split(':').str[-1].str.replace('.','-',regex=False).str.replace('/','-',regex=False)
m=old.merge(q.drop_duplicates(['date','base']),on=['date','base'],how='left')
for l,g in m.groupby('list'):
    known=g[g.base.isin(set(q.base))]; f=known[known.i.notna()]; b=f[(f.filled==1)&(f.fill==1)]
    print(l,'old',len(g),'company in new data',len(known),'same setup found',f'{100*known.i.notna().mean():.1f}%','fill agrees',f'{100*(f.filled==f.fill).mean():.1f}%','both filled',len(b),'mean old',round(b.result_pct_before_costs.mean(),2),'new',round(b.res.mean(),2),'corr',round(b.result_pct_before_costs.corr(b.res),3),'within .3',f'{100*((b.result_pct_before_costs-b.res).abs()<.3).mean():.0f}%')

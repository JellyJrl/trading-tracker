# Price series adjusted for splits only, as on a chart. One matrix per field: days x tickers.
import pandas as pd, numpy as np
p=pd.read_pickle('/home/claude/surv/p95.pkl'); p=p[(p.date>='2001-12-01')].sort_values(['ticker','date']).drop_duplicates(['ticker','date'],keep='last')
m=pd.read_parquet('/home/claude/surv/dl/rel/membership_intervals.parquet'); m=m[m.end.isna()|(m.end>'2003-01-01')]
p=p[p.ticker.isin(m.ticker.unique())].reset_index(drop=True); print('tickers',p.ticker.nunique(),'rows',len(p))
g=p.groupby('ticker'); pc=g.close.shift(1); pa=g.adj_close.shift(1); sp=p.stock_splits.where(p.stock_splits>0,1.0).fillna(1.0)
tot=p.adj_close/pa; raw=p.close/pc
# was the raw close already split-adjusted on split days? compare with the total return
s=p[sp!=1].assign(tot=tot,raw=raw,sp=sp); s['asadj']=(np.log(s.raw/s.tot).abs()<.05); s['astraded']=(np.log(s.raw*s.sp/s.tot).abs()<.05); print(s.groupby('source')[['asadj','astraded']].agg(['mean','size']))
# price return without dividends: total return minus the dividend over the previous close (in today's units)
unit=np.where(np.abs(np.log(raw*sp/tot))<np.abs(np.log(raw/tot)),sp,1.0); prev=pc/unit; r=tot-p.dividends.fillna(0)/prev; r=np.where(np.isfinite(r)&(r>0),r,raw)
# large "dividends" are spin-offs: a chart shows the drop
p['r']=r; big=p[(p.dividends/prev>.10)&(p.date>='2003-01-01')]; print('days with a payout over 10% of the price',len(big)); print(p[(np.abs(np.log(p.r))>.6)&(p.date>='2003-01-01')][['date','ticker','close','r','dividends','stock_splits','source']].tail(12).to_string())
p['C']=p.groupby('ticker').r.transform(lambda x:x.fillna(1).cumprod())
ok=p.high.notna()&p.low.notna()&p.open.notna()&(p.close>0)&(p.high>=p.low*.999)
for f in('open','high','low'): p[f[0].upper()]=np.where(ok,p.C*p[f]/p.close,np.nan)
bad=ok&((p.H<p.C*.995)|(p.L>p.C*1.005)); print('odd bars',bad.sum()); p['V']=p.volume*p.close          # turnover in dollars, right for raw or split-adjusted pairs
D=np.sort(p.date.unique()); S=np.sort(p.ticker.unique()); di=np.searchsorted(D,p.date.values); si=np.searchsorted(S,p.ticker.values); out={}
for f in 'OHLCV': a=np.full((len(D),len(S)),np.nan); a[di,si]=p[f].values; out[f]=a
b=np.full((len(D),len(S)),False); b[di,si]=ok.values; out['ohl']=b
M=np.zeros((len(D),len(S)),bool)
for t,a,e in m.itertuples(index=False):
    if t in set(S[[np.searchsorted(S,t)]]) if np.searchsorted(S,t)<len(S) else False: j=np.searchsorted(S,t); M[(D>=np.datetime64(a))&((D<np.datetime64(e)) if pd.notna(e) else True),j]=True
nt=pd.read_csv('/home/claude/surv/dl/rel/no_trade_days.csv'); print(nt.columns.tolist(),len(nt)); 
print('members a day',M.sum(1)[[300,1500,3000,4500,-1]]); np.savez('/home/claude/surv/mat.npz',D=D,S=S.astype(str),M=M,**out); print(len(D),len(S))

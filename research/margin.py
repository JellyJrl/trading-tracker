# How much money the basket ties up: real contract prices, typical margin rates
from tvbook import *
use(PT); D=fut.don(200); MP='pst/data/futures/multiple_prices_csv/'; Q={}
for c in K24:
    d=pd.read_csv(MP+c+'.csv',usecols=lambda x:x in('DATETIME','PRICE')); d['DATETIME']=pd.to_datetime(d['DATETIME']); q=d.dropna().groupby(d['DATETIME'].dt.normalize())['PRICE'].last(); q=q[q.index.dayofweek<5]
    tv=PT[c]; j=q.index[-1]; x=q.reindex(PT.index).ffill(limit=8); x[x.index>j]=tv[tv.index>j]; Q[c]=x
Q=pd.DataFrame(Q); s=D[K24].fillna(0); w=fut.weights(K24); live=PT[K24].notna(); ww=live*w; ww=ww.div(ww.sum(axis=1),axis=0)
base=((s*ww).shift(1)*fut.Z[K24].fillna(0)).sum(axis=1); pv=base.rolling(250,min_periods=60).std().shift(1)
rate={'Equity':.08,'Bond':.025,'FX':.035,'Metal':.10,'Energy':.12,'Ags':.08}
unit=(Q/fut.sd[K24]).clip(upper=3000)     # dollars of contract per dollar of daily movement
lev=(0.15/16/pv).clip(upper=60); pos=(s*ww).abs().mul(lev,axis=0); notional=(pos*unit); m=notional.mul(pd.Series({c:rate[CLS[c]] for c in K24}),axis=1).sum(axis=1)
for a,b in (('2003','2012'),('2013','2020'),('2021','2026')):
    print(a,b,'gross size of the basket at 15%%: typical %.1fx, 90th %.1fx, max %.1fx the account | margin typical %.0f%%, 90th %.0f%%, max %.0f%%'%(*[notional.sum(axis=1).loc[a:b].quantile(q) for q in (.5,.9,1)],*[100*m.loc[a:b].quantile(q) for q in (.5,.9,1)]))
print('now: size %.1fx, margin %.0f%%'%(notional.sum(axis=1).iloc[-1],100*m.iloc[-1])); print((notional.iloc[-1]*98418).round(0).to_dict())
b90=pd.Timestamp('1990-01-01'); json.dump({int((d-b90).days):round(float(x),4) for d,x in m.items() if d>=pd.Timestamp('2002-12-01') and np.isfinite(x)},open('basket_margin15.json','w'))
json.dump({int((d-b90).days):round(float(x),4) for d,x in (notional.sum(axis=1)/20).items() if d>=pd.Timestamp('2002-12-01') and np.isfinite(x)},open('basket_margin15_20to1.json','w'))

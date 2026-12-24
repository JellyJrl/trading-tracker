# Daily signal, size and price change of each basket market, so the plan simulator can hold real contracts
from tvbook import *
import sys
use(PT); D=fut.don(200); cols=K24
w=fut.weights(cols); live=PT[cols].notna(); ww=live*w; ww=ww.div(ww.sum(axis=1),axis=0); s=D[cols].where(PT[cols].notna()).fillna(0)
base=((s*ww).shift(1)*fut.Z[cols].fillna(0)).sum(axis=1); pv=base.rolling(250,min_periods=60).std().shift(1)
U=dict(SP500=5,NASDAQ=2,DAX=1.0676,NIKKEI=.5,US2=2000,US10=100,US30=100,BUND=1067.6,EUR=12500,JPY=1250000,AUD=10000,CAD=10000,MXP=500000,GBP=6250,GOLD=1,SILVER=100,COPPER=2500,PLAT=10,CRUDE_W=100,GAS_US=1000,CORN=5,WHEAT=5,SOYBEAN=5,SUGAR11=1120)
b90=pd.Timestamp('1990-01-01'); idx=PT.index[PT.index>='2002-10-01']; dP=fut.dP[cols].fillna(0); S=fut.sd[cols]
out={'cols':cols,'mult':[U[c] for c in cols],'cls':[CLS[c] for c in cols],'last_sd':[float(S[c].iloc[-1]) for c in cols],'days':[]}
for t in idx:
    if t.dayofweek>4: continue
    out['days'].append([int((t-b90).days),round(float(pv[t]),5),[int(x) for x in s.loc[t]],[float('%.5g'%x) if np.isfinite(x) else 0 for x in S.loc[t]],[float('%.6g'%x) for x in dP.loc[t]],[round(float(x),5) for x in ww.loc[t]]])
json.dump(out,open('basket24.json','w')); print(len(out['days']),'days',round(len(open('basket24.json').read())/1e6,1),'MB'); print(pd.DataFrame({'signal':s.iloc[-1],'since':[(s[c]!=s[c].iloc[-1])[::-1].idxmax().date() for c in cols]}).T.to_string())

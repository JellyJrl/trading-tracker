# What the basket would earn on prices with no roll or interest in them, which is how a paper account sees a CFD
import re
src=open('fut.py').read().split("if __name__=='__main__':")[0]
exec(src)
from don2 import book2
MP='pst/data/futures/multiple_prices_csv/'
K24='SP500 NASDAQ DAX NIKKEI US2 US10 US30 BUND EUR JPY AUD CAD MXP GOLD SILVER COPPER PLAT CRUDE_W GAS_US CORN WHEAT SOYBEAN SUGAR11 GBP'.split()
Y={}
for i in P.columns:
    d=pd.read_csv(MP+i+'.csv',usecols=lambda c:c in('DATETIME','PRICE')); d['DATETIME']=pd.to_datetime(d['DATETIME']); s=d.dropna().groupby(d['DATETIME'].dt.normalize())['PRICE'].last(); Y[i]=s[s.index.dayofweek<5]
Q=pd.DataFrame(Y).reindex(P.index).ffill(limit=5); Q=Q.where(Q>0)
import don2, fut
def use(X):
    global P,dP,sd,Z
    for M_ in (don2,fut):
        M_.P=X; M_.dP=X.diff(); M_.sd=M_.dP.ewm(span=35,min_periods=20).std(); M_.Z=(M_.dP/M_.sd.shift(1)).clip(-12,12)
base=P.copy(); D_adj=fut.don(200)
r0,t0=book2(D_adj,cols=K24,band=99); show('futures prices (with roll)',r0)
use(Q); D_raw=fut.don(200)
r1,t1=book2(D_raw,cols=K24,band=99); show('CFD-like prices, signals from them',r1)
r2,t2=book2(D_adj,cols=K24,band=99); show('CFD-like prices, signals from futures',r2)
# by class, gross contribution
for a,l in CL.items():
    c_=[x for x in l if x in K24]; use(base); ra,_=port(D_adj,cols=c_); 
    fut.Z=(Q.diff()/Q.diff().ewm(span=35,min_periods=20).std().shift(1)).clip(-12,12); fut.P=Q; Z=fut.Z; rb,_=fut.port(D_raw,cols=c_); 
    f=lambda r:' '.join('%5.2f'%m(r,a_,b_)[2] for a_,b_ in (('2003-01-01','2012-12-31'),('2013-01-01','2017-12-31'),('2018-01-01','2024-03-28'))); print(f'{a:8s} with roll {f(ra)} | without {f(rb)}')
import json
json.dump({int((d-pd.Timestamp("1990-01-01")).days):round(float(x),6) for d,x in r1.items() if d>=pd.Timestamp("2002-12-01") and x!=0},open('leg_cfd24.json','w'))

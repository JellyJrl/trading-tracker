# Carry: what a contract earns from sitting still. Offline test on the older futures file, 1995 to Mar 2024
from fut import *
import don2
MP='pst/data/futures/multiple_prices_csv/'
def ym(c): c=str(int(c)); return int(c[:4])+(int(c[4:6])-1)/12
R={}
for i in P.columns:
    d=pd.read_csv(MP+i+'.csv'); d['DATETIME']=pd.to_datetime(d['DATETIME']); d=d.dropna(subset=['PRICE','CARRY','PRICE_CONTRACT','CARRY_CONTRACT'])
    g=d.groupby(d['DATETIME'].dt.normalize()).last(); dt=g['CARRY_CONTRACT'].map(ym)-g['PRICE_CONTRACT'].map(ym); x=(g['PRICE']-g['CARRY'])/dt.where(dt!=0); R[i]=x[x.index.dayofweek<5]
ROLL=pd.DataFrame(R).reindex(P.index).ffill(limit=10)      # price earned a year by holding, if the curve stays put
CAR=(ROLL/(sd*16))                                          # the same as a Sharpe ratio
K24='SP500 NASDAQ DAX NIKKEI US2 US10 US30 BUND EUR JPY AUD CAD MXP GOLD SILVER COPPER PLAT CRUDE_W GAS_US CORN WHEAT SOYBEAN SUGAR11 GBP'.split()
if __name__=='__main__':
    print('coverage',CAR[K24].notna().loc['2003':].mean().round(2).to_dict())
    print('average carry (as a Sharpe ratio)',CAR[K24].loc['2003':].mean().round(2).to_dict())
    print(' '*34,' | '.join(['2003-Mar24','2003-12','2013-17','2018-Mar24']))
    for n in (1,30,90,250):
        c=(CAR.ewm(span=n,min_periods=min(n,20)).mean()*3).clip(-2,2); show(f'carry smoothed {n}d, 24',port(c,cols=K24)[0]); 
        if n==90: show('carry 90d, all 48',port(c)[0]); C90=c
    show('carry sign only',port(np.sign(C90),cols=K24)[0])
    D2=don(200); show('trend 200, 24',port(D2,cols=K24)[0])
    for a,l in CL.items(): cc=[x for x in l if x in K24]; show('carry only '+a,port(C90,cols=cc)[0])
    # relative carry inside each class
    rel=C90.copy()
    for a,l in CL.items(): rel[l]=C90[l].sub(C90[l].mean(axis=1),axis=0)
    show('carry against its class',port(rel,cols=K24)[0])
    for w in (.25,.5,.75):
        ra=port(D2,cols=K24)[0]; rb=port(C90,cols=K24)[0]; x=(1-w)*ra+w*rb; v=x.rolling(500,min_periods=250).std().shift(1); show(f'trend+carry, {w:.0%} carry (books)',(x*.2/16/v).fillna(0))
    ra=port(D2,cols=K24)[0]; rb=port(C90,cols=K24)[0]; print('correlation trend/carry',round(ra.corr(rb),2))

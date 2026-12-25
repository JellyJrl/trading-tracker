# Other well-known habits of futures markets, each as a steady-risk basket: same-month seasonality, five-year value, ranking by 12-month gain, faster and slower trends, short-term reversal
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvbook as T, fut
T.use(T.PT); P=T.PT; dP=P.diff(); sd=dP.ewm(span=35,min_periods=20).std(); Z=(dP/sd.shift(1)).clip(-12,12); cls=T.CLS
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(r):
    o=[]
    for a,b in per: y=r[a:b].dropna(); o.append(f"{y.mean()/y.std()*16:+.2f}" if len(y)>200 and y.std()>0 else '  -  ')
    return ' '.join(o)
def run(sig,cols,cost=.01):   # sig known at the close, held from the next day; each market the same risk, groups the same weight
    s=sig[cols].where(P[cols].notna()).fillna(0); w=pd.Series({c:1/sum(cls[x]==cls[c] for x in cols) for c in cols}); q=s*w; r=(q.shift(1)*Z[cols]).sum(axis=1)-(q-q.shift(1)).abs().sum(axis=1).shift(1)*cost; v=r.rolling(250,min_periods=100).std().shift(1); return (r/v*.01).where(np.isfinite(v))
A=list(P.columns); K=T.K24; G={g:[c for c in A if cls[c]==g] for g in ('Equity','Bond','FX','Metal','Energy','Ags')}; com=G['Metal']+G['Energy']+G['Ags']
me=pd.Series(P.index,index=P.index).groupby([P.index.year,P.index.month]).transform('max')==P.index
mz=(dP/sd.shift(21).ffill()).clip(-12,12).fillna(0); mon=mz.groupby([P.index.year,P.index.month]).sum(); mon.index=pd.PeriodIndex([f'{y}-{m:02d}' for y,m in mon.index],freq='M')
has=P.notna().groupby([P.index.year,P.index.month]).mean(); has.index=mon.index; mon=mon.where(has>.8)
def xs(df,cols,n=None):  # rank across markets, -1 to 1
    r=df[cols].rank(axis=1,pct=True); return (r-r.mean(axis=1).values[:,None])*2
# seasonality: average result of the coming calendar month in earlier years (at least 5 of them)
S=pd.DataFrame(index=mon.index,columns=mon.columns,dtype=float)
for i,p in enumerate(mon.index):
    n=p+1; past=mon[(mon.index.month==n.month)&(mon.index<=p)]; S.loc[p]=past.mean().where(past.notna().sum()>=5)
def daily(M): D=M.copy(); D.index=D.index.to_timestamp('M').normalize(); return D.reindex(P.index.union(D.index)).ffill().reindex(P.index)
print('Sharpe 2003-10, 2011-17, 2018-26, all')
for nm,c in (('all markets',A),('24 markets',K),('raw materials',com),('shares',G['Equity']),('bonds',G['Bond']),('currencies',G['FX'])):
    print('same-month seasonality'.ljust(28),nm.ljust(14),sh(run(daily(xs(S,c)),c)),'| by sign',sh(run(daily(np.sign(S)),c)))
for y in (3,5):
    V=-(P-P.shift(250*y))/(sd*np.sqrt(250*y)); 
    for nm,c in (('all markets',A),('raw materials',com),('currencies',G['FX']),('bonds',G['Bond']),('shares',G['Equity'])): print(f'{y}-year value'.ljust(28),nm.ljust(14),sh(run(xs(V,c),c)))
for n in (250,120,60):
    M=(P.shift(20 if n>200 else 0)-P.shift(n))/(sd*np.sqrt(n))
    for nm,c in (('all markets',A),('raw materials',com),('shares',G['Equity'])): print(f'rank by {n}-day gain'.ljust(28),nm.ljust(14),sh(run(xs(M,c),c)))
for n in (20,50,100,200,300): print(f'trend, {n}-day highs/lows'.ljust(28),'24 markets    ',sh(run(fut.don(n),K)))
D=[fut.don(n) for n in (50,100,200,300)]; print('trend, 50/100/200/300 mix'.ljust(28),'24 markets    ',sh(run(sum(D)/4,K)))
for n in (1,3,5,10):
    Rv=-(P-P.shift(n))/(sd*np.sqrt(n))
    for nm,c in (('all markets',A),('shares',G['Equity']),('raw materials',com),('currencies',G['FX'])): print(f'{n}-day losers over winners'.ljust(28),nm.ljust(14),sh(run(xs(Rv,c),c)))

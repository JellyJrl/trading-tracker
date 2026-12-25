# Days with a scheduled Fed decision: hold shares, bonds, gold or the dollar from the evening before to the evening after?
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvfut, io, sys
c=pd.read_csv('dl/fed/c.csv',usecols=['Date','Release Date','Type']); c['Release Date']=pd.to_datetime(c['Release Date'],errors='coerce'); st=c[c.Type.str.contains('Statement',na=False)]['Release Date'].dropna().drop_duplicates().sort_values(); print(c.Type.value_counts().to_dict())
un=pd.to_datetime(['2001-01-03','2001-04-18','2001-09-17','2007-08-10','2007-08-17','2008-01-22','2008-03-11','2008-10-08','2008-03-16','2008-01-21','2010-05-09','2019-10-11','2020-03-03','2020-03-15','2020-03-16','2020-03-23','2020-08-27','2025-08-22']); st=st[~st.isin(un)]; print(len(st),'decisions',st.iloc[0].date(),st.iloc[-1].date(),st.groupby(st.dt.year).size().to_dict())
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k,(d,P,t) in F.items():
    s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-06-01']; cal=P['CME_MINI:ES1!'].dropna().index; P=P.reindex(cal).ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std().shift(1); Z=(dP/sd).clip(-8,8)
fed=pd.Series(False,index=cal); fed[cal.isin(st)]=True; print('found in the price table',int(fed.sum()))
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(x):
    o=[]
    for a,b in per: y=x[a:b].dropna(); n=int(b)-int(a)+1; o.append(f"{y.mean():+.2f} Sh{y.sum()/n/np.sqrt((y**2).sum()/n):+.2f}")
    return ' | '.join(o)
print('average move in daily swings, and yearly Sharpe of holding only then')
for k in ('CME_MINI:ES1!','CME_MINI:NQ1!','CBOT:ZN1!','CBOT:ZB1!','COMEX:GC1!','CME:6E1!','CME:6J1!','NYMEX:CL1!'):
    for lag,nm in ((-3,'three days before'),(-2,'two days before'),(-1,'the day before'),(0,'decision day'),(1,'the day after'),(2,'two days after')): print(k.ljust(15),nm.ljust(18),sh(Z[k].where(fed.shift(lag).fillna(False).astype(bool))))
# The "even weeks" pattern (Cieslak, Morse, Vissing-Jorgensen 2019): shares earn everything in weeks 0, 2, 4 and 6 after a decision. Week 0 runs from the day before to three days after
i=np.arange(len(cal)); fi=np.where(fed.values)[0]; nxt=np.searchsorted(fi,i-1,side='right'); 
last=np.array([fi[fi<=j+1][-1] if (fi<=j+1).any() else -1 for j in i]); cyc=np.where(last>=0,i-last,-99); wk=np.floor((cyc+1)/5)
es=Z['CME_MINI:ES1!']; nq=Z['CME_MINI:NQ1!']; zn=Z['CBOT:ZN1!']
for w in range(0,7): m=pd.Series(wk==w,index=cal); print(f'week {w} after a decision: S&P',sh(es.where(m)),' bonds',sh(zn.where(m)))
ev=pd.Series(np.isin(wk,[0,2,4,6]),index=cal); print('S&P in even weeks',sh(es.where(ev)),' odd weeks',sh(es.where(~ev&(wk>=0))))

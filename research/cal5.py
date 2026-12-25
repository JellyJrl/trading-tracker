# "Time series reversal, an end-of-the-month perspective" (Graziani 2024): the S&P's last week of a month against the next month. And a few cousins
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvfut
F=tvfut.load(); b0=pd.Timestamp('2001-01-01'); X={}
for k,(d,P,t) in F.items():
    s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; X[k]=s[s.index.dayofweek<5]
P=pd.DataFrame(X).sort_index(); P=P[P.index>='2002-06-01']; cal=P['CME_MINI:ES1!'].dropna().index; P=P.reindex(cal).ffill(limit=3); dP=P.diff(); sd=dP.ewm(span=60,min_periods=40).std().shift(1); Z=(dP/sd).clip(-8,8)
d=cal; ym=pd.Series(d.year*12+d.month,index=d); k=ym.groupby(ym).cumcount(); left=ym.groupby(ym).cumcount(ascending=False); per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(x):
    o=[]
    for a,b in per: y=x[a:b].dropna(); n=int(b)-int(a)+1; o.append(f"{y.sum()/n/np.sqrt((y**2).sum()/n):+.2f}")
    return ' '.join(o)
es=Z['CME_MINI:ES1!']; zn=Z['CBOT:ZN1!']
print('S&P next month against the last n days of this one: whole month | first 10 days | up to day -5')
for n in (3,4,5,7,10):
    e=es.where(left<n).groupby(ym).sum(); q=ym.map(e.shift(1)); s=-np.sign(q); print(n,sh(s*es),'|',sh((s*es).where(k<10)),'|',sh((s*es).where(left>=5)),'|| bonds with it',sh((np.sign(q)*zn).where(left>=5)))
# after the window: do prices come back once the month-end flows stop?
gap=(es-zn).groupby(ym).cumsum(); g=ym.map(gap.where(left==5).groupby(ym).max().shift(1))
for n in (2,3,5,8,10): print(f'first {n} days of the new month: bonds short',sh((-zn).where(k<n)),'| S&P with the old gap',sh((np.sign(g)*es).where(k<n)))
# bonds: strength of the window by what bonds did earlier in the month
mb=zn.groupby(ym).cumsum(); b=ym.map(mb.where(left==5).groupby(ym).max()); w=left<5
for nm,m in {'bonds down this month':b<0,'bonds up':b>=0,'down over 2 swings':b<-2,'up over 2 swings':b>2,'S&P ahead of bonds':ym.map(gap.where(left==5).groupby(ym).max())>0,'S&P behind':ym.map(gap.where(left==5).groupby(ym).max())<=0}.items(): print('bond window when'.ljust(18),nm.ljust(24),sh(zn.where(w&m)),f'{(w&m).sum()/5/24:.1f} a year')
y=zn.groupby([zn.index.year]).std(); vol=(dP['CBOT:ZN1!'].rolling(60).std()/P['CBOT:ZN1!']).shift(1); vm=vol.rolling(500,min_periods=250).median(); print('bond window in calm times',sh(zn.where(w&(vol<vm))),' lively',sh(zn.where(w&(vol>=vm))))
gm=gap.shift(1).abs().where(ym==ym.shift(1)); 
for lo,hi in ((0,1),(1,2),(2,4),(4,99)): print(f'S&P window, gap {lo} to {hi} swings',sh((-np.sign(gap.shift(1))*es).where((left<4)&(gm>=lo)&(gm<hi))),f'{((left<4)&(gm>=lo)&(gm<hi)).sum()/24:.0f} days a year')

# Month-end part: is it the futures roll, a few lucky months, or one calendar month? And how much luck could ten tries explain?
import json, numpy as np, pandas as pd
z0=pd.Timestamp('1990-01-01')
def leg(n): d=json.load(open(f'leg_m_{n}.json')); return pd.Series({z0+pd.Timedelta(days=int(k)):v for k,v in d.items()}).sort_index()
b,s=leg('b4'),leg('s451')
mb=b.groupby([b.index.year,b.index.month]).sum(); ms=s.groupby([s.index.year,s.index.month]).sum(); idx=pd.MultiIndex.from_product([range(2003,2027),range(1,13)])
mb=mb.reindex(idx).fillna(0); ms=ms.reindex(idx).fillna(0)
sh=lambda x:f"{x.mean():+.2f} a month, Sharpe {x.mean()/x.std()*np.sqrt(12):+.2f}, up {100*(x>0).mean():.0f}% of {len(x)}"
M=idx.get_level_values(1); Y=idx.get_level_values(0)
print('bonds, contract-change months (2,5,8,11):',sh(mb[np.isin(M,[2,5,8,11])])); print('bonds, other months                     :',sh(mb[~np.isin(M,[2,5,8,11])]))
print('S&P, quarter ends:',sh(ms[np.isin(M,[3,6,9,12])])); print('S&P, others      :',sh(ms[~np.isin(M,[3,6,9,12])]))
print('per calendar month (bonds, S&P):'); 
for m in range(1,13): print(f'{m:3d} bonds {mb[M==m].mean():+.2f}  S&P {ms[M==m].mean():+.2f}  both {(mb+ms)[M==m].mean():+.2f}, up {100*((mb+ms)[M==m]>0).mean():.0f}%')
t=(mb+ms); t=t[(Y<2026)|(M<12)]
print('all:',sh(t)); srt=t.sort_values(); print('without the 10 best months:',sh(srt[:-10])); print('worst months:',srt[:8].round(1).to_dict())
print('t-value',round(t.mean()/t.std()*np.sqrt(len(t)),2)); 
# best of many tries with no effect: 200 tries
rng=np.random.default_rng(1); x=(t-t.mean()).values; best=[max((rng.choice(x,len(x)).mean()/x.std()*np.sqrt(12)) for _ in range(200)) for _ in range(300)]; print('best Sharpe out of 200 useless ideas: typical',round(np.median(best),2),' 1 in 100:',round(np.quantile(best,.99),2))
# second half of each decade etc: rolling 5 years
for a in range(2003,2023,1): y=t[(t.index.get_level_values(0)>=a)&(t.index.get_level_values(0)<a+5)]; print(a,'-',a+4,sh(y))
win=json.load(open('leg_m_win.json')); W=sorted(z0+pd.Timedelta(days=int(k)) for k in win); W=pd.DatetimeIndex(W); k=pd.Series(W.year*12+W.month,index=W); pos=k.groupby(k).cumcount(ascending=False)
print('average gain on each of the last days (5th last ... last), in swings:'); 
for nm,x in (('bonds',b),('S&P',s)): y=x.reindex(W).fillna(0)['2003':]; q=pos.reindex(y.index); print(nm,{int(5-d)-4+0:None for d in []} or [round(y[q==d].mean(),2) for d in (4,3,2,1,0)],' since 2018',[round(y['2018':][q['2018':]==d].mean(),2) for d in (4,3,2,1,0)])

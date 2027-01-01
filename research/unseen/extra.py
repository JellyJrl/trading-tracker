"""Extras, thought of after the main result.  python3 extra.py <folder> <simulator folder>"""
import sys,os,numpy as np,pandas as pd; W,SIM=sys.argv[1:3]; sys.argv=['x',f'{SIM}/data/dips.csv.gz']; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','vanished'))
import contextlib,io
with contextlib.redirect_stdout(io.StringIO()): import oldlists as ol
import ranking as rk, engine
def full(k,m,start):
    q=rk.load(W,m,k,start); q['symbol']=q.sym.astype(str); return q[(q.busy>=4)&(q.n>5)]
B={'KOSDAQ':full('kr','KOSDAQ',2003),'TPEX':full('tw','TPEX',2015),'KOSPI':full('kr','KOSPI',2003),'TWSE':full('twchart','TWSE',2015),'UK':ol.A['UK'],'Thailand':ol.A['Thailand'],'South Africa':ol.A['South Africa']}
C=['date','month','n','up','dn','R','fill']
def tag(D): return pd.concat([x[C].assign(date=x.date.astype(str)+k) for k,x in D.items()])
print('every market outside the US, complete lists for Korea and Taiwan'); rk.line('7 markets',tag(B)); rk.line('7 markets 2013-26',tag({k:x[x.date>='2013-01-01'] for k,x in B.items()})); rk.line('5 markets of the plan',tag({k:x for k,x in B.items() if k not in('KOSDAQ','TPEX')}))
# the two Taiwanese figures near the pass line
o=ol.o; a=o[(o.list=='tw5')&(o.date>='2015-01-22')]; a=ol.prep(a); a=a[(a.fill>0)&(a.up<=5)]; last=o[o.list=='tw5'].date.max()
for k in('twchart','tw'):
    q=rk.load(W,'TWSE',k,2015); q=q[(q.busy>=4)&(q.date>='2015-01-22')&(q.date<='2026-11-05')]; b=q[(q.fill>0)&(q.up<=5)]; r=np.random.default_rng(1)
    ma=a.groupby('month').R.agg(['sum','size']); mb=b.groupby('month').R.agg(['sum','size']); z=ma.join(mb,how='outer',lsuffix='a',rsuffix='b').fillna(0).values; w=r.multinomial(len(z),np.full(len(z),1/len(z)),size=4000)@z; ratio=(w[:,2]/w[:,3])/(w[:,0]/w[:,1])-1
    print(f'TWSE five strongest {k}: old {a.R.mean():.4f}R, complete {b.R.mean():.4f}R, change {100*(b.R.mean()/a.R.mean()-1):.1f}%; months at random: more than a third lower in {100*(ratio<-1/3).mean():.0f}% of draws, above zero in {100*((w[:,2]/w[:,3])>0).mean():.0f}%')
# vanished companies among the filled trades
for k,m,s in(('kr','KOSPI',2013),('kr','KOSDAQ',2003),('twchart','TWSE',2015),('tw','TPEX',2015)):
    z=np.load(f'{W}/{k}.npz'); last=np.array([z['D'][np.where(c)[0][-1]] if c.any() else np.datetime64('1900-01-01') for c in (z['M']>0).T]); gone=set(z['S'][last<z['D'][-1]-np.timedelta64(40,'D')]); q=rk.load(W,m,k,s); q=q[(q.busy>=4)&(q.fill>0)]; g=q.sym.astype(str).isin(gone); f=q.up<=5
    print(f'{m} since {s}: filled {len(q)}, of companies since gone {g.sum()}: {q[g].R.mean():+.3f}R, still listed {q[~g].R.mean():+.3f}R; among the five strongest {(g&f).sum()} of {f.sum()}: {q[g&f].R.mean():+.3f}R against {q[~g&f].R.mean():+.3f}R')

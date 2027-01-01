"""Third question of PLAN.md: the whole plan with the complete Korean and Taiwanese lists, and with KOSDAQ and TPEX added.  python3 account.py <folder> <simulator folder>
Every version misses the same orders (a fifth of them, 60 runs), as in ../vanished/account3.py. US, UK, Thailand and South Africa stay as they are in the public simulator."""
import sys,os,zlib,time,numpy as np,pandas as pd
W,SIM=sys.argv[1:3]; sys.argv=[sys.argv[0]]; sys.path[:0]=[SIM,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','vanished')]
import plan_sim as ps, engine
from multiprocessing import Pool
OLD={d:list(L) for d,L in ps.DIPS.items()}; BASE=ps.lists; F={}
def orders(k,market,name,since):
    q=pd.read_parquet(f'{W}/orders_{k}.parquet'); q=q[q.market==market].copy(); q['busy']=engine.busy(q); q=q[(q.busy>=4)&(q.mom>=20)&(q.date>=since)]
    return [(r.date.toordinal(),dict(list=name,sym=f'{market}:{r.sym}',sell=r.busy,atr=r.ap,gain=r.mom,filled=r.fill>0,res=r.res if r.fill>0 else None,days=int(r.days) if r.fill>0 else 0)) for r in q.itertuples()]
def load(v):
    if not F: F.update(kr5=orders('kr','KOSPI','kr5','2013-01-01'),tw5=orders('twchart','TWSE','tw5','2015-01-22'),kq=orders('kr','KOSDAQ','kq','2013-01-01'),to=orders('twchart','TPEX','to','2015-01-22'))
    new=[]; cut=pd.Timestamp('2015-01-22').toordinal(); ps.NEED.update(kq=4,to=4); ps.TAX.update(kq=.2,to=.3)
    if 'complete' in v: new+=F['kr5']+F['tw5']
    if 'boards' in v: new+=F['kq']+F['to']
    ps.DIPS.clear()
    for d,L in OLD.items(): ps.DIPS[d]=[z for z in L if not('complete' in v and (z['list']=='kr5' or z['list']=='tw5' and d>=cut))]
    for d,z in new: ps.DIPS[d].append(z)
    ps.lists=(lambda y:BASE(y)+(['kq','to'] if y>=2013 else [])) if 'boards' in v else BASE
def missed(start,end,s,pick,n=60):
    keep={d:list(L) for d,L in ps.DIPS.items()}; g=[];w=[];c=[]
    for i in range(n):
        for d,L in keep.items(): ps.DIPS[d]=[{**z,'filled':False} if z['filled'] and zlib.crc32(f"{i}/{d}/{z['list']}/{z['sym']}".encode())%1000<200 else z for z in L]
        rank={'strongest':None,'random':lambda z:zlib.crc32(f"pick{i}/{z['sym']}/{z['res']}/{z['atr']}".encode()),'weakest':lambda z:-z['gain']}[pick]
        x=ps.run(start,end,**s,rank=rank); g.append(x.gain); w.append(x.drop); c.append(len(x.trades))
    for d,L in keep.items(): ps.DIPS[d]=L
    return np.mean(g),np.mean(w),np.mean(c)
def one(j): (a,b),n,v,pick=j; load(v); s=getattr(ps,n); m=missed(a,b,s,pick); return dict(years=a[:4]+'-'+b[2:4],costs=n,orders=v,pick=pick,gain=round(100*m[0],1),drop=round(100*m[1],1),trades=round(m[2]))
if __name__=='__main__':
    t=time.time(); P=(('2018-01-01',ps.END),('2015-01-22','2021-01-01'),('2021-01-01',ps.END)); J=[(p,n,v,'strongest') for p in P for n in('DOCUMENTED','REAL') for v in('old','complete','old+boards','complete+boards')]+[(p,n,v,k) for p in P for n in('DOCUMENTED',) for v in('old','complete') for k in('random','weakest')]
    with Pool(2) as p: T=pd.DataFrame(p.map(one,J,chunksize=1))
    T.to_csv(f'{W}/account.csv',index=False); T['x']=T.gain.round(0).astype(int).astype(str)+'% / '+T['drop'].round(0).astype(int).astype(str)+'% ('+T.trades.astype(str)+')'; print(T.pivot_table(index=['costs','orders','pick'],columns='years',values='x',aggfunc='first',sort=False).to_string()); print(round(time.time()-t),'s')

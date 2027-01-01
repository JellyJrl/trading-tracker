"""Second question of PLAN.md: the plan's Korean and Taiwanese orders against every company on those boards.  python3 mainboards.py <folder> <simulator/data/dips.csv.gz>"""
import sys,os,numpy as np,pandas as pd; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','vanished')); import engine, ranking as rk
W,f=sys.argv[1:3]; o=pd.read_csv(f); o['date']=pd.to_datetime(o.date); o['code']=o.symbol.str.split(':').str[-1]
def prep(q):
    q=q[q.mom>=20].copy(); q['R']=np.where(q.fill>0,engine.netR(q),0.0); g=q.groupby('date'); q['n']=g.code.transform('size'); q['up']=g.mom.rank(ascending=False,method='first'); q['dn']=g.mom.rank(method='first'); q['month']=q.date.dt.year*12+q.date.dt.month; return q
def se(x): d=x.groupby('date').R.agg(['sum','size']); m=x.R.mean(); return np.sqrt(((d['sum']-m*d['size'])**2).sum())/len(x)
def say(n,x):
    a=x[x.fill>0]; t=a[a.up<=5]; print(f"  {n:46s} days {x.date.nunique():4d} orders {len(x):6d} | all filled {len(a):5d}: {a.R.mean():+.3f}R (give or take {se(a):.3f}) | five strongest {len(t):4d}: {t.R.mean():+.3f}R ({se(t):.3f}), {100*((t.res-.3)>0).mean():.0f}% win"); return a.R.mean(),t.R.mean()
for l,k,m,start in (('kr5','kr','KOSPI','2013-01-15'),('tw5','twchart','TWSE','2015-01-22')):
    a=o[(o.list==l)&(o.date>=start)].rename(columns={'atr_pct':'ap','six_month_gain_pct':'mom','result_pct_before_costs':'res','selloff_ratio':'busy'}).copy(); a['fill']=a.filled.astype(float); last=a.date.max()
    q=pd.read_parquet(f'{W}/orders_{k}.parquet'); q=q[q.market==m].copy(); q['code']=q.sym.astype(str); c=set(a.code); lst=set(o[o.list==l].code)
    A=q[q.code.isin(lst)].copy(); A['busy']=engine.busy(A); B=q.copy(); B['busy']=engine.busy(B); print(f'{m} against {l}, {start} to {last.date()}'); cut=lambda x,lo=start,hi=last:prep(x[(x.busy>=4)&(x.date>=lo)&(x.date<=hi)])
    x=say('Old: behind the plan',cut(a)); y=say('A: new data, only the old list (all its setups)',cut(A)); z=say('B: every company on the board',cut(B)); print(f'    B against Old: all {100*(z[0]/x[0]-1):+.0f}%, five strongest {100*(z[1]/x[1]-1):+.0f}%   (fails below -33%)   B against A: {100*(z[0]/y[0]-1):+.0f}%, {100*(z[1]/y[1]-1):+.0f}%')
    b=cut(B); inn=b[b.code.isin(lst)&(b.fill>0)]; out=b[~b.code.isin(lst)&(b.fill>0)]; lastday=q.groupby('code').date.max(); print(f'    filled orders in B from the old list {len(inn)}: {inn.R.mean():+.3f}R, from companies it lacked {len(out)}: {out.R.mean():+.3f}R')
    for lo,hi in (('2003-01-01','2012-12-31'),('2013-01-01','2018-12-31'),('2019-01-01','2026-12-31')):
        w=cut(B,pd.Timestamp(max(lo,'2003-01-01' if k=='kr' else '2015-01-22')),pd.Timestamp(hi))
        if len(w)>50: say(f'  B {lo[:4]}-{hi[:4]}',w)
    print('    ranking on the whole board (not unseen):'); w=cut(B,pd.Timestamp('2003-01-01' if k=='kr' else '2015-01-22'),pd.Timestamp('2026-12-31')); rk.line(m,w[w.n>5]); w=cut(B); rk.line(m+', the plan years',w[w.n>5])

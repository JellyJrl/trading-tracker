"""Builds stock_marks.csv.gz and joint_days.csv.gz from Claude's working files (can't be run without them)."""
import warnings; warnings.filterwarnings('ignore')
import os,sys,json,gzip,csv,datetime as dt; os.chdir('/home/claude/research'); sys.path[:0]=['/home/claude/research','/home/claude/newsim']
import numpy as np,pandas as pd,ohlc,plan_sim as p
OUT='/home/claude/newsim/data/'
# --- calendars
def etf(sym):
    for line in open('bondetf.txt'):
        if line.startswith(sym+'|'):
            s,st,txt=line.rstrip('\n').split('|',2); d=int(st); R=[(d,0,0)]
            for t in txt.split(','):
                if not t: continue
                g=1
                if t[0]=='+': g,t=t[1:].split(':'); g=int(g)
                a,k=[int(x)/1e4 for x in t.split('/')]; d+=g; R.append((d,a,k))
            A=np.array(R); return pd.DataFrame(A[:,1:],index=pd.Timestamp('2001-01-01')+pd.to_timedelta(A[:,0]-1,'D'),columns=['gap','day'])
SPY=etf('AMEX:SPY'); X=ohlc.load(); print('SPY',SPY.index[0].date(),SPY.index[-1].date(),'worst day',((1+SPY.gap)*(1+SPY.day)-1).idxmin())
uscal=[x.toordinal() for x in SPY.index]; ukcal=[x.toordinal() for x in X['ICEEUR:Z1!'].index]
# --- marks known from the features export
F=pd.concat([pd.read_pickle('feat.pkl'),pd.read_pickle('feat_oos.pkl')]); F=F[F.fill==1]; F['o']=F.d+dt.date(2003,1,1).toordinal()
FD={(a,b,c):(r,[c0,c1,c2,c3,c5]) for a,b,c,r,c0,c1,c2,c3,c5 in zip(F.set,F.sym,F.o,F.r,F.c0,F.c1,F.c2,F.c3,F.c5)}
# --- daily closes of US stocks since 2021
z=np.load('uss_panel.npz'); names=[str(n) for n in pd.read_csv('uss_meta.csv',index_col=0).index]; col={n:i for i,n in enumerate(names)}; pd_=[dt.date.fromisoformat(l.strip()).toordinal() for l in open('uss_dates.csv')]; r=z['r']
import bisect
def nextdays(cal,o,n): i=bisect.bisect_right(cal,o); return cal[i:i+n]
rows=[]; chk=[]; n=[0,0,0,0]
for d in sorted(p.DIPS):
    for q in p.DIPS[d]:
        if not q['filled']: continue
        L=q['list']; key=(L,q['sym'],d); f=FD.get(key); end=d+q['days']; cal=uscal if L[:2]=='us' else ukcal; m={}
        if f:
            dd=nextdays(cal,d,6); 
            for i,v in zip((0,1,2,3,5),f[1]):
                if i<len(dd) and v==v and dd[i]<end: m[dd[i]]=(v,'k')
        if L=='us2021' and q['sym'] in col:
            c=col[q['sym']]; i=bisect.bisect_right(pd_,d); lev=1/(1-q['atr']/100); extra={}; bad_=False
            while i<len(pd_) and pd_[i]<end:
                x=r[i,c]
                if not np.isfinite(x): break
                lev*=1+x; v=100*(lev-1); o=pd_[i]
                if o in m: chk.append((m[o][0],v)); bad_|=abs(m[o][0]-v)>1.5
                else: extra[o]=(v,'p')
                i+=1
            if not bad_: m.update(extra)
            else: n[2]+=1
        n[0]+=1; n[1]+=bool(m) 
        for o,(v,s) in sorted(m.items()): rows.append((dt.date.fromordinal(d),L,q['sym'],o-d,round(v,2),s))
print('US trades where the two sources disagree, TradingView only:',n[2]); print('filled dip orders',n[0],'with at least one price',n[1],'price rows',len(rows))
c=np.array(chk); print('US closes against TradingView, same trade and day:',len(c),'correlation',np.corrcoef(c.T)[0,1].round(3),'median gap',np.median(abs(c[:,0]-c[:,1])).round(2),'share within 1 point',(abs(c[:,0]-c[:,1])<1).mean().round(3))
with gzip.open(OUT+'stock_marks.csv.gz','wt',newline='') as h: w=csv.writer(h); w.writerow('date list symbol days_after price_vs_entry_pct source'.split()); w.writerows(rows)
# --- moves in per cent of everything the plan can hold, day by day
from tvbook import PT
B=json.load(open('basket16.json')); co=B['cols']; J=pd.DataFrame(index=PT.index); LV={}
for k in co:
    f='pst/data/futures/multiple_prices_csv/'
    fn=next((f+x+'.csv' for x in (k,k+'_micro',k+'-mini',k+'_mini') if os.path.exists(f+x+'.csv')),None); lev=PT[k].copy()
    if fn:
        a=pd.read_csv(fn,index_col=0,parse_dates=True)['PRICE'].dropna(); a=a.groupby(a.index.normalize()).last(); s=a.reindex(PT.index).ffill(limit=5)
        if k in('JPY',) and s.dropna().iloc[-1]>1: s/=1e4 if s.dropna().iloc[-1]>50 else 100
        # the joined-up TradingView price drifts away from the real one with every contract change: fade that gap out between March 2024 and today
        q=(s/PT[k]).loc['2023-12':'2024-03'].median(); w=((PT.index-pd.Timestamp('2024-03-28')).days/(pd.Timestamp('2026-12-23')-pd.Timestamp('2024-03-28')).days).values.clip(0,1); lev=s.where(PT.index<='2024-03-28').combine_first(PT[k]*(q+(1-q)*w)); lev=lev.where(lev>0).ffill(); print(k,'real price / joined-up price in early 2024',round(q,3))
    else: print('no level file',k)
    LV[k]=lev; J[k]=(PT[k].diff()/lev.shift(1)).clip(-.35,.35)
for s,k in (('BITSTAMP:BTCUSD','btc'),('BITSTAMP:ETHUSD','eth')):
    c=X[s].c; J[k]=c[c.index.dayofweek<5].pct_change().reindex(J.index)
J['spy_gap']=SPY.gap.reindex(J.index); J['spy_day']=SPY.day.reindex(J.index); J=J[(J.index>='2002-01-04')&(J.index<='2026-12-23')]
# size of one usual day in per cent, each day (to turn the simulator's usual days into prices)
U=pd.DataFrame({k:pd.Series({pd.Timestamp('1990-01-01')+pd.Timedelta(days=x[0]):x[3][i] for x in B['days']}) for i,k in enumerate(co)}); 
for k in co: J['u_'+k]=(U[k].reindex(J.index).ffill()/LV[k].reindex(J.index))
print((J[co].abs().max()*100).round(1).to_dict()); print(J[[f'u_{k}' for k in co]].iloc[-3].mul(100).round(2).to_dict())
for a in ('2008-10-15','2020-03-12','2020-03-16','2024-08-05','2025-04-04'): print(a,(J.loc[a,['SP500','spy_gap','spy_day','NASDAQ','NIKKEI','US30','GOLD','CRUDE_W','btc']]*100).round(1).to_dict())
J.round(5).to_csv(OUT+'joint_days.csv.gz',index_label='date',compression='gzip')

# how hard the plan's kind of US stock falls on bad days: every S&P 1500 dip the plan could have bought, the 10 days after the order, stops ignored
import collections
by=collections.defaultdict(dict)
for d in p.DIPS:
    for q in p.DIPS[d]:
        if q['list']!='us2021' or q['sell']<1.5 or q['gain']<20 or q['sym'] not in col: continue
        i=bisect.bisect_right(pd_,d)
        for k in range(i,min(i+10,len(pd_))):
            x=r[k,col[q['sym']]]
            if np.isfinite(x) and abs(x)<.6: by[pd_[k]][q['sym']]=float(x)
spy={x.toordinal():(1+a)*(1+b)-1 for x,a,b in zip(SPY.index,SPY.gap,SPY.day)}
with open(OUT+'dip_stocks_by_day.csv','w',newline='') as h:
    w=csv.writer(h); w.writerow(['date','stocks','average_move','sp500_move'])
    for d in sorted(by):
        if d in spy: w.writerow([dt.date.fromordinal(d),len(by[d]),round(np.mean(list(by[d].values())),5),round(spy[d],5)])

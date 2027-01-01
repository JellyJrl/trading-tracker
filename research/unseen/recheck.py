# Second way to the main number, written from PLAN.md without using ranking.py: plain loops, results in R worked out from entry, stop and exit
import sys,random,collections,pandas as pd
W=sys.argv[1]; random.seed(7); T=[[0,0],[0,0]]; TT={}
for k,market,start in(('kr','KOSDAQ','2003-01-01'),('tw','TPEX','2015-01-01'),('twchart','TPEX','2015-01-01')):
    q=pd.read_parquet(f'{W}/orders_{k}.parquet'); q=q[q.market==market]; cnt=collections.Counter(q.date); day=min(cnt); hist=[]; busy={}
    while day<=max(cnt):
        if day.weekday()<5:
            if len(hist)>=60: h=sorted(hist[-250:]); busy[day]=cnt.get(day,0)/max(1,h[len(h)//2])
            hist.append(cnt.get(day,0))
        day+=pd.Timedelta(days=1)
    D=collections.defaultdict(list)
    for r in q.itertuples():
        if r.mom>=20 and str(r.date)[:10]>=start and busy.get(r.date,0)>=4:
            x=None
            if r.fill: entry=100.0; atr_over_entry=(r.ap/100)/(1-r.ap/100); risk=300*atr_over_entry; x=(r.res-.3)/risk     # entry one ATR below the close
            D[r.date].append((r.mom,x))
    D={d:L for d,L in D.items() if len(L)>5}; s=[x for L in D.values() for _,x in sorted(L,key=lambda z:-z[0])[:5] if x is not None]; m=[]
    for _ in range(400):
        p=[x for L in D.values() for _,x in random.sample(L,5) if x is not None]; m.append(sum(p)/len(p))
    print(k,market,len(D),'days; five strongest',len(s),f'trades {sum(s)/len(s):+.3f}R; random {sum(m)/len(m):+.3f}R')

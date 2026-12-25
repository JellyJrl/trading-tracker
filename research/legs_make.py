# coin legs in the format of plan.js for any on/off rule: buy at the open after the signal, stop a fixed % under the entry checked against each day's low, sell at the open after the signal ends
import numpy as np, pandas as pd, ohlc
X=ohlc.load(); T0=pd.Timestamp('1990-01-01')
def sma(c,n): return (c>c.rolling(n).mean()).values
def don(c,n):
    hi=c.rolling(n).max().values; lo=c.rolling(n).min().values; m=(hi+lo)/2; v=c.values; o=np.zeros(len(v),bool); s=False
    for i in range(len(v)): s=True if v[i]>=hi[i] else False if (s and v[i]<m[i]) else s; o[i]=s
    return o
def leg(x,sg,stop=10,cost=.1,mode=0):
    o,l,c=x.o.values,x.l.values,x.c.values; k=cost/100; pos=0; ep=np.nan; wait=False; out=[]; last=0
    for i in range(1,len(c)):
        prev=pos; sig=bool(sg[i-1])
        if not sig or (mode==1 and c[i-1]>ep): wait=False
        want=sig and not wait; code=''; r=0
        if prev and want:
            sl=ep*(1-stop/100)
            if l[i]<=sl: r=min(o[i],sl)/c[i-1]-1-k; code='s'; pos=0; wait=True
            else: r=c[i]/c[i-1]-1; code='h'
        elif not prev and want:
            ep=o[i]; sl=ep*(1-stop/100)
            if l[i]<=sl: r=sl/o[i]-1-2*k; code='b'; wait=True
            else: r=c[i]/o[i]-1-k; code='e'; pos=1
        elif prev: r=o[i]/c[i-1]-1-k; code='x'; pos=0
        if code: d=(x.index[i]-T0).days; out.append(f'{d-last}:{round(r*10000)}{code}'); last=d
    return ';'.join(out)+';'
R={'sma50':lambda c:sma(c,50),'sma20':lambda c:sma(c,20),'sma30':lambda c:sma(c,30),'don20':lambda c:don(c,20),'don10':lambda c:don(c,10),'don30':lambda c:don(c,30),'don50':lambda c:don(c,50),'don100':lambda c:don(c,100)}
L=[]
for s in ('BITSTAMP:BTCUSD','BITSTAMP:ETHUSD','BITSTAMP:XRPUSD'):
    for n,f in R.items():
        for st in (10,):
            L.append(f'LEG {s}/{n}/{st}/0 '+leg(X[s],f(X[s].c),st))
for s in ('TVC:GOLD',):
    for n in (50,100,200):
        L.append(f'LEG {s}/don{n}/5/0 '+leg(X[s],don(X[s].c,n),5,.04))
open('legs_new.txt','w').write('\n'.join(L)+'\n'); print(len(L),'legs')

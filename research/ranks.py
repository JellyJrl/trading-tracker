# Which of the dip setups do best on busy days? By six-month gain and by ATR, in every market
import collections,datetime as dt,math,sys
import numpy as np
B=dt.date(2003,1,1); T=collections.defaultdict(list)
for fn in ['orders.txt','more1.txt']+sys.argv[1:]:
    st='';sy=[]
    for l in open(fn):
        l=l.rstrip('\n')
        if l.startswith('SET '): st=l[4:]
        elif l.startswith('SYMS '): sy=l[5:].split(' ')
        elif l[:1]=='D':
            a,tb,*r=l.split(' '); d=int(a[1:]); 
            if float(tb)<1.5: continue
            X=[[float(q) for q in z.split(',')] for z in r]
            for k,f in enumerate(X):
                if len(f)>3: ap=f[1]/10; T[st].append((d,(B+dt.timedelta(d)).year,k,ap,f[2],f[3]/100-.3,((f[3]/100-.3)/(3*ap/(1-ap/100))),len(X)))
def s(x): 
    x=np.array(x); return f'{len(x):5d} {x.mean():+.3f}R' if len(x)>14 else f'{len(x):5d}    -   '
for st,X in T.items():
    print(f'{st:8s} rank 1-2 {s([t[6] for t in X if t[2]<2])} | 3-5 {s([t[6] for t in X if 2<=t[2]<5])} | 6-12 {s([t[6] for t in X if 5<=t[2]<12])} || gain 20-40% {s([t[6] for t in X if t[4]<40])} | 40-70 {s([t[6] for t in X if 40<=t[4]<70])} | 70-120 {s([t[6] for t in X if 70<=t[4]<120])} | 120+ {s([t[6] for t in X if t[4]>=120])} || ATR 3-4 {s([t[6] for t in X if t[3]<4])} | 4-6 {s([t[6] for t in X if 4<=t[3]<6])} | 6-10 {s([t[6] for t in X if t[3]>=6])}')

# Top 5 picks a day, averaged by day, against how broad the sell-off was
import collections,datetime as dt,sys
import numpy as np
B=dt.date(2003,1,1); T=collections.defaultdict(list)
for fn in ['orders.txt','more1.txt']+sys.argv[1:]:
    st='';sy=[]
    for l in open(fn):
        l=l.rstrip('\n')
        if l.startswith('SET '): st=l[4:]
        elif l.startswith('SYMS '): sy=l[5:].split(' ')
        elif l[:1]=='D':
            a,tb,*r=l.split(' '); X=[[float(q) for q in z.split(',')] for z in r][:5]; v=[(f[3]/100-.3)/(3*(f[1]/10)/(1-f[1]/1000)) for f in X if len(f)>3]
            if v: T[st].append((int(a[1:]),float(tb),np.mean(v),len(v),len(X)))
E=[1.5,2,3,5,8,99]
print('market   '+' '.join(f'  busy {a}-{b}x'.ljust(24) for a,b in zip(E,E[1:])))
for st,X in T.items():
    o=[]
    for a,b in zip(E,E[1:]):
        x=np.array([t[2] for t in X if a<=t[1]<b]); o.append(f'{len(x):4d} days {x.mean():+.3f}R t{x.mean()/x.std()*len(x)**.5:+4.1f}'.ljust(24) if len(x)>9 else f'{len(x):4d} days'.ljust(24))
    print(f'{st:8s}',' '.join(o))

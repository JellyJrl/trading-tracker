# Could the good markets have been picked in advance? Top-5 picks averaged by day, first half against second half
import collections,datetime as dt,sys
import numpy as np
B=dt.date(2003,1,1); T=collections.defaultdict(list); fam={'ca2015':'ca','ca2021':'ca','jp2015':'jp','jp2021':'jp','au2017':'au','au2021':'au','eu2015':'eu','eu2021':'eu','us2003':'us','us2009':'us','us2015':'us','us2021':'us','uk2015':'uk','uk2021':'uk'}
for fn in ['orders.txt','more1.txt','more_r5.txt','more_thid.txt','more_x.txt']:
    st=''
    for l in open(fn):
        l=l.rstrip('\n')
        if l.startswith('SET '): st=l[4:]
        elif l[:1]=='D':
            a,tb,*r=l.split(' '); X=[[float(q) for q in z.split(',')] for z in r][:5]; v=[(f[3]/100-.3)/(3*(f[1]/10)/(1-f[1]/1000)) for f in X if len(f)>3]; d=int(a[1:]); y=(B+dt.timedelta(d)).year
            if v: T[fam.get(st,st)].append((d,y,float(tb),np.mean(v),len(v)))
def g(X,a,b,lo,hi=999):
    x=np.array([t[3] for t in X if a<=t[1]<=b and lo<=t[2]<hi]); return f'{len(x):4d} days {x.mean():+.3f}R t{x.mean()/x.std()*len(x)**.5:+4.1f}' if len(x)>7 else f'{len(x):4d} days              '
print('         ',' | '.join(x.ljust(25) for x in ('2013-20, 1.5-3x','2013-20, 3x+','2013-20, 4x+','2021-26, 1.5-3x','2021-26, 3x+','2021-26, 4x+')))
for k in ['us','uk','kr5','tw5','th1','th3','id3','jp','eu','ca','au','hk5','il3','sr5','za1','za5','in2021']:
    if k in T: X=T[k]; print(f'{k:9s}',' | '.join([g(X,2013,2020,1.5,3),g(X,2013,2020,3),g(X,2013,2020,4),g(X,2021,2026,1.5,3),g(X,2021,2026,3),g(X,2021,2026,4)]))

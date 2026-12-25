# Month-end part, final candidates with real stops (2010-26 highs and lows; closes only before 2010), written out for the account runs
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, ohlc, tvfut, json
X=ohlc.load(); F=tvfut.load(); b0=pd.Timestamp('2001-01-01')
def full(k):
    a=X[k]; d,P,t=F[k]; s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; s=s[(s.index.dayofweek<5)&(s.index>='2002-06-01')]
    # before 2010 only closes: high and low taken as the larger and smaller of the two closes
    old=s[s.index<a.index[0]]; f=a.c.iloc[0]/ (s.asof(a.index[0])/1.0); q=pd.DataFrame({'c':old*f}); q['o']=q.c.shift(1).fillna(q.c); q['h']=q[['o','c']].max(axis=1); q['l']=q[['o','c']].min(axis=1)
    return pd.concat([q[['o','h','l','c']],a])
A={k:full(v) for k,v in {'ES':'CME_MINI:ES1!','ZN':'CBOT:ZN1!','ZB':'CBOT:ZB1!','ZF':'CBOT:ZF1!'}.items()}
cal=A['ES'].index; cal=cal[(cal.dayofweek<5)&(cal<='2026-12-23')]; A={k:a.reindex(cal).ffill(limit=3) for k,a in A.items()}
ret={k:a.c.pct_change() for k,a in A.items()}; sd={k:r.ewm(span=60,min_periods=40).std() for k,r in ret.items()}; z={k:(ret[k]/sd[k].shift(1)).clip(-8,8) for k in A}
ym=pd.Series(cal.year*12+cal.month,index=cal); left=ym.groupby(ym).cumcount(ascending=False).values.copy(); first=ym.groupby(ym).cumcount().values; m=ym.values; left[m==m[-1]]+=6
gap=(z['ES']-z['ZN']).groupby(ym).cumsum().values
def leg(k,want,stop,cost):
    """want(i): position for day i+1 decided on the evening of day i. Daily result in swings (swing fixed at entry)"""
    a=A[k]; o,h,l,c=a.o.values,a.h.values,a.l.values,a.c.values; S=sd[k].values; out=np.zeros(len(cal)); pos=0; dead=None; n=0; R=[]; t=0
    for i in range(60,len(cal)-1):
        w,tag=want(i)
        if tag==dead: w=0
        if w!=pos:
            out[i]-=cost/2*(abs(w-pos)); n+=1
            if pos: R.append(t); 
            pos=w; e=c[i]; s=S[i]; t=0
        if pos:
            adv=(-(l[i+1]/e-1) if pos>0 else (h[i+1]/e-1))/s
            if adv>=stop: q=pos*(o[i+1]/e-1)/s; q=min(q,-stop); g=q-pos*(c[i]/e-1)/s; pos0=pos; pos=0; dead=tag; out[i+1]+=g-cost/2; t+=g; R.append(t); t=0; n+=1
            else: g=pos*(c[i+1]-c[i])/e/s; out[i+1]+=g; t+=g
    return pd.Series(out,index=cal),n,np.array(R)
bond=lambda i:(1 if left[i+1]<5 else 0,('b',m[i+1]))
def shares(n,mn): return lambda i:(-int(np.sign(gap[i])) if left[i+1]<n and m[i+1]==m[i] and abs(gap[i])>=mn else 0,('s',m[i+1]))
lastgap={}
for i in range(len(cal)): lastgap[m[i]]=gap[i]
def back(n,mn): return lambda i:(int(np.sign(lastgap.get(m[i+1]-1,0))) if first[i+1]<n and abs(lastgap.get(m[i+1]-1,0))>=mn else 0,('r',m[i+1]))
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2003','2026')]
def sh(x):
    o=[]
    for a,b in per: y=x[a:b]; n=int(b)-int(a)+1; mo=y.groupby([y.index.year,y.index.month]).sum(); o.append(f"{y.sum()/n:+5.1f} Sh{mo.mean()/mo.std()*np.sqrt(12):+.2f}")
    return ' | '.join(o)
print('swings a year and Sharpe: 2003-10 | 2011-17 | 2018-26 | all'); K={}
for st in (3,4,5):
    b1,n1,r1=leg('ZN',bond,st,.045); b2,n2,r2=leg('ZB',bond,st,.03); K[f'b{st}']=(b1+b2)/2; print(f'bonds, ten and thirty year, stop {st}'.ljust(50),sh(K[f'b{st}']),f'orders {(n1+n2)/24.5:.0f} a year, won {100*(r1>0).mean():.0f}%')
    for n in (4,5):
        for mn in (0,1,2): s1,n3,r3=leg('ES',shares(n,mn),st,.01); K[f's{st}{n}{mn}']=s1; print(f'S&P last {n} days, gap over {mn}, stop {st}'.ljust(50),sh(s1),f'orders {n3/24.5:.0f} a year, won {100*(r3>0).mean():.0f}% of {len(r3)/24.5:.0f}')
    for n in (2,3,5,8): r0,n4,r4=leg('ES',back(n,1),st,.01); K[f'r{st}{n}']=r0; print(f'S&P back again, first {n} days, stop {st}'.ljust(50),sh(r0),f'orders {n4/24.5:.0f} a year, won {100*(r4>0).mean():.0f}%')
for a,b,c in (('b4','s441',None),('b4','s451',None),('b4','s441','r42'),('b4','s441','r43'),('b4','s441','r45'),('b3','s341','r35')): x=K[a]+K[b]+(K[c] if c else 0); print(f'together {a} {b} {c}'.ljust(50),sh(x))
z0=pd.Timestamp('1990-01-01')
for nm in ('b3','b4','s341','s441','s451','r42','r45','r35'): json.dump({int((i-z0).days):round(float(v),5) for i,v in K[nm].items() if v!=0},open(f'leg_m_{nm}.json','w'))
json.dump({int((d-z0).days):1 for i,d in enumerate(cal) if left[i]<5},open('leg_m_win.json','w'))

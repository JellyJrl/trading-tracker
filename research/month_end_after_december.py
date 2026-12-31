# After the first month-end loss (December 2026): how normal it was, and five changes to the rules. Run it in ai-collab/simulator on the shared branch.
import sys, random, datetime as dt, numpy as np, inspect
sys.path.insert(0,'.'); import plan_sim as ps
M=dict(ps.MONTH); D=sorted(M); sig={d:{z[0]:z[1] for z in L} for d,L in ps.BASKET.items()}
# windows
W=[];cur=[]
for d in D:
    if M[d][0]: cur.append(d)
    elif cur: W.append(cur); cur=[]
if cur: W.append(cur)
q=ps.month_size(98418); sw=ps.SWING
def res(w,parts=(0,1,2),days=None): return sum(q[i]*sw[k]*M[d][i+1] for d in (w if days is None else days) for i,k in enumerate(('mes','zn','zb')) if i in parts)/98418
W=[w for w in W if len(w)>=4 and w[0]>=ps.day('2003-01-01')]
R=np.array([res(w) for w in W]); B=np.array([res(w,(1,2)) for w in W]); yr=np.array([dt.date.fromordinal(w[0]).year for w in W])
print('months',len(R),'won %.0f%%'%(100*(R>0).mean()),'avg %.2f%% typical win %.2f%% typical loss %.2f%% worst %.2f%%'%(100*R.mean(),100*np.median(R[R>0]),100*np.median(R[R<0]),100*R.min()))
print('months losing 3.0%% or more: %d of %d = 1 in %.0f'%((R<=-.030).sum(),len(R),len(R)/max(1,(R<=-.030).sum())))
s=np.array([sig.get(w[0]-0,sig.get(w[0]-1,sig.get(w[0]-3,{}))).get('US10',0) for w in W])
for n,m in (('10-year trend down',s<0),('trend up',s>0),('no trend',s==0)):
    for a,b in((2003,2014),(2015,2026)): k=m&(yr>=a)&(yr<=b); print(f'bond half when {n:20s} {a}-{b}: {k.sum():3d} months, average {100*B[k].mean():+.2f}%, won {100*(B[k]>0).mean():.0f}%')
last=np.array([sum(q[i]*sw[k_]*M[w[-1]][i+1] for i,k_ in enumerate(('mes','zn','zb')))/98418 for w in W])
for a,b in((2003,2014),(2015,2026)): k=(yr>=a)&(yr<=b); print(f'last day of the window {a}-{b}: average {100*last[k].mean():+.2f}% of {100*R[k].mean():+.2f}% for the whole window')
def setm(f): ps.MONTH.clear(); ps.MONTH.update({d:f(d,v) for d,v in M.items()})
start={d:w for w in W for d in w}
down={d for w,x in zip(W,s) if x<0 for d in w}; lastd={w[-1] for w in W}
V={'the plan as it is':lambda d,v:v,'month end at half size':lambda d,v:(v[0],v[1]/2,v[2]/2,v[3]/2,v[4]),'no month-end trades':None,'no bonds when their trend is down':lambda d,v:(v[0],v[1],0 if d in down else v[2],0 if d in down else v[3],v[4]),'out one day earlier':lambda d,v:(v[0],0,0,0,v[4]) if d in lastd else v}
print('\nwhole plan, a fifth of the orders missed (60 runs), old company lists')
def many(b,c,month):
    g=[];h=[]
    for i in range(60): r=random.Random(1000+i); x=ps.run(b,c,month=month,miss_fill=lambda *a:r.random()<.2); g.append(x.gain);h.append(x.drop)
    return np.mean(g),np.mean(h)
for n,f in V.items():
    setm(f or (lambda d,v:v)); o=[]
    for b,c in(('2003-01-01','2015-01-01'),('2015-01-01',ps.END)): g,h=many(b,c,f is not None); o.append(f'{100*g:.1f}% drop {100*h:.1f}%')
    print(f'{n:36s} 2003-14 {o[0]} | 2015-26 {o[1]}')
setm(lambda d,v:v); x=ps.run('2018-01-01'); e=np.array([1.0]+x.eq); wk=e[3:]/e[:-3]-1; w7=e[7:]/e[:-7]-1
print('\nplan 2018-26: 3-day falls of 3.6%% or more on %.1f%% of days; 7-day falls of 3.6%% or more on %.1f%%'%(100*(wk<=-.036).mean(),100*(w7<=-.036).mean()))
top=np.maximum.accumulate(e); f=e/top-1; ep=[];i=0
while i<len(e):
    if f[i]<0:
        j=i
        while j<len(e) and f[j]<0: j+=1
        ep.append(f[i:j].min()); i=j
    else: i+=1
print('falls of 4%% or more from the best point: %d in %.1f years; of 10%% or more: %d; of 20%% or more: %d'%(sum(z<=-.04 for z in ep),len(e)/365.25,sum(z<=-.1 for z in ep),sum(z<=-.2 for z in ep)))

# Every headline number on the site, with the old US lists (must repeat what the site says) and with the missing companies added (five draws)
import sys, inspect, datetime as dt, numpy as np, pandas as pd, json
sys.argv=[sys.argv[0]]
import account3 as a3, plan_sim as ps
from multiprocessing import Pool
D=ps.DOCUMENTED; Q=lambda v,p: float(np.quantile(v,p))
# half the edge: every part loses half of its average gain, swings unchanged (as in claude-tests/audit2.js)
src=inspect.getsource(ps.run); a="pnl += bk / START"; assert src.count(a)==1; src=src.replace(a,"pnl += bk / START - H['x'] * A * (d in BASKET)"); ns=dict(vars(ps)); H={'x':0.0}; ns['H']=H; exec(src,ns)
def half():
    x=ps.run(**D); m=np.mean([t[4] for t in x.trades]); hold=dict(ps.HOLD); 
    for d in list(ps.DIPS): ps.DIPS[d]=[dict(z) for z in ps.DIPS[d]]          # copies: the next draw must start clean
    for L in ps.DIPS.values():
        for z in L:
            if z['filled']: z['res']-=.5*m*3*z['atr']/(1-z['atr']/100)
    lo=ps.day('2018-01-01'); mu={k:np.mean([v[0] for (d,w),v in hold.items() if w==k and d>=lo]) for k in {w for _,w in hold} if any(w==k and d>=lo for d,w in hold)}
    for (d,w),v in hold.items():
        if w in mu: ps.HOLD[d,w]=(v[0]-.5*mu[w],v[1])
    # futures and month end: average gain a trading day, as a share of the account
    y=ps.run(stocks=False,coin=0,gold=0,**D); e=np.log(np.array(y.eq)); days=sum(lo<=d<ps.day(ps.END) for d in ps.BASKET); H['x']=.5*(e[-1]-e[0])/days
def undo(hold): ps.HOLD.clear(); ps.HOLD.update(hold); H['x']=0.0
def roll(x):
    e=np.array([1.0]+x.eq); r=e[365:]/e[:-365]-1; t=[]
    for i in range(len(e)): j=np.argmax(e[i:]>=e[i]*1e6/ps.START); t.append(j/365.25 if e[i:].max()>=e[i]*1e6/ps.START else np.nan)
    return r,np.array(t)
def one(j):
    v,seed=j; a3.load(v,seed); o=dict(v=v,seed=seed); x=ps.run(**D); r,t=roll(x); top=np.maximum.accumulate(x.eq); k=int(np.argmax(1-np.array(x.eq)/top)); o.update(gain=x.gain,drop=x.drop,low=str(dt.date.fromordinal(x.start+k)),mid=Q(r,.5),b10=Q(r,.9),w10=Q(r,.1),worst=r.min(),n=len(r),lost=int((r<0).sum()),dbl=(r>=1).mean(),five=(r>=4).mean(),ten=int((r>=9).sum()),years=float(np.nanmedian(t)),reach=float(np.isfinite(t).mean()))
    y=ps.run('2003-01-01',**D); e=[1.0]+y.eq; s=y.start; ye={}
    for q in range(2003,2027): i=ps.day(f'{q}-01-01')-s; k=min(ps.day(f'{q+1}-01-01')-s,len(e)-1); ye[q]=e[k]/e[i]-1
    r2=np.array(e[365:])/np.array(e[:-365])-1; tr=y.trades; R=np.array([z[4] for z in tr]); G=np.array([z[5] for z in tr]); w=R>0; run_=0; lose=0
    for z in w: lose=0 if z else lose+1; run_=max(run_,lose)
    o.update(g24=y.gain,d24=y.drop,mid24=Q(r2,.5),lost24=int((r2<0).sum()),ny=ye,trades=len(tr),win=w.mean(),aw=R[w].mean(),al=R[~w].mean(),ar=R.mean(),losing=run_,worsttrade=G.min())
    for nm,b in (('m18','2018-01-01'),('m03','2003-01-01')): o[nm]=a3.missed(b,D)
    # US and UK dips on their own
    P=[]
    for b,c in (('2003','2009'),('2009','2015'),('2015','2021'),('2021',None)):
        z=ps.run(b+'-01-01',c+'-01-01' if c else ps.END,coin=0,gold=0,basket=0,month=False,**{**D,'new_from':2099}); P.append((z.gain,z.drop,np.mean([q[4]>0 for q in z.trades]),len(z.trades)/(len(z.eq)/365.25)))
    o['per']=P
    hold=dict(ps.HOLD); ns['DIPS']=ps.DIPS; ns['HOLD']=ps.HOLD; half(); old=ps.run; ps.run=ns['run']; z=ps.run(**D); c=a3.a.runs(('2018-01-01',ps.END),D); m=a3.missed('2018-01-01',D); o['half']=(z.gain,z.drop,*c,*m); ps.run=old; undo(hold); return o
if __name__=='__main__':
    with Pool(2) as p: L=p.map(one,[('old',0)]+[('all',s) for s in range(1,6)],chunksize=1)
    json.dump(L,open('headline.json','w'),default=float)
    f=lambda v:' '.join(f'{100*z:.1f}' for z in v)
    for nm,S in (('OLD LISTS',L[:1]),('WITH THE MISSING COMPANIES, average of five draws',L[1:])):
        A=lambda k:np.mean([o[k] for o in S],axis=0); print('==',nm); print({k:(round(float(A(k)),3)) for k in('gain','drop','mid','b10','w10','worst','n','lost','dbl','five','ten','years','reach','g24','d24','mid24','lost24','trades','win','aw','al','ar','losing','worsttrade')},{o['low'] for o in S},[o['ten'] for o in S])
        print('orders missed 2018-26',f(A('m18')),'| 2003-26',f(A('m03'))); print('half the edge: one run, list-shrink, missed',f(A('half'))); print('US and UK dips alone',[f(z[:3])+f' {z[3]:.0f}' for z in A('per')]); print('years',{y:round(100*np.mean([o['ny'][y] for o in S])) for y in range(2003,2027)})

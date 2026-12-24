from uss_lib import *
exec(open('uss_mom.py').read().split("start=np.where")[0].split("import itertools")[1])
start=300
def rev(look=5,n=500,k=25,hold=5,cost=0.0010,busy=None,volw=True,long=True,short=True,off=0,sign=-1):
    e=1.0;E=[1.0];w=np.zeros(N); cum=adj/shift(adj,look)-1
    for i in range(start,T-1):
        if (i+off)%hold==0:
            c=np.where(common&alive[i]&alive[i-look]&np.isfinite(cum[i])&np.isfinite(atr[i])&(ca[i]>0)&(px[i]>5)&(dv[i]>3e7)&(age[i]>60))[0]; c=c[np.argsort(-ca[i,c])[:n]]; s=cum[i,c]/np.maximum(atr[i,c],0.005); o=c[np.argsort(sign*-s)] if sign<0 else c[np.argsort(-s)]
            o=c[np.argsort(s)] ; nw=np.zeros(N); iv=lambda q:(0.02/np.maximum(atr[i,q],0.008)) if volw else np.ones(len(q))
            if long: nw[o[:k]]=iv(o[:k])/k
            if short: nw[o[-k:]]=-iv(o[-k:])/k
            e*=1-np.abs(nw-w).sum()*cost; w=nw
        x=np.clip(R[i+1],-0.9,1.0); g=(w*x).sum(); e*=1+g; w=w*(1+x)/(1+g); E.append(e)
    return np.array(E)
def show(nm,E):
    a=stats(E,None); y=pd.Series(E,index=dates.values[start:start+len(E)]); y.index=pd.to_datetime(y.index); yy=y.groupby(y.index.year).agg(['first','last']); print(f"{nm:52s} {100*a[0]:4.0f}% dd{100*a[1]:3.0f} Sh{a[2]:.2f} | "+' '.join(f'{100*(l/f-1):.0f}' for f,l in yy.values))
for look,hold in ((1,1),(3,3),(5,5),(10,10),(21,21)):
    for cst in (0,0.001): show(f'buy {look}-day losers, short winners, hold {hold}, cost {cst*1e4:.0f}bp',rev(look,hold=hold,cost=cst))
show('5-day losers only, long, cost 10bp',rev(5,short=False))

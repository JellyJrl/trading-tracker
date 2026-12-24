from uss_lib import *
import itertools
def stats(e,dts):
    e=np.asarray(e); n=len(e); yrs=n/252; dd=(1-e/np.maximum.accumulate(e)).max(); x=np.diff(np.log(e)); return (e[-1]/e[0])**(1/yrs)-1,dd,x.mean()/x.std()*np.sqrt(252)
# market: value-weighted return of the 1,000 biggest companies
mk=np.zeros(T)
for i in range(1,T):
    c=np.where(common&alive[i]&alive[i-1]&np.isfinite(ca[i-1])&(px[i-1]>3))[0]; c=c[np.argsort(-ca[i-1,c])[:1000]]; w=ca[i-1,c]; x=np.clip(R[i,c],-0.6,1.0); mk[i]=(w*x).sum()/w.sum()
MI=np.cumprod(1+mk); ma200=pd.Series(MI).rolling(200,min_periods=150).mean().values; ma50=pd.Series(MI).rolling(50).mean().values; print('market a year: %.0f%%, worst drop %.0f%%'%(100*stats(MI,dates)[0],100*stats(MI,dates)[1]))
start=np.where(dates>='2021-10-01')[0][0]
def rot(rank,top=10,hold=20,minca=2e9,mindv=2e7,filt='200',cost=0.0015,trend=True,maxatr=None,stop=None,lev=1.0,keep=0,volw=False,weekly=False):
    e=1.0; E=[e]; w=np.zeros(N); 
    for i in range(start,T-1):
        if (i-start)%hold==0:
            on=True if filt is None else MI[i]>(ma200 if filt=='200' else ma50)[i]
            nw=np.zeros(N)
            if on:
                s=rank[i]; c=np.where(common&alive[i]&np.isfinite(s)&(ca[i]>minca)&(dv[i]>mindv)&(px[i]>5)&(age[i]>150)&((adj[i]>sma200[i])|(not trend))&((atr[i]<maxatr) if maxatr else True))[0]
                c=c[np.argsort(-s[c])]; pick=list(c[:top])
                if keep: old=[k for k in np.where(w>0)[0] if k in set(c[:keep])]; pick=(old+[k for k in c if k not in old])[:top]
                if pick:
                    if volw: iv=1/np.maximum(atr[i,pick],0.01); nw[pick]=iv/iv.sum()*lev
                    else: nw[pick]=lev/top
            e*=1-np.abs(nw-w).sum()*cost; w=nw
        x=np.clip(R[i+1],-0.95,3.0); g=(w*x).sum(); e*=1+g; w=w*(1+x)/(1+g) if g>-1 else w*0
        if stop: w=np.where((adj[i+1]<sma50[i+1])&(w>0),0,w)
        E.append(e)
    return np.array(E)
ds=dates.values[start:]
def show(nm,E):
    a=stats(E,ds); y=pd.Series(E,index=pd.to_datetime(ds)); yy=y.groupby(y.index.year).agg(['first','last']); print(f"{nm:58s} {100*a[0]:4.0f}% dd{100*a[1]:3.0f} Sh{a[2]:.2f} | "+' '.join(f'{100*(l/f-1):.0f}' for f,l in yy.values))
show('market',MI[start:]/MI[start])
m126s=shift(adj,5)/shift(adj,126)-1; m252s=shift(adj,21)/shift(adj,252)-1; vadj=mom126/np.maximum(atr,0.005)
for nm,rk in (('6-month gain',mom126),('6-month gain, skip a week',m126s),('12-month gain, skip a month',m252s),('6-month gain / volatility',vadj),('1-month gain',mom21)):
    for top in (5,10,20): show(f'{nm}, top {top}, monthly',rot(rk,top))
show('6-month / vol, top 10, weekly',rot(vadj,10,hold=5)); show('6-month / vol, top 10, monthly, no market filter',rot(vadj,10,filt=None)); show('6-month / vol, top 10, $10B+',rot(vadj,10,minca=1e10,mindv=5e7)); show('6-month gain, top 10, $10B+',rot(mom126,10,minca=1e10,mindv=5e7)); show('6-month gain, top 10, sell under 50-day',rot(mom126,10,stop=1))

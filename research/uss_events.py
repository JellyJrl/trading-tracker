from uss_lib import *
exec(open('uss_mom.py').read().split("start=np.where")[0].split("import itertools")[1])
H=(1,5,10,20,40,60); F={h:fwd(h) for h in H}; mkf={h:np.concatenate([MI[h:]/MI[:-h]-1,np.full(h,np.nan)]) for h in H}
vavg=shift(rmean(np.where(alive,vo,np.nan),20,10),1); vr=vo/np.maximum(vavg,1); liq=common&(ca>1e9)&(dv>1e7)&(px>5)&(age>60)
yr=dates.dt.year.values
def show(nm,s,cost=0.3):
    o=[]
    for h in H: a=(F[h]-mkf[h][:,None])[s]; a=np.clip(a[np.isfinite(a)],-0.9,3); o.append(f'{100*a.mean():5.2f}')
    b=(F[20]-mkf[20][:,None]); per=' '.join(f"{100*np.nanmean(np.clip(b[s&(yr==y)[:,None]],-.9,3)):4.1f}" for y in range(2021,2027) if (s&(yr==y)[:,None]).any())
    print(f'{nm:62s} n{s.sum():6d} | vs market after {"/".join(map(str,H))} days: '+' '.join(o)+' | 20d by year '+per)
up=R; ma=(adj>sma200)
show('any stock',liq&(np.random.default_rng(1).random(px.shape)<0.05))
for a,b in ((.05,.08),(.08,.12),(.12,.20),(.20,.5)): show(f'up {int(a*100)}-{int(b*100)}% on 3x volume',liq&(up>=a)&(up<b)&(vr>=3))
show('up 8-20% on 3x volume, above 200-day',liq&(up>=.08)&(up<.2)&(vr>=3)&ma); show('up 8-20% on 5x volume',liq&(up>=.08)&(up<.2)&(vr>=5)); show('up 8-20% on 3x volume, $5B+',liq&(ca>5e9)&(up>=.08)&(up<.2)&(vr>=3))
show('up 8-20% on 3x volume, flat before (3m under 10%)',liq&(up>=.08)&(up<.2)&(vr>=3)&(shift(adj,1)/shift(adj,64)-1<.10))
for a,b in ((-.08,-.05),(-.12,-.08),(-.20,-.12),(-.6,-.20)): show(f'down {int(-b*100)}-{int(-a*100)}% on 3x volume',liq&(up>=a)&(up<b)&(vr>=3))
show('down 8-20% on 3x volume, above 200-day',liq&(up<=-.08)&(up>-.2)&(vr>=3)&ma)
show('5-day loss of 20%+, above 200-day',liq&(adj/shift(adj,5)-1<-.2)&ma); show('5-day loss of 20%+',liq&(adj/shift(adj,5)-1<-.2)); show('5-day loss of 15%+, $10B+',liq&(ca>1e10)&(adj/shift(adj,5)-1<-.15))
small=common&(ca>1e8)&(ca<1e9)&(dv>1e6)&(px>2)&(age>60); show('small: up 8-20% on 3x volume',small&(up>=.08)&(up<.2)&(vr>=3)); show('small: up 20-50% on 3x volume',small&(up>=.2)&(up<.5)&(vr>=3)); show('small: down 20%+ on 3x volume',small&(up<=-.2)&(vr>=3))

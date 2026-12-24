from uss_lib import *
liq=common&(ca>1e9)&(dv>1e7)&(px>3)
sig=liq&(adj>sma200)&(atr>0.03)&(atr<0.10)&(RS<30)&(mom126>=0)
n=sig.sum(1); br=np.zeros(T)
for i in range(260,T): m=np.median(n[i-250:i]); br[i]=n[i]/max(1,m)
F5=fwd(5); F10=fwd(10); F1=fwd(1)
def show(nm,s):
    a=F5[s]; b=F10[s]; c=F1[s]; k=np.isfinite(b); print(f'{nm:52s} n{k.sum():6d}  next day {100*np.nanmean(c):5.2f}%  5 days {100*np.nanmean(a):5.2f}%  10 days {100*np.nanmean(b):5.2f}%  up after 5: {100*np.mean(a[np.isfinite(a)]>0):.0f}%')
base=liq&(adj>sma200); busy=(br>=1.5)[:,None]; g=gone[None,:]
show('every strong liquid stock, any day',base); show('dip setups, quiet days',sig&~busy); show('dip setups, busy days (1.5x)',sig&busy); 
strong=mom126>=0.2; show('  and up 20%+ in six months',sig&busy&strong); show('  of those, still listed today',sig&busy&strong&~g); show('  of those, since gone',sig&busy&strong&g)
print('share of setups in companies since gone: %.0f%%'%(100*(sig&busy&strong&g).sum()/(sig&busy&strong).sum()))
# the five strongest each busy day, the way the plan picks
top=np.zeros_like(sig); tl=np.zeros_like(sig)
for i in range(T):
    if br[i]>=1.5:
        c=np.where(sig[i]&strong[i])[0]; c=c[np.argsort(-mom126[i,c])]; top[i,c[:5]]=True; q=c[~gone[c]]; tl[i,q[:5]]=True
show('five strongest a day, all companies',top); show('five strongest a day, only those still listed',tl)
yr=dates.dt.year.values
for y in range(2022,2027): show(f'   five strongest, {y}',top&(yr==y)[:,None])

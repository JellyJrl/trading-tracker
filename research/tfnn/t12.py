# Can anything from TFNN's shows improve the plan itself? Plan's own past trades, nothing changed in the live rules.
exec(open('/home/claude/tfnn/base.py').read()); sys.path.insert(0,'/home/claude/newsim'); import plan_sim as p, copy
X=ohlc.load(); v=X['TVC:VIX'].c; hi=(v>v.rolling(50).mean()); hi=hi[v.rolling(50).mean().notna()]
o2t=lambda d:pd.Timestamp(dt.date.fromordinal(d)); state=lambda d:hi.asof(o2t(d))       # known at the close of the day the orders are placed
# A. the plan's dips, split by the VIX that evening
rows=[]
for d in p.DIPS:
    if o2t(d)<hi.index[0]: continue
    for z in p.DIPS[d]:
        if z['filled'] and z['sell']>=p.NEED.get(z['list'],1.5): rows.append((d,z['list'],(z['res']-.3)/(3*z['atr']/(1-z['atr']/100)),bool(state(d))))
T=pd.DataFrame(rows,columns='d l R hi'.split()); T['y']=[dt.date.fromordinal(x).year for x in T.d]; T['us']=T.l.str.startswith('us')
def show(n,a,b):
    g=lambda q:q.groupby('d').R.mean(); s=(g(a).var()/len(g(a))+g(b).var()/len(g(b)))**.5; print(f'  {n:34s} VIX over its average {a.R.mean():+.3f}R ({len(a)}, {a.d.nunique()} evenings) | under {b.R.mean():+.3f}R ({len(b)}, {b.d.nunique()}) | gap {g(a).mean()-g(b).mean():+.3f} per evening, t {(g(a).mean()-g(b).mean())/s:+.1f}')
print('A. dips by the VIX against its 50-day average')
for n,m in(('all, 2010-26',T.d>0),('US',T.us),('other countries',~T.us),('2010-17',T.y<=2017),('2018-26',T.y>=2018)): show(n,T[m&T.hi],T[m&~T.hi])
# B. whole plan: skip or cut when the VIX is high / low
def res(R): return f'{100*R.gain:4.0f}% a year, worst drop {100*R.drop:.0f}%'
keep=dict(p.DIPS)
print('B. whole plan, new stock orders only on some evenings')
for n,f in(('as it is',None),('none when the VIX is over its average',lambda d:not state(d)),('none when it is under',lambda d:bool(state(d)))):
    p.DIPS.clear(); p.DIPS.update({d:c for d,c in keep.items() if f is None or o2t(d)<hi.index[0] or f(d)}); print(f'  {n:40s} 2018-26 {res(p.run())} | 2010-26 {res(p.run("2010-04-01"))}')
p.DIPS.clear(); p.DIPS.update(keep)
R=p.run('2010-04-01'); e=pd.Series(R.eq,index=[o2t(R.start+i) for i in range(len(R.eq))]); y=e.pct_change().dropna(); h=hi.reindex(y.index,method='ffill').shift(1).fillna(False).astype(bool)
print(f'  the plan\'s own days: VIX over {100*y[h].mean():+.2f}% a day, swings {100*y[h].std():.1f}% | under {100*y[~h].mean():+.2f}% a day, swings {100*y[~h].std():.1f}% (calendar days)')
def m(q): E=(1+q).cumprod(); return f'{100*(E.iloc[-1]**(365.25/len(E))-1):4.0f}% a year, worst drop {100*(1-E/E.cummax()).max():.0f}%'
for s,n in((y.index.year>=2018,'2018-26'),(y.index.year<2018,'2010-17')):
    q=y[s]; k=h[s]
    for a,b,t in((1,1,'as it is'),(.7,1,'30% smaller when the VIX is high'),(1,.7,'30% smaller when it is low'),(1-.3*k.mean(),1-.3*k.mean(),'the same average cut all the time')): print(f'  {n} {t:38s} {m(q*np.where(k,a,b))}')
# C. "wait for two closes": coins and gold
print('C. wait for two closes beyond the average before acting (Steve Rhodes)')
def hold(c,l,n,stop,ne,nx,cost=.002):
    ma=c.rolling(n).mean(); up=(c>ma); en=up.rolling(ne).min()==1; ex=(~up).rolling(nx).min()==1; r=c.pct_change(); pos=False; o=[]; ent=0.; block=False; tr=0
    for i in range(n+2,len(c)):
        g=0.
        if pos:
            if l.iloc[i]<=ent*(1-stop): g=ent*(1-stop)/c.iloc[i-1]-1-cost/2; pos=False; block=True; tr+=1
            else:
                g=r.iloc[i]
                if ex.iloc[i]: pos=False; g-=cost/2; tr+=1
        if not up.iloc[i]: block=False
        if not pos and en.iloc[i] and not block: pos=True; ent=c.iloc[i]; g-=cost/2
        o.append(g)
    return pd.Series(o,index=c.index[n+2:]),tr
for s,n,st,ppy in(('BITSTAMP:BTCUSD',50,.10,365.25),('BITSTAMP:ETHUSD',50,.10,365.25),('TVC:GOLD',200,.05,256)):
    a=X[s]
    for ne,nx,t in((1,1,'one close (the plan)'),(2,2,'two closes in and out'),(2,1,'two in, one out'),(1,2,'one in, two out')):
        q,tr=hold(a.c,a.l,n,st,ne,nx); z=[]
        for lo,hi_ in(('2010','2017'),('2018','2026')): w=q[lo:hi_]; E=(1+w).cumprod(); z.append(f'{lo}-{hi_[2:]} {100*(E.iloc[-1]**(ppy/len(E))-1):4.0f}% a year, drop {100*(1-E/E.cummax()).max():.0f}%')
        print(f'  {s.split(":")[1]:7s} {t:24s} {tr:4d} trades | '+' | '.join(z))
# D. the plan's US dips after Tim Ord's signals, 2021-26
Rr=np.where(np.abs(r)<.6,r,np.nan); ok=(dv>5e5)&(px>1)&~bad[None,:]&np.isfinite(Rr); A=((Rr>0)&ok).sum(1).astype(float); B=((Rr<0)&ok).sum(1).astype(float); AV=np.where((Rr>0)&ok,np.nan_to_num(vo),0).sum(1); DV=np.where((Rr<0)&ok,np.nan_to_num(vo),0).sum(1)
q=pd.DataFrame({'ad':A/np.maximum(B,1),'tr':(A/np.maximum(B,1))/(AV/np.maximum(DV,1))},index=pd.DatetimeIndex(D))[(A+B)>500]; a3=q.ad.rolling(3).mean(); sig=((a3>=2.95)&(a3.rolling(10).min().shift(1)<=.7)); after=sig.rolling(21).max()==1; pan=q.tr.rolling(5).mean(); pan=pan>pan.expanding(100).quantile(.8)
U=T[T.us&(T.y>=2021)].copy(); print('D. US dips 2021-26')
for n,s in(('within a month after his bottom signal',after),('on "panic" evenings (5-day TRIN, top fifth)',pan)):
    k=np.array([bool(s.asof(o2t(d))) for d in U.d]); show2=lambda x:f'{x.R.mean():+.3f}R ({len(x)})'; ga=U[k].groupby('d').R.mean(); gb=U[~k].groupby('d').R.mean(); print(f'  {n:46s} {show2(U[k])} against {show2(U[~k])}, t {(ga.mean()-gb.mean())/(ga.var()/len(ga)+gb.var()/len(gb))**.5:+.1f}')

# "Trade smaller while the VIX is high": does it hold up?
exec(open('/home/claude/tfnn/t9.py').read().split("# +1 up / long")[0]); sys.path.insert(0,'/home/claude/newsim')
X=ohlc.load(); v=X['TVC:VIX'].c; o2t=lambda d:pd.Timestamp(dt.date.fromordinal(d))
src=open('/home/claude/newsim/plan_sim.py').read(); k="f = risk / 2 if S < .75 * top else risk"; assert src.count(k)==1
src=src.replace(k,k+"; f *= SCALE(d)").replace("os.path.abspath(__file__)","'/home/claude/newsim/plan_sim.py'"); P={'__name__':'q','SCALE':lambda d:1.}; exec(src,P); run=P['run']
def hi(x,n): m=x.rolling(n).mean(); return (x>m)[m.notna()]
rv=spy.pct_change().rolling(20).std()                  # stand-in for the VIX before 2010: how much the S&P 500 moved over 20 days
def ser(R): e=pd.Series(R.eq,index=[o2t(R.start+i) for i in range(len(R.eq))]); return e.pct_change().dropna()
def gd(q): E=(1+q).cumprod(); return 100*(E.iloc[-1]**(365.25/len(E))-1),100*(1-E/E.cummax()).max()
f2=lambda t:f'{t[0]:4.0f}% / {t[1]:2.0f}%'
print('1. whole account smaller while it is high (gain a year / worst drop). In brackets: the same average cut spread over all days')
y3=ser(run('2003-01-01')); per=(('2003-09',2003,2009),('2010-17',2010,2017),('2018-26',2018,2026))
print('  as it is'+' '*39+' | '.join(f'{n} {f2(gd(y3[(y3.index.year>=a)&(y3.index.year<=b)]))}'+' '*13 for n,a,b in per))
for nm,x,n in (('VIX over 20-day avg',v,20),('VIX over 50-day avg',v,50),('VIX over 100-day avg',v,100),('S&P swings over 50-day avg',rv,50),('S&P swings over 100-day avg',rv,100)):
    H=hi(x,n)
    for cut in(.7,.5):
        z=[]
        for pn,a,b in per:
            q=y3[(y3.index.year>=a)&(y3.index.year<=b)]
            if q.index[0]<H.index[0]-pd.Timedelta(days=200): z.append(f'{pn} no data'+' '*17); continue
            h=H.reindex(q.index,method='ffill').shift(1).fillna(False).astype(bool); z.append(f'{pn} {f2(gd(q*np.where(h,cut,1)))} ({f2(gd(q*(1-(1-cut)*h.mean())))})')
        print(f'  {nm:28s} to {int(100*cut)}% size    '+' | '.join(z))
# random timing: move the VIX signal along the calendar, so it keeps its shape but loses its meaning
q=y3['2010-04':]; H=hi(v,50); h=H.reindex(q.index,method='ffill').shift(1).fillna(False).values.astype(bool); rng=np.random.default_rng(5); real=gd(q*np.where(h,.7,1)); sim=np.array([gd(q*np.where(np.roll(h,int(rng.integers(200,len(h)-200))),.7,1)) for _ in range(2000)])
print(f'2. 2010-26, to 70%: {f2(real)}. Random timing: drop {np.median(sim[:,1]):.0f}% typical, as small as the real one in {100*(sim[:,1]<=real[1]).mean():.0f}% of tries; gain/drop as good in {100*(sim[:,0]/sim[:,1]>=real[0]/real[1]).mean():.0f}%')
def dd(q):
    E=(1+q).cumprod(); D_=1-E/E.cummax(); o=[]; D_=D_.copy()
    while len(o)<6:
        t=D_.idxmax(); s=E[:t].idxmax(); after=E[t:]; w=after[after>=E[s]]; en=w.index[0] if len(w) else E.index[-1]; o.append((s,t,100*D_[t])); D_[s:en]=0
    return o
print('3. the six worst drops 2010-26, and the same stretch with the rule'); r2=q*np.where(h,.7,1); E2=(1+r2).cumprod()
for s,t,x in dd(q): print(f'  {s.date()} to {t.date()}: {x:.0f}% -> {100*(1-E2[t]/E2[s]):.0f}%, VIX high on {100*h[(q.index>s)&(q.index<=t)].mean():.0f}% of those days')
print('4. a version that can really be traded: only NEW stock orders smaller while the VIX is high (one run of the simulator)')
for n in(20,50,100):
    H=hi(v,n)
    for cut in(1,.7,.5):
        if cut==1 and n!=20: continue
        P['SCALE']=lambda d,H=H,c=cut:(c if o2t(d)>=H.index[0] and bool(H.asof(o2t(d))) else 1.)
        a=run(); b=run('2010-04-01','2018-01-01'); print(f'  VIX {n}-day, orders at {int(100*cut)}%: 2010-17 {100*b.gain:.0f}% / {100*b.drop:.0f}% | 2018-26 {100*a.gain:.0f}% / {100*a.drop:.0f}%')
for c in(.9,.8,.7): P['SCALE']=lambda d,c=c:c; a=run(); b=run('2010-04-01','2018-01-01'); print(f'  every stock order at {int(100*c)}%: 2010-17 {100*b.gain:.0f}% / {100*b.drop:.0f}% | 2018-26 {100*a.gain:.0f}% / {100*a.drop:.0f}%')
print('5. the same, with open trades valued every day (the stricter measure)')
w=open('/home/claude/newsim/whole_risk.py').read(); w=w[:w.index('def beta()')].replace('from plan_sim import *','').replace('import plan_sim as ps','')
P['SCALE']=lambda d:1.; G=dict(P); exec(w,G); H=hi(v,50); mk=G['marker']
for n,f in(('as it is',lambda d:1.),('new stock orders at 70% while the VIX is over its 50-day average',lambda d:(.7 if o2t(d)>=H.index[0] and bool(H.asof(o2t(d))) else 1.)),('at 50%',lambda d:(.5 if o2t(d)>=H.index[0] and bool(H.asof(o2t(d))) else 1.)),('every stock order at 80%',lambda d:.8)):
    P['SCALE']=f; a=run(marks=mk()); b=run('2010-04-01','2018-01-01',marks=mk()); print(f'  {n:66s} 2010-17 {100*b.gain:.0f}% / {100*b.drop:.0f}% | 2018-26 {100*a.gain:.0f}% / {100*a.drop:.0f}%')

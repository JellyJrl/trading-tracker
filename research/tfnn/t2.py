exec(open('/home/claude/tfnn/base.py').read()); sys.path.insert(0,'/home/claude/newsim')
def ev(sig_f,H,longonly=False):
    A=[];B=[]
    for c,x in Z.items():
        P=x.cumsum()
        for sg in((1,) if longonly else (1,-1)):
            Q=sg*P; s=sig_f(Q); y=(Q.shift(-H)-Q)[s].dropna(); A+=list(zip(y.index,y.values))
    for c,(x,ok) in S.items():
        P=x.cumsum(); s=sig_f(P)&ok; y=(P.shift(-H)-P)[s].dropna(); B+=list(zip(y.index,y.values))
    return A,B
def td(P):
    d=(P<P.shift(4)); g=(~d).cumsum(); n=d.groupby(g).cumsum(); return n==9
def tdtop(P):
    d=(P>P.shift(4)); g=(~d).cumsum(); return d.groupby(g).cumsum()==9
base={H:np.nanmean(np.concatenate([(x.cumsum().shift(-H)-x.cumsum())[ok].values for x,ok in S.values()])) for H in(2,5,10,20)}
print('any stock any day:',{k:round(v,2) for k,v in base.items()})
print('\nTD9 bottom (nine closes in a row below the close four days earlier), then up?')
for H in(5,10,20):
    a,b=ev(td,H); print(f'  {H:2d} days: futures {stat(a)} | stocks {stat(b,"2024-01-01")}')
print('TD9 top on stocks (should fall):'); 
for H in(5,10): a,b=ev(tdtop,H); print(f'  {H:2d} days: stocks {stat(b,"2024-01-01")}')
print('\nFour up closes in a row: does a two-day pullback follow?')
f4=lambda P:((P.diff()>0).rolling(4).sum()==4)&(P.shift(4).diff()<=0)
a,b=ev(f4,2); print('  futures',stat(a),'| stocks',stat(b,'2024-01-01'))
# --- S&P 500 with VIX
def etf(sym):
    for line in open('bondetf.txt'):
        if line.startswith(sym+'|'):
            s,st,txt=line.rstrip('\n').split('|',2); d=int(st); R=[(d,0,0)]
            for t in txt.split(','):
                if not t: continue
                g=1
                if t[0]=='+': g,t=t[1:].split(':'); g=int(g)
                a,k=[int(x)/1e4 for x in t.split('/')]; d+=g; R.append((d,a,k))
            A=np.array(R); return pd.Series((1+A[:,1])*(1+A[:,2]),index=pd.Timestamp('2001-01-01')+pd.to_timedelta(A[:,0]-1,'D')).cumprod()
spy=etf('AMEX:SPY'); X=ohlc.load(); vix=X['TVC:VIX'].c*20
def perf(pos,p,nm,a=None):
    r=p.pct_change(); y=(pos.shift(1).fillna(0)*r-pos.diff().abs().fillna(0)*.0002); y=y[a:] if a else y; e=(1+y).cumprod(); g=e.iloc[-1]**(252/len(y))-1; dd=(1-e/e.cummax()).max(); print(f'  {nm:58s} {100*g:5.1f}% a year, worst drop {100*dd:3.0f}%, in the market {100*pos[y.index].abs().mean():.0f}%, Sharpe {y.mean()/y.std()*252**.5:.2f}')
print('\nTim Ord: S&P 500 and the S&P/VIX ratio against their 20-week averages, 2010-26')
v=vix.reindex(spy.index).ffill(); ok=v.notna(); s=spy[ok]; ra=(s/v[ok]); W=lambda q:q.resample('W-FRI').last()
sw,rw=W(s),W(ra); A_=sw>sw.rolling(20).mean(); B_=rw>rw.rolling(20).mean()
dly=lambda q:q.astype(float).reindex(s.index,method='ffill').fillna(0)
st0='2010-06-01'
perf(pd.Series(1.,index=s.index),s,'just hold the S&P 500',st0); perf(dly(A_&B_),s,'hold while both are above',st0); perf(dly(A_|B_),s,'hold unless both are below',st0); perf(dly(A_),s,'S&P above its own average only',st0); perf(dly(B_),s,'the VIX ratio above its average only',st0)
print('  next 4 weeks of the S&P by his four colours:'); f=(sw.shift(-4)/sw-1)
for n,m in(('both above (green)',A_&B_),('S&P above, ratio below (yellow, warning)',A_&~B_),('both below (red)',~A_&~B_),('S&P below, ratio above',~A_&B_)): q=f[m&rw.rolling(20).mean().notna()].dropna(); print(f'    {n:44s} {len(q):4d} weeks  {100*q.mean():+.2f}%')
print('\nBasil Chapman: 9- and 14-day average crossing, with and without the 200-day average')
def ma(q,n): return q.ewm(span=n).mean()
for nm,q,a in(('S&P 500 since 2003',spy,'2003-01-01'),):
    perf(pd.Series(1.,index=q.index),q,nm+': hold',a); perf((ma(q,9)>ma(q,14)).astype(float),q,'9 above 14',a); perf(((ma(q,9)>ma(q,14))&(q>ma(q,200))).astype(float),q,'9 above 14 and price above the 200-day',a); perf((q>ma(q,200)).astype(float),q,'price above the 200-day only',a)
res=[]
for c,x in Z.items():
    P=x.cumsum(); p=np.sign(ma(P,9)-ma(P,14)); y=p.shift(1)*x-p.diff().abs()*.03; res.append(y)
R=pd.concat(res,axis=1).mean(axis=1); 
for a,b in(('2003','2013'),('2014','2026')): q=R[a:b]; print(f'  56 futures, long when 9 above 14 and short below, {a}-{b}: Sharpe {q.mean()/q.std()*252**.5:.2f}')
print('\nZweig breadth thrust and "selling climax to sign of strength" on every US stock since 2021')
rr=np.where(bad,np.nan,r); adv=(rr>0).sum(1).astype(float); dec=(rr<0).sum(1).astype(float); br=pd.Series(adv/(adv+dec),index=D); e10=br.ewm(span=10).mean(); sp=spy.reindex(D).ffill()
def ev2(q,lo,hi,n):
    out=[]; last=-99
    for i in range(n,len(q)):
        if q.iloc[i]>=hi and (q.iloc[i-n:i]<=lo).any() and i-last>20: out.append(i); last=i
    return out
ad3=pd.Series(adv/np.maximum(dec,1),index=D).rolling(3).mean()
for nm,q,lo,hi in(('Zweig: 10-day share of rising stocks from under 40% to over 61.5% in 10 days',e10,.40,.615),('3-day rising/falling ratio from under 0.5 to over 2.95 in 10 days',ad3,.5,2.95)):
    k=ev2(q,lo,hi,10); print(' ',nm,':',len(k)); 
    for h in(20,60): y=[(sp.iloc[i+h]/sp.iloc[i]-1)*100 for i in k if i+h<len(sp)]; b=(sp.shift(-h)/sp-1).mean()*100; print(f'     S&P after {h} days: {np.mean(y):+.1f}% (up {sum(v>0 for v in y)} of {len(y)}), any day {b:+.1f}%') if y else None
    print('     dates',[str(pd.Timestamp(D[i]).date()) for i in k])

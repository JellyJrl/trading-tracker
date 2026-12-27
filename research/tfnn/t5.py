exec(open('/home/claude/tfnn/base.py').read())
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
spy=etf('AMEX:SPY'); v=ohlc.load()['TVC:VIX'].c.reindex(spy.index).ffill(); ok=v.notna(); s=spy[ok]; v=v[ok]; e=v.ewm(span=50).mean(); s=s['2010-06':]; v=v[s.index]; e=e[s.index]; low=v<e
r=s.pct_change().shift(-1)
print('S&P 500, 2010-26'); 
for nm,m in(('VIX below its 50-day average',low),('VIX above it',~low)): q=r[m].dropna(); print(f'  {nm:32s} {len(q)} days, next day {100*q.mean():+.3f}%, swings {100*q.std():.2f}%')
def perf(p,nm):
    y=p.shift(1).fillna(0)*s.pct_change()-p.diff().abs().fillna(0)*.0002; q=(1+y).cumprod(); print(f'  {nm:40s} {100*(q.iloc[-1]**(252/len(q))-1):.1f}% a year, worst drop {100*(1-q/q.cummax()).max():.0f}%, Sharpe {y.mean()/y.std()*252**.5:.2f}')
perf(low*1.,'hold only while VIX is below'); perf(low*0+1.,'always hold'); perf((~low)*1.,'hold only while VIX is above')
for a,b in(('2010','2018'),('2018','2026')): q=r[a:b]; print(' ',a,b,'below',round(100*q[low[a:b]].mean(),3),'above',round(100*q[~low[a:b]].mean(),3))
# January: first five days, and trading beyond January's high or low
c=spy; out=[]
for y in range(2003,2027):
    j=c[(c.index.year==y)&(c.index.month==1)]; rest=c[(c.index.year==y)&(c.index.month>1)]
    if len(rest)<100: continue
    hi,lo=j.max(),j.min(); up=(rest>hi); dn=(rest<lo); fu=up.idxmax() if up.any() else None; fd=dn.idxmax() if dn.any() else None
    first='up' if fu is not None and (fd is None or fu<fd) else 'down'; t=fu if first=='up' else fd; out.append((y,first,rest.iloc[-1]/rest[t]-1))
o=pd.DataFrame(out,columns=['y','f','r']); print('after January: first break above January high, rest of year',{k:(len(g),round(100*g.r.mean(),1),round(100*(g.r>0).mean())) for k,g in o.groupby('f')})

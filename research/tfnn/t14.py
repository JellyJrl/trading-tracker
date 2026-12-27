exec(open('/home/claude/tfnn/t9.py').read().split("# +1 up / long")[0])
# Zweig breadth thrust: the nine signals since 2002 on the S&P 500, against (a) any day and (b) ordinary rebounds, i.e. days when the S&P is as far above a recent low
SIG=['2004-05-25','2009-03-23','2011-10-14','2013-10-18','2015-10-08','2019-01-07','2023-03-31','2023-11-03','2025-04-24']
H=(10,21,63,126,252); s=spy; low=s.rolling(30).min(); six=s.rolling(126).min(); rows=[]
F={h:100*(s.shift(-h)/s-1) for h in H}
print('date        up from 30-day low | next 10/21/63/126/252 days | worst dip in the next 6 months')
for d in SIG:
    i=s.index.searchsorted(pd.Timestamp(d)); t=s.index[i]; up=100*(s.iloc[i]/low.iloc[i]-1); w=100*(s.iloc[i:i+127].min()/s.iloc[i]-1); rows.append([up]+[F[h].iloc[i] for h in H]+[w]); print(str(t.date()),f'{up:5.1f}% | '+' '.join(f'{F[h].iloc[i]:+6.1f}' for h in H)+f' | {w:+.1f}%')
Q=np.array(rows); print('average   '+' '.join(f'{x:+.1f}' for x in np.nanmean(Q,0)),'| median',' '.join(f'{x:+.1f}' for x in np.nanmedian(Q,0)))
allm=s.index>='2003-01-01'
def ln(n,m): print(f'{n:66s} {int(m.sum()):5d} days | '+' | '.join(f'{h}d {F[h][m].mean():+.1f}% up {100*(F[h][m].dropna()>0).mean():.0f}%' for h in H))
print(); ln('any day since 2003',pd.Series(allm,index=s.index))
up=100*(s/low-1); newlow=(low<=six*1.0001)            # the 30-day low is also the six-month low
ln('rebound: 5% or more above a six-month low made in the last 30 days',(up>=5)&newlow&allm); m=(up>=5)&newlow&allm
f=m&~(m.rolling(30).sum().shift(1)>0); ln('   first day of each such rebound',f); print('   ',[str(x.date()) for x in s.index[f]])
print('\nAs a trade with 5% of the account at risk: S&P 500 bought at the close of the signal day, sold after N days or at the stop')
for N in(63,126,252):
    for st in(.05,.10):
        o=[]
        for d in SIG:
            i=s.index.searchsorted(pd.Timestamp(d)); w=s.iloc[i+1:i+N+1]/s.iloc[i]-1; h=w[w<=-st]; o.append((h.iloc[0] if len(h) else w.iloc[-1])*.05/st)
        o=np.array(o)*100; print(f'  {N:3d} days, stop {100*st:.0f}% below (position {100*.05/st:.0f}% of the account): average {o.mean():+.1f}% of the account a signal, {(o>0).sum()} of 9 made money, worst {o.min():+.1f}%, about {o.sum()/23.6:+.1f}% a year')
# the same trade on the first day of every ordinary rebound
for N in(63,126):
    o=[]
    for t in s.index[f]:
        i=s.index.get_loc(t); w=s.iloc[i+1:i+N+1]/s.iloc[i]-1
        if len(w)<N: continue
        h=w[w<=-.10]; o.append((h.iloc[0] if len(h) else w.iloc[-1])*50)
    o=np.array(o); print(f'  ordinary rebounds, {N} days, stop 10%: average {o.mean():+.1f}%, {(o>0).sum()} of {len(o)} made money, worst {o.min():+.1f}%')

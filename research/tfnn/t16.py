# Is the Zweig trade worth adding to the whole plan? Half the account in the S&P 500 for 126 trading days, out at a close 10% below.
exec(open('/home/claude/tfnn/t14.py').read().split("H=(10,21,63,126,252)")[0]); sys.path.insert(0,'/home/claude/newsim'); import plan_sim as p
r1=spy.pct_change(); z=pd.Series(0.,index=spy.index); on=pd.Series(False,index=spy.index)
for d in SIG:
    i=spy.index.searchsorted(pd.Timestamp(d))
    for k in range(i+1,min(i+127,len(spy))):
        z.iloc[k]+=.5*r1.iloc[k]*(spy.iloc[k-1]/spy.iloc[i]); on.iloc[k]=True          # overlapping signals add up
        if spy.iloc[k]/spy.iloc[i]-1<=-.10: break
def g(q): E=(1+q).cumprod(); D_=1-E/E.cummax(); return 100*(E.iloc[-1]**(365.25/len(E))-1),100*D_.max()
for a in('2018-01-01','2003-01-01'):
    R=p.run(a); e=pd.Series(R.eq,index=[pd.Timestamp(dt.date.fromordinal(R.start+i)) for i in range(len(R.eq))]); y=e.pct_change().dropna(); x=z.reindex(y.index).fillna(0); A,B=g(y),g(y+x); o=on.reindex(y.index).fillna(False).astype(bool)
    print(a[:4],f'plan {A[0]:.1f}% a year, worst drop {A[1]:.1f}% | with it {B[0]:.1f}%, {B[1]:.1f}%')
    w=[(y[t:t+pd.Timedelta(days=183)].add(1).prod()-1)*100 for t in map(pd.Timestamp,SIG) if t>=y.index[0]]; print('   the plan itself in the six months after each signal:',[round(v) for v in w],f'average {np.mean(w):.0f}%')
    k=y.index.isin(spy.index)&o; print(f'   plan and S&P on those days: correlation {np.corrcoef(y[k],r1.reindex(y.index)[k])[0,1]:.2f}')

# How sure is the difference? Whole months drawn at random, 4,000 times. Then where the loss in the five strongest comes from.
import pandas as pd, numpy as np
R=pd.read_pickle('versions1.pkl'); Z=R[(R.ratio>=1.5)&(R.mom>=20)]; rng=np.random.default_rng(1)
top=lambda X:X.sort_values(['per','date','mom'],ascending=[True,True,False]).groupby(['per','date']).head(5)
F={(v,n):(top(Z[Z.v==v]) if n=='five strongest' else Z[Z.v==v]) for v in 'ABC' for n in('all busy','five strongest')}; F={k:x[(x.fill==1)&x.R.notna()] for k,x in F.items()}
mon=pd.period_range('2003-01','2026-12',freq='M'); idx=rng.integers(0,len(mon),(4000,len(mon)))
def sums(x): g=x.groupby(x.date.dt.to_period('M')).R.agg(['sum','size']).reindex(mon,fill_value=0); return g['sum'].values,g['size'].values
for n in('all busy','five strongest'):
    a,na=sums(F['A',n]); ma=a[idx].sum(1)/na[idx].sum(1)
    for v in 'BC':
        b,nb=sums(F[v,n]); mb=b[idx].sum(1)/nb[idx].sum(1); q=mb/ma-1; p0=(b.sum()/nb.sum())/(a.sum()/na.sum())-1
        print(f'{n}: {v} against A {100*p0:+.0f}%, 90% of draws {100*np.quantile(q,.05):+.0f}% to {100*np.quantile(q,.95):+.0f}%; loses more than a third in {100*(q<-1/3).mean():.0f}% of draws; {v} itself above zero in {100*(mb>0).mean():.1f}%')
for v in 'BC':
    x=F[v,'five strongest']; print(v,'five strongest: still trading',len(x[~x.gone]),round(x[~x.gone].R.mean(),3),'gone',len(x[x.gone]),round(x[x.gone].R.mean(),3),'| stops hit',(x.how==2).groupby(x.gone).mean().round(3).to_dict())
    g=x[x.gone].groupby('sym').R.agg(['sum','size']).sort_values('sum'); print('   worst gone companies',g.head(8).round(1).to_dict('index'))
    w=x[x.res<-100*3*x.ap/100/(1-x.ap/100)*1.15]; print('   lost over 15% more than the stop:',len(w),w.sort_values('R')[['date','sym','R','res']].head(6).values.tolist())

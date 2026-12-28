# Which five to buy on a busy day, with every company included? Average result per trade. A look at the ranking rule, not a new rule.
import pandas as pd, numpy as np
rng=np.random.default_rng(7); R=pd.read_pickle('versions1.pkl'); S=pd.read_pickle('small1.pkl')
def five(X,key,asc): X=X.assign(k=key(X)); return X.sort_values(['date','k'],ascending=[True,asc]).groupby('date').head(5)
def m(x): f=x[(x.fill==1)&x.R.notna()]; d=f.groupby('date').R.agg(['sum','size']); a=f.R.mean(); return len(f),a,np.sqrt(((d['sum']-a*d['size'])**2).sum())/len(f)
sets={'S&P 500 full lists 2003-08':R[(R.v=='B')&(R.per==2003)],'2009-14':R[(R.v=='B')&(R.per==2009)],'2015-20':R[(R.v=='B')&(R.per==2015)],'2021-26':R[(R.v=='B')&(R.per==2021)],'all four':R[R.v=='B'],'old companies only, all four':R[R.v=='A'],'S&P 1500 full 2022-26':S[(S.v=='B')&(S.date>='2022-04-01')],'S&P 1500 old companies only':S[(S.v=='A')&(S.date>='2022-04-01')]}
for n,X in sets.items():
    X=X[(X.ratio>=1.5)&(X.mom>=20)]; days=X.groupby('date').date.transform('size'); X=X[days>5]
    a=m(five(X,lambda x:x.mom,False)); b=m(five(X,lambda x:x.mom,True)); c=[m(five(X,lambda x:rng.random(len(x)),True))[1] for _ in range(40)]; e=m(X)
    print(f'{n:32s} days with more than 5: strongest {a[1]:+.3f}R (n{a[0]}, se {a[2]:.3f}) | weakest {b[1]:+.3f}R (n{b[0]}, se {b[2]:.3f}) | random five {np.mean(c):+.3f}R ({min(c):+.3f} to {max(c):+.3f}) | all {e[1]:+.3f}R')

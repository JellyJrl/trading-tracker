import pandas as pd, numpy as np, sys
R=pd.read_pickle(f'versions{sys.argv[1] if len(sys.argv)>1 else 1}.pkl'); T=R[(R.ratio>=1.5)&(R.mom>=20)&(R.fill==1)&R.R.notna()]
def se(g): d=g.groupby('date').R.agg(['sum','size']); m=g.R.mean(); return np.sqrt(((d['sum']-m*d['size'])**2).sum())/len(g)
def line(g): return f'{len(g):5d} trades {100*(g.ret>0).mean():4.0f}% win {g.ret.mean():+5.2f}% {g.R.mean():+.3f}R (se {se(g):.3f})' if len(g)>4 else f'{len(g)} trades'
for v in 'ABC':
    X=T[T.v==v]; print(v,'all',line(X))
    for p,g in X.groupby('per'): print('   ',p,line(g))
    print('    still trading today',line(X[~X.gone])); print('    gone since         ',line(X[X.gone])); print('    no borrowed bar    ',line(X[X.b==0])); print('    borrowed bar       ',line(X[X.b==1])); print('    exits',X.how.value_counts(normalize=True).round(3).to_dict())
# top five a day, as the plan would order
for v in 'ABC':
    X=R[(R.v==v)&(R.ratio>=1.5)&(R.mom>=20)].sort_values(['per','date','mom'],ascending=[True,True,False]).groupby(['per','date']).head(5); X=X[(X.fill==1)&X.R.notna()]; print(v,'five strongest a day',line(X),'|',' '.join(f'{p}: {g.R.mean():+.3f}' for p,g in X.groupby('per')))

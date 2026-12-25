# Monthly habits of single US stocks on lists as they stood (S&P 500 in 2003, 2009, 2015, S&P 1500 in 2021): same-month seasonality, momentum, reversal, last year's losers in January
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd
b0=pd.Timestamp('2001-01-01'); R={}; L={}
for line in open('month.txt'):
    s,st,txt=line.rstrip('\n').split('|',2)
    if s.startswith('LIST'): L[s[5:]]=txt.split(','); continue
    if not txt or txt=='none': continue
    d=int(st); x={}
    for t in txt.split(','):
        if not t: continue
        if t[0]=='+': g,t=t[1:].split(':'); d+=int(g)
        else: d+=1
        m=b0+pd.Timedelta(days=d-1); x[m.year*12+m.month-1]=int(t)/1e4
    R[s]=x
R=pd.DataFrame(R).sort_index(); R=R.reindex(range(R.index.min(),R.index.max()+1)); print(R.shape,'months from',divmod(R.index.min(),12),'to',divmod(R.index.max(),12),{k:(len(v),sum(x in R for x in v)) for k,v in L.items()})
R=R.where(R.abs()<3); lg=np.log1p(R.clip(-.95,3)); LAST=2026*12+10   # November 2026 is the last whole month
era=[('us2003',2003,2008),('us2009',2009,2014),('us2015',2015,2020),('us2021',2021,2026)]
def score(kind,t,c):   # everything known at the end of month t, for month t+1
    if kind=='same month, up to 20 years': X=R[c].reindex([t+1-12*k for k in range(1,21)]); return X.mean().where(X.count()>=5)
    if kind=='same month minus other months':
        X=R[c].reindex([t+1-12*k for k in range(1,21)]); Y=R[c].loc[max(R.index[0],t-240):t]; return (X.mean()-Y.mean()).where(X.count()>=5)
    if kind=='same month, last 5 years': X=R[c].reindex([t+1-12*k for k in range(1,6)]); return X.mean().where(X.count()>=5)
    if kind=='last month (losers first)': return -R[c].loc[t]
    if kind=='12-month gain without the last': X=lg[c].loc[t-11:t-1]; return X.sum().where(X.count()>=10)
    if kind=='6-month gain': X=lg[c].loc[t-5:t]; return X.sum().where(X.count()>=6)
    if kind=='five years, losers first': X=lg[c].loc[t-59:t-12]; return -X.sum().where(X.count()>=40)
    if kind=='calmest year': X=R[c].loc[t-11:t]; return -X.std().where(X.count()>=10)
def res(kind,q=.1):
    o=[]; allx=[]
    for l,a,b in era:
        c=[x for x in L[l] if x in R]; e=[]
        for t in range(a*12-1,min((b+1)*12-1,LAST)):
            s=score(kind,t,c); n=R[c].loc[t+1]; k=s.notna()&n.notna(); s,n=s[k],n[k]
            if len(s)<60: continue
            r=s.rank(pct=True); e.append((n[r>1-q].mean()-n.mean(),n[r<=q].mean()-n.mean()))
        e=np.array(e); allx.append(e); f=lambda z:f"{100*z.mean():+.2f}% t{z.mean()/z.std()*np.sqrt(len(z)):+.1f}"; o.append(f"{a}-{b}: top {f(e[:,0])} bottom {f(e[:,1])}")
    return ' | '.join(o)
print('next month against the average stock on the list, best and worst tenth')
for k in ('same month, up to 20 years','same month minus other months','same month, last 5 years','last month (losers first)','12-month gain without the last','6-month gain','five years, losers first','calmest year'): print(k.ljust(32),res(k))
print('January: last year\'s worst tenth against the average, and the best tenth')
for l,a,b in era:
    c=[x for x in L[l] if x in R]
    for y in range(a,b+1):
        t=y*12-1; s=lg[c].loc[t-11:t].sum(min_count=11); n=R[c].loc[t+1]; k=s.notna()&n.notna(); s,n=s[k],n[k]; r=s.rank(pct=True); print(y,f'{100*(n[r<=.1].mean()-n.mean()):+.1f}% {100*(n[r>.9].mean()-n.mean()):+.1f}%',end='  ')
print()

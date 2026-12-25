# The same as a running book: buy at the close one day after the results when they beat expectations by a lot and the share jumped, hold n days, sell the S&P 500 future against it
import warnings; warnings.filterwarnings('ignore')
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()): exec(open('earn2.py').read().split("D['qs']=")[0])
import tvfut
f=tvfut.load()['CME_MINI:ES1!']; es=pd.Series(f[1],index=pd.Timestamp('2001-01-01')+pd.to_timedelta(f[0],'D')); es=es[~es.index.duplicated(keep='last')].reindex(pd.DatetimeIndex(dates),method='ffill').pct_change().fillna(0).values
D=D.sort_values('i').reset_index(drop=True); D['re1']=[(F[min(i+1,T-1),col[s]]/F[i-2,col[s]])/(mk[min(i+1,T-1)]/mk[i-2])-1 for s,i in zip(D.s,D.i)]
# cut-offs only from the 1,000 reports before
q=lambda c,p: D[c].shift(1).rolling(1000,min_periods=400).quantile(p)
D['up']=(D.sue>q('sue',.8))&(D.re1>q('re1',.8)); D['dn']=(D.sue<q('sue',.2))&(D.re1<q('re1',.2)); D['beat']=D.sue>q('sue',.8); D['jump']=D.re1>q('re1',.8)
RR=np.where(alive,np.nan_to_num(R),0)
def book(k,n,side=1,cost=.001,hedge=True,cap=25,each=.04):
    pnl=np.zeros(T); g=np.zeros(T); cnt=np.zeros(T)
    for s,i in zip(D.s[k],D.i[k]):
        a=i+1
        if a+1>=T or dv[i,col[s]]<1e7: continue
        if cnt[a+1]>=cap: continue
        b=min(a+n,T-1); w=each; pnl[a+1:b+1]+=side*w*(RR[a+1:b+1,col[s]]-(es[a+1:b+1] if hedge else 0)); pnl[a]-=w*cost; pnl[b]-=w*cost; g[a+1:b+1]+=w; cnt[a+1:b+1]+=1
    x=pd.Series(pnl,index=pd.DatetimeIndex(dates))['2022':]; return x,g[g>0].mean()
for nm,k,sd in (('big beat and jump','up',1),('big beat','beat',1),('jump','jump',1),('big miss and fall, sold short','dn',-1)):
    for n in (5,10,20,40,60):
        x,g=book(D[k],n,sd); y=x.groupby(x.index.year).sum()*100; print(nm.ljust(30),f'{n:2d} days: {x.mean()*25200:+5.1f}% a year, swings {x.std()*1587:4.1f}%, Sharpe {x.mean()/x.std()*15.87:+.2f}, average size {g:.2f}x',y.round(0).astype(int).to_dict())

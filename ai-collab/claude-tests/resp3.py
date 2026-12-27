# Basket: stops the test leaves out, and total risk to all stops, every day
import os,sys,warnings; warnings.filterwarnings('ignore'); os.chdir('/home/claude/research'); sys.path.insert(0,'/home/claude/research')
import numpy as np,pandas as pd,json,datetime as dt
from tvbook import PT,fut,use
use(PT); import inspect; print(inspect.getsource(fut.don))
B=json.load(open('basket16.json')); co=B['cols']; b90=pd.Timestamp('1990-01-01')
X=PT[co]; hi=X.rolling(200).max(); lo=X.rolling(200).min(); mid=(hi+lo)/2
pos={}; risk={}; hits=[]; n=0; ex=[]; pn=[]; pr={}
for d,pv,s,S,dp,w in B['days']:
    t=b90+pd.Timedelta(days=d)
    if t not in X.index: continue
    c=X.loc[t]; m=mid.loc[t]; tot=0
    for i,k in enumerate(co):
        p=pos.get(i)
        if p and c[k]*p[0]<=p[1]*p[0] and not p[4]: p[4]=True; hits.append((str(t.date()),k,p[0]==s[i],round((c[k]-p[1])*p[0]*p[2],4)))
        if p and p[0]!=s[i]: pos.pop(i); p=None
        if not p and s[i] and S[i]>0 and c[k]==c[k]:
            far=max(0,s[i]*(c[k]-m[k]))/S[i]+2; q=min(.15/16/pv,60)*w[i]/S[i]; pos[i]=p=[s[i],c[k]-s[i]*far*S[i],q,t,False]; n+=1; pr.setdefault('entry',[]).append(far*S[i]*q)
        if p: tot+=max(0,(c[k]-p[1])*p[0])*p[2]
    risk[t]=tot
r=pd.Series(risk)['2003':]; h=[x for x in hits if x[0]>='2003']; print('entries',n,'closes beyond the stop',len(h),'while the signal still said hold',sum(x[2] for x in h)); print(h[:8])
print('risk at opening, one market: middle %.3f, 95%% %.3f, highest %.3f'%tuple(np.quantile(pr['entry'],[.5,.95,1])))
print('basket risk to all stops from today\'s price: middle %.2f 95%% %.2f highest %.2f latest %.3f'%(r.median(),r.quantile(.95),r.max(),r.iloc[-1]))
D=pd.read_pickle('/root/claude-science-work/claude-042486f3/.cache/base_D.pkl'); D.index=pd.to_datetime(D.index); y=pd.DataFrame({'st':D.risk_open,'coin':D.coin*.1,'gold':D.goldpos*.05,'me':D.me*.10}); y['bk']=r.reindex(y.index).ffill().fillna(0); T=y.sum(1)
print('ALL parts, risk to stops: middle %.2f 95%% %.2f highest %.2f on %s'%(T.median(),T.quantile(.95),T.max(),T.idxmax().date()),y.loc[T.idxmax()].round(3).to_dict())
for b in(.3,.4,.5): print('   share of days over',b,round((T>b).mean(),3))
E=D.E; 
for n_ in(1,5): 
    f=E.shift(-n_)/E-1; print('   worst',n_,'day(s) %.3f on %s, total risk that evening %.2f'%(f.min(),f.idxmin().date(),T[f.idxmin()]))
e=E/E.shift(1)-1; q=e.quantile(.01); print('   daily 1%% expected shortfall %.3f'%e[e<=q].mean())
# joint shock on each day's book
ND=['SP500','NASDAQ','NIKKEI']

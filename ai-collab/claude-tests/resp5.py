import os,sys,warnings; warnings.filterwarnings('ignore'); os.chdir('/home/claude/research'); sys.path.insert(0,'/home/claude/research')
import numpy as np,pandas as pd,json
from tvbook import PT,use
use(PT); B=json.load(open('basket16.json')); co=B['cols']; b90=pd.Timestamp('1990-01-01'); X=PT[co]; mid=(X.rolling(200).max()+X.rolling(200).min())/2
D=pd.read_pickle('/root/claude-science-work/claude-042486f3/.cache/base_D.pkl'); D.index=pd.to_datetime(D.index); eq=D.E
def go(grow):
    pos={}; A={};C={};Np={}; ent=[]
    for d,pv,s,S,dp,w in B['days']:
        t=b90+pd.Timedelta(days=d)
        if t not in X.index or t<pd.Timestamp('2018-01-01') or t>eq.index[-1]: continue
        c=X.loc[t].values;m=mid.loc[t].values;a=cc=0;n=0;e=eq.get(t,np.nan) if grow else 1
        for i in range(16):
            p=pos.get(i)
            if p and p[0]!=s[i]: pos.pop(i);p=None
            if not p and s[i] and S[i]>0:
                far=max(0,s[i]*(c[i]-m[i]))/S[i]+2; q=min(.15/16/pv,60)*w[i]/S[i]*e; pos[i]=p=(s[i],c[i]-s[i]*far*S[i],q); ent.append((far*S[i]*q/e,str(t.date()),co[i]))
            if p: a+=max(0,(c[i]-p[1])*p[0])*p[2]/e; ex=m[i]-p[0]*2*S[i]; best=max(p[1]*p[0],ex*p[0]); cc+=max(0,c[i]*p[0]-best)*p[2]/e;n+=1
        A[t]=a;C[t]=cc;Np[t]=n
    return pd.Series(A),pd.Series(C),pd.Series(Np),ent
for g in(False,True):
    a,c,n,ent=go(g); print('sizes shrink as the account grows' if g else 'sizes as share of account at entry','| positions',round(n.mean(),1)); 
    for nm,x in(('to the original stops',a),('to the exit level plus two days',c)):
        y=pd.DataFrame({'st':D.risk_open,'coin':D.coin*.1,'gold':D.goldpos*.05,'me':D.me*.10}); y['bk']=x.reindex(y.index).ffill().fillna(0); T=y.sum(1); print('  ',nm,'basket middle %.2f 95%% %.2f max %.2f last %.2f | all parts middle %.2f 95%% %.2f max %.2f (%s)'%(x.median(),x.quantile(.95),x.max(),x.iloc[-1],T.median(),T.quantile(.95),T.max(),T.idxmax().date()),'over 50%% on %.2f of days'%(T>.5).mean())
        for dd in('2020-03-08','2020-03-11','2018-10-01'): print('      ',dd,y.loc[dd].round(2).to_dict())
e=pd.DataFrame(ent); print('entries since 2018',len(e),'risk middle',e[0].median().round(3),'over 3%',(e[0]>.03).sum(),'over 5%',(e[0]>.05).sum(),e.nlargest(3,0).values.tolist())

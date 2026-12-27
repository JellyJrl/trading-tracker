# Probability of backtest overfitting on the 216-setting menu, and bounds on the marked-to-market drop
import sys,itertools,hashlib,numpy as np; sys.path.insert(0,'/root/claude-science-work/claude-042486f3/.cache'); from audit_lib2 import *
nd=lambda u,a:defaultdict(lambda:u,kr5=a,tw5=a,th3=a); hr=lambda o:int(hashlib.md5((o['symbol']+str(o['atr'])).encode()).hexdigest()[:8],16)
M=[]
for pl,pe,(u,a),rk,b,m in itertools.product((6,8,10),(3,5,8),((1.3,3),(1.5,4),(2,5)),(0,1),(0,1),(0,1.25)):
    M.append(np.diff(np.log(np.r_[1,S.run(start='2003-01-01',places=pl,per_evening=pe,need=nd(u,a),rank=hr if rk else (lambda o:o['gain']),basket=b,month_end=m)])))
M=np.array(M); k=12; L=M.shape[1]//k; mu=np.array([M[:,i*L:(i+1)*L].sum(1) for i in range(k)]); s2=np.array([(M[:,i*L:(i+1)*L]**2).sum(1) for i in range(k)])
for how in('growth','sharpe'):
    bad=0;t=0;rk=[]
    for c in itertools.combinations(range(k),k//2):
        i=list(c); o=[x for x in range(k) if x not in c]; f=lambda z:mu[z].sum(0)/(np.sqrt(s2[z].sum(0)) if how=='sharpe' else 1); j=f(i).argmax(); r=(f(o)<f(o)[j]).mean(); bad+=r<.5; t+=1; rk.append(r)
    print('PBO on',how,round(bad/t,3),'| typical place of the winner on unseen blocks: better than',round(np.median(rk),2))
D,Tr,_=xrun(); idx={x.toordinal():i for i,x in enumerate(D.index)}; add=np.zeros(len(D)); real=0
import os; os.chdir('/home/claude/research'); sys.path.insert(0,'/home/claude/research'); from feat import table
F=pd.concat([table(['feat_a.txt']),table(['feat_b.txt'],cache='feat_oos.pkl')]); key={(a,b,c.toordinal()):(p,q,r,s,t) for a,b,c,p,q,r,s,t in zip(F.set,F.sym,F.date,F.c0,F.c1,F.c2,F.c3,F.c5)}
for frac in(.5,1.0):
    add[:]=0
    for x in Tr.itertuples():
        p=key.get((x.list,x.symbol,x.placed)); u=3*x.atr/(1-x.atr/100)
        last=0;v=dict(zip((1,2,3,4,6),p)) if p and p[0]==p[0] else None; w=0
        for d in range(x.placed+1,x.closed):
            if dt.date.fromordinal(d).weekday()<5: w+=1
            if v is not None: last=v.get(w,last) if v.get(w,last)==v.get(w,last) else last; val=last
            else: val=-frac*u
            if d in idx: add[idx[d]]+=x.size*val/100
    print('5.1 drop if every trade without prices sat',int(100*frac),'% of the way to its stop all the time:',round(mdd(D.E.values+add),3))

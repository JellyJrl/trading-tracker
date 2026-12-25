# day-level features per market list, all known at the evening of day d
import numpy as np, pandas as pd, datetime as dt
B=dt.date(2003,1,1)
def add(D,need=1.5):
    D=D.copy(); g=D.groupby(['set','d']); T=g.agg(n=('sym','size'),tb=('tb','first'),M_ap=('ap','mean'),M_day5=('day5','mean'),M_vol=('vol','mean'),M_loc=('loc','mean'),M_rsi=('rsi','mean'),M_pull=('pull','mean')).reset_index()
    out=[]
    for s,t in T.groupby('set'):
        t=t.sort_values('d').copy(); need_=need.get(s[:2],1.5) if isinstance(need,dict) else need; busy=(t.tb>=need_).values; d=t.d.values; st=np.zeros(len(t),int); last=-99; k=0
        wd=lambda a,b: np.busday_count(B+dt.timedelta(int(a)),B+dt.timedelta(int(b)))
        for i in range(len(t)):
            if busy[i]:
                k=k+1 if last>=0 and wd(last,d[i])<=2 else 1   # a one-day holiday or a single quiet day does not end the spell
                last=d[i]
            st[i]=k if busy[i] else 0
        t['streak']=st; t['sinceStart']=0
        # weekdays since the spell began
        out.append(t)
    T=pd.concat(out); return D.drop(columns=[c for c in T.columns if c in D.columns and c not in('set','d','tb')]).merge(T.drop(columns='tb'),on=['set','d'],how='left')

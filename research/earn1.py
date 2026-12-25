# Dips and company results: does it matter how close a US dip is to the next report, how long since the last one, and whether that one beat expectations?
import numpy as np, pandas as pd, bisect
from feat import table; from dayf import add
B=pd.Timestamp('2003-01-01'); E={}
num=lambda x: float(x) if x not in ('x','NaN','na','') else np.nan
for line in open('earn.txt'):
    if line.startswith('SET') or '|' not in line: continue
    s,last,txt=line.rstrip('\n').split('|',2); d=0; L=[]
    for t in txt.split(';'):
        f=t.split(':')
        if len(f)<3: continue
        d+=int(f[0]); L.append((d,num(f[1]),num(f[2])))
    E[s.split(':')[1]]=L
if __name__=='__main__':
    print(len(E),'companies,',sum(len(v) for v in E.values()),'reports,',sum(1 for v in E.values() for x in v if x[2]==x[2]),'with an expectation')
    for s in [x for x in ('AAPL','NVDA','KO','JPM','PEP','UNH','WMT') if x in E]: print(s,[(str((B+pd.Timedelta(days=d)).date()),a,e) for d,a,e in E[s][-9:]])
    A=table(['feat_a.txt'],cache='feat.pkl'); O=pd.read_pickle('feat_oos.pkl'); D=pd.concat([A[(A['set']=='us2015')],O[(O['set']=='us2021')&(O.y>=2021)]],ignore_index=True); D=add(D,need=1.5)
    n=len(D); nx=np.full(n,np.nan); pv=np.full(n,np.nan); su=np.full(n,np.nan); gr=np.full(n,np.nan)
    for i,(s,d) in enumerate(zip(D.sym.values,D.d.values)):
        L=E.get(s)
        if not L: continue
        ds=[x[0] for x in L]; k=bisect.bisect_right(ds,d)   # reports up to and including day d
        if k<len(L): nx[i]=ds[k]-d
        if k: pv[i]=d-ds[k-1]; a,e=L[k-1][1:]; su[i]=(a-e)/max(abs(e),1) if a==a and e==e else np.nan
        if k>=5: a0=L[k-5][1]; a=L[k-1][1]; gr[i]=(a-a0)/max(abs(a0),1) if a==a and a0==a0 else np.nan
    D['nx'],D['pv'],D['su'],D['gr']=nx,pv,su,gr; D.loc[D.nx>130,'nx']=np.nan; D.loc[D.pv>130,'pv']=np.nan; D.to_pickle('earn_dips.pkl')
    D['per']=np.where(D.y<=2020,'15-20','21-26')
    def ln(x): f=x[x.fill==1]; n=len(f); return f"{n:5d} {100*(f.R>0).mean():3.0f}% {f.R.mean():+.3f}R t{f.R.mean()/f.R.std()*np.sqrt(n):+4.1f}" if n>5 else f'{n} fills'
    for nm,X in (('every dip on busy days with a 20%+ six months',D[(D.tb>=1.5)&(D.mom>=20)]),('the eight strongest of the day',D[(D.tb>=1.5)&(D.mom>=20)].sort_values(['set','d','mom'],ascending=[True,True,False]).groupby(['set','d']).head(8))):
        print('\n'+nm,'| 2015-20',ln(X[X.per=='15-20']),'| 2021-26',ln(X[X.per=='21-26']))
        for lab,c,ed in (('days to the next report','nx',[1,3,6,11,21,41,131]),('days since the last report','pv',[0,2,4,8,15,31,61,131])):
            print(' ',lab)
            for a,b in zip(ed[:-1],ed[1:]): q=X[(X[c]>=a)&(X[c]<b)]; print(f'   {a:3d}-{b-1:3d}   ',ln(q[q.per=="15-20"]),'|',ln(q[q.per=="21-26"]))
        for lab,c in (('last report against expectations','su'),('earnings against a year before','gr')):
            e=np.nanquantile(X[c],[0,.2,.4,.6,.8,1]); print(' ',lab)
            for a,b in zip(e[:-1],e[1:]): q=X[(X[c]>=a)&((X[c]<b)|(b==e[-1]))]; print(f'   {a:+6.2f} to {b:+6.2f}',ln(q[q.per=="15-20"]),'|',ln(q[q.per=="21-26"]))

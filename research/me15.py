# Month-end inside the share market (idea: Quantpedia 2025, property and value beat the index in the last days): US sector funds against SPY, bought at the close or at the next open
import numpy as np, pandas as pd
b0=pd.Timestamp('2001-01-01'); O={}; C={}
for path in ('bondetf.txt','sectors.txt'):
    for line in open(path):
        s,st,txt=line.rstrip('\n').split('|',2)
        if txt.startswith('none'): continue
        d=int(st); D=[]; a_=[]; k_=[]
        for t in txt.split(','):
            if not t: continue
            g=1
            if t[0]=='+': g,t=t[1:].split(':'); g=int(g)
            a,k=[int(x)/1e4 for x in t.split('/')]; d+=g; D.append(d-1); a_.append(a); k_.append(k)
        ix=b0+pd.to_timedelta(D,'D'); O[s.split(':')[1]]=pd.Series(a_,index=ix); C[s.split(':')[1]]=pd.Series(k_,index=ix)
O,C=pd.DataFrame(O),pd.DataFrame(C); cal=O['SPY'].dropna().index; cal=cal[cal>='2002-06-01']; O,C=O.reindex(cal),C.reindex(cal); R=(1+O)*(1+C)-1
ym=pd.Series(cal.year*12+cal.month,index=cal); left=ym.groupby(ym).cumcount(ascending=False).values.copy(); left[ym.values==ym.values[-1]]+=5; first=ym.groupby(ym).cumcount().values
per=[('2003','2010'),('2011','2017'),('2018','2026'),('2021','2026'),('2003','2026')]
def sh(x):
    o=[]
    for a,b in per: y=x[a:b].dropna(); mo=y.groupby([y.index.year,y.index.month]).sum(); mo=mo[mo!=0]; o.append(f"{100*mo.mean():+.2f}% t{mo.mean()/mo.std()*np.sqrt(len(mo)):+.1f}")
    return ' '.join(o)
z=R/R.rolling(120,min_periods=60).std().shift(1); sp=z['SPY']; g=(z['SPY']-z['TLT']).groupby(ym).cumsum().shift(1)
print('fund minus SPY over the last days, % a month: 2003-10, 2011-17, 2018-26, 2021-26, all'); 
for n in (3,5):
    w=pd.Series(left<n,index=cal)
    for f in [q for q in ('XLU','XLP','XLV','XLK','QQQ','XLF','KRE','XLE','XLI','XLY','XLB','XHB','SMH','IWM','EEM','EFA','GDX','HYG') if q in R]:
        beta=(R[f].rolling(250,min_periods=100).cov(R.SPY)/R.SPY.rolling(250,min_periods=100).var()).shift(1); x=(R[f]-beta*R.SPY).where(w); e=((R[f]-beta*R.SPY)-np.where(left==n-1,O[f]-beta*O.SPY,0)).where(w); print(f'last {n} days {f}'.ljust(18),sh(x),'| bought at the open',sh(e))

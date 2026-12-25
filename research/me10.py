# Independent check: the same rule on the funds TLT, IEF and SPY (their own prices, no futures, no contract changes)
import numpy as np, pandas as pd, json
b0=pd.Timestamp('2001-01-01'); P={}
for line in open('bondetf.txt'):
    s,st,txt=line.rstrip('\n').split('|',2); d=int(st); c=1.; D=[d]; C=[1.]
    for t in txt.split(','):
        if not t: continue
        g=1
        if t[0]=='+': g,t=t[1:].split(':'); g=int(g)
        a,k=[int(x)/1e4 for x in t.split('/')]; d+=g; c*=(1+a)*(1+k); D.append(d); C.append(c)
    P[s]=pd.Series(C,index=b0+pd.to_timedelta(D,'D'))
P=pd.DataFrame(P); P.index=P.index-pd.Timedelta(days=1); P=P[P.index>='2002-08-01']; r=P.pct_change(); sd=r.ewm(span=60,min_periods=40).std(); z=(r/sd.shift(1)).clip(-8,8)
ym=pd.Series(P.index.year*12+P.index.month,index=P.index); left=ym.groupby(ym).cumcount(ascending=False).values.copy(); m=ym.values; left[m==m[-1]]+=5
def run(col,sig,cost=.02):
    pos=np.zeros(len(P)); e=np.nan; out=np.zeros(len(P))
    for i in range(60,len(P)-1):
        w=sig(i); s=sd[col].values
        if w!=pos[i]: out[i]-=cost*abs(w-pos[i])
        if w and w!=pos[i]: e=s[i]
        pos[i+1]=w
        if w: out[i+1]+=w*r[col].values[i+1]/e
    return pd.Series(out,index=P.index)
def sh(x):
    o=[]
    for a,b in (('2003','2010'),('2011','2017'),('2018','2026'),('2021','2026'),('2003','2026')): y=x[a:b]; n=int(b)-int(a)+1; mo=y.groupby([y.index.year,y.index.month]).sum(); o.append(f"{y.sum()/n:+5.1f} Sh{mo.mean()/mo.std()*np.sqrt(12):+.2f}")
    return ' | '.join(o)
print('no stops, dividends left out. 2003-10 | 2011-17 | 2018-26 | 2021-26 | all')
for c in ('NASDAQ:TLT','NASDAQ:IEF','AMEX:LQD'):
    x=run(c,lambda i:1 if left[i+1]<5 else 0); print(c.ljust(12),'last five days   ',sh(x)); mo=x.groupby([x.index.year,x.index.month]).sum(); M=mo.index.get_level_values(1); q=np.isin(M,[2,5,8,11]); print('   contract-change months',round(mo[q].mean(),2),' other months',round(mo[~q].mean(),2),' up',round(100*(mo[q]>0).mean()),round(100*(mo[~q]>0).mean()))
for bnd in ('NASDAQ:IEF','NASDAQ:TLT'):
    gap=(z['AMEX:SPY']-z[bnd]).groupby(ym).cumsum().values; x=run('AMEX:SPY',lambda i:-int(np.sign(gap[i])) if left[i+1]<5 and m[i+1]==m[i] and abs(gap[i])>=1 else 0); print('SPY against its lead over',bnd,sh(x))
# next to the futures version
z0=pd.Timestamp('1990-01-01'); leg=lambda n: pd.Series({z0+pd.Timedelta(days=int(k)):v for k,v in json.load(open(f'leg_m_{n}.json')).items()}).sort_index()
print('futures, bonds'.ljust(30),sh(leg('b4'))); print('futures, S&P'.ljust(30),sh(leg('s451')))

# The same orders priced from a second source: daily files kept by hand since 2009 (pystock-data), 2009 to March 2017
import pandas as pd, numpy as np, tarfile, glob, io, os
R=pd.read_pickle('versions1.pkl'); X=R[(R.v=='B')&(R.ratio>=1.5)&(R.mom>=20)&(R.fill==1)&R.R.notna()&(R.date>='2010-01-01')&(R.date<'2017-03-01')]; print('orders to check',len(X),'companies',X.sym.nunique())
if not os.path.exists('py.pkl'):
    want=set(X.sym.str.split('-').str[0])|set(X.sym); fs=sorted(glob.glob('dl/pystock-data/**/*.tar.gz',recursive=True)); print('files',len(fs)); o=[]
    for f in fs:
        try:
            with tarfile.open(f) as t:
                for m in t.getmembers():
                    if m.name.endswith('prices.csv'):
                        d=pd.read_csv(t.extractfile(m)); d=d[d.symbol.isin(want)]; o.append(d)
        except Exception as e: print(f,e)
    P=pd.concat(o); P['date']=pd.to_datetime(P.date); P=P.drop_duplicates(['symbol','date'],keep='last'); P.to_pickle('py.pkl')
P=pd.read_pickle('py.pkl')
for f in('open','high','low','close'): P[f]=pd.to_numeric(P[f],errors='coerce')
P=P.dropna(subset=['open','high','low','close']); G={s:g.set_index('date').sort_index() for s,g in P.groupby('symbol')}; out=[]
for r in X.itertuples():
    g=G.get(r.sym.split('-')[0])
    if g is None: out.append(None); continue
    i=g.index.searchsorted(r.date)
    if i<130 or i>=len(g)-1 or g.index[i]!=r.date: out.append(None); continue
    q=g.iloc[max(0,i-60):i+16]; k=min(i,60); o,h,l,c=[q[f].values for f in('open','high','low','close')]; tr=np.maximum(h[1:]-l[1:],np.maximum(abs(h[1:]-c[:-1]),abs(l[1:]-c[:-1]))); a=tr[:14].mean()
    for t in tr[14:k]: a=(a*13+t)/14
    if abs(a/c[k]*100/r.ap-1)>.2: out.append(('atr',)); continue
    lim=c[k]-a; e=k+1
    if not l[e]<lim: out.append(('nofill',)); continue
    p=min(o[e],lim); st,tg=p-3*a,p+a; res=None
    if l[e]<=st: res=st
    else:
        x=False
        for j in range(e+1,len(c)):
            if x: res=o[j]; break
            if l[j]<=st: res=min(o[j],st); break
            if h[j]>=tg: res=max(o[j],tg); break
            if j-e>=10: x=True
    out.append(('ok',100*(res/p-1)) if res else None)
X=X.assign(st=[z[0] if z else 'no data' for z in out],r2=[z[1] if z and z[0]=='ok' else np.nan for z in out])
for nm,g in (('still trading',X[~X.gone]),('gone since',X[X.gone])): k=g[g.st=='ok']; print(nm,g.st.value_counts().to_dict(),'| first source',round(k.res.mean(),2),'second',round(k.r2.mean(),2),'corr',round(k.res.corr(k.r2),3),'within 0.5 point',f'{100*((k.res-k.r2).abs()<.5).mean():.0f}%')

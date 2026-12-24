exec(open('coins1.py').read().split("b=(P[['btc','eth']]>P")[0])
vol=R.ewm(span=60,min_periods=30).std()*np.sqrt(365)
def don(look):
    hi=P.rolling(look,min_periods=look).max(); lo=P.rolling(look,min_periods=look).min(); mid=(hi+lo)/2
    A=P.values;H=hi.values;M=mid.values; out=np.zeros(A.shape); pos=np.zeros(A.shape[1]); trail=np.full(A.shape[1],np.nan)
    for i in range(A.shape[0]):
        a=A[i];h=H[i];m=M[i]
        trail=np.where(pos>0,np.fmax(trail,m),np.nan)
        ex=(pos>0)&((a<trail)|np.isnan(a)); pos=np.where(ex,0,pos)
        en=(pos==0)&(a>=h)&~np.isnan(h)&~ex; pos=np.where(en,1,pos); trail=np.where(en,m,trail); out[i]=pos
    return pd.DataFrame(out,index=days,columns=cols)
D={k:don(k) for k in (5,10,20,30,60,90,150,250,360)}
def univ(N,every='M'):
    e=pd.DataFrame(False,index=days,columns=cols); cur=[]; last=None
    for i,d in enumerate(days):
        k=d.month if every=='M' else d.year
        if k!=last:
            last=k
            if i>0: x=C.iloc[i-1].where(P.iloc[i-1].notna()).dropna().sort_values(ascending=False); cur=list(x.index[:N])
        e.loc[d,cur]=True
    return e
E={n:univ(n) for n in (2,3,5,10,15,20,30)}
ens=sum(D.values())/len(D); short=(D[10]+D[20]+D[30])/3; mid=(D[20]+D[60]+D[90])/3; longr=(D[90]+D[150]+D[250])/3; s50=(P>P.rolling(50).mean()).astype(float)
def go(sig,N,vt=0.25,cap=1.0,cost=c,div=None,band=0.0):
    w=(sig*E[N]*(vt/vol).clip(upper=cap)).fillna(0)/(div or N)
    if band:
        a=w.values.copy(); 
        for i in range(1,len(a)):
            keep=(np.abs(a[i]-a[i-1])<band*np.maximum(a[i-1],1e-9))&(a[i]>0)&(a[i-1]>0); a[i]=np.where(keep,a[i-1],a[i])
        w=pd.DataFrame(a,index=w.index,columns=w.columns)
    t=(w-w.shift(1).fillna(0)).abs().sum(axis=1); return (w.shift(1)*R).sum(axis=1)-t.shift(1).fillna(0)*cost,w
if __name__=='__main__':
    for nm,sig in (('ensemble',ens),('short',short),('mid',mid),('long',longr),('sma50',s50)):
        for N in (2,5,10,20):
            r,w=go(sig,N,vt=0.5,cap=1.0,band=0.2); show(f'{nm} top{N} vol50% per coin /N',r,w)

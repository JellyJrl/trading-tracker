exec(open('coins2.py').read().split("if __name__=='__main__':")[0])
def ls(look,N,k,hold=7,cost=c,volw=True,short=True,long=True,start=0):
    e=E[N].values; A=P.values; Rv=R.fillna(0).values; m=(P/P.shift(look)-1).values; v=vol.values; w=np.zeros(A.shape[1]); out=[]
    for i in range(len(A)):
        g=float((w*Rv[i]).sum()); w=w*(1+Rv[i])/(1+g) if g>-0.9 else w*0; t=0
        if i%hold==start:
            c_=np.where(e[i]&np.isfinite(m[i])&np.isfinite(v[i])&~np.isnan(A[i]))[0]; nw=np.zeros(A.shape[1])
            if len(c_)>=3*k:
                o=c_[np.argsort(-m[i,c_])]
                for s,sel in ((1,o[:k]),(-1,o[-k:])):
                    if (s>0 and long) or (s<0 and short): iv=(0.5/np.maximum(v[i,sel],0.2)) if volw else np.ones(k); nw[sel]=s*iv/k
            t=np.abs(nw-w).sum(); w=nw
        out.append(g-t*cost)
    return pd.Series(out,index=days)
for look in (7,14,30,60):
    for N,k in ((20,4),(30,5)): show(f'long {k} strongest, short {k} weakest of {N}, {look}d',sum(ls(look,N,k,start=s) for s in range(0,7,2))/4)
show('shorts only: 5 weakest of 30, 30d',sum(ls(30,30,5,start=s,long=False) for s in range(0,7,2))/4)
# trend in both directions
short_=(D[10]+D[20]+D[30])/3
def dons(look):
    hi=P.rolling(look,min_periods=look).max(); lo=P.rolling(look,min_periods=look).min(); mid=(hi+lo)/2; A=P.values;L=lo.values;Mi=mid.values; pos=np.zeros(A.shape[1]); out=np.zeros(A.shape)
    for i in range(len(A)):
        pos=np.where((pos>0)&(A[i]>Mi[i]),0,pos); pos=np.where((pos==0)&(A[i]<=L[i]),1,pos); pos=np.where(np.isnan(A[i]),0,pos); out[i]=pos
    return pd.DataFrame(out,index=days,columns=cols)
for k in (20,50): 
    for N in (2,10): r,w=go(-dons(k),N,vt=0.5,band=0.2); show(f'short new {k}-day lows, top {N}',r,w)

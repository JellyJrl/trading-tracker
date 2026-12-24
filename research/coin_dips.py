exec(open('coins2.py').read().split("if __name__=='__main__':")[0])
def rsi(p,n=2):
    d=p.diff(); u=d.clip(lower=0).ewm(alpha=1/n,adjust=False,min_periods=n).mean(); v=(-d.clip(upper=0)).ewm(alpha=1/n,adjust=False,min_periods=n).mean(); return 100-100/(1+u/v)
r2=rsi(P); s50_=P.rolling(50).mean(); s100=P.rolling(100).mean(); s5=P.rolling(5).mean()
def dip(lim,tr,N,hold=10):
    e=E[N].values; A=P.values; S=(P>tr).values&e&(r2<lim).values; X=(P>s5).values; pos=np.zeros(A.shape[1]); age=np.zeros(A.shape[1]); out=np.zeros(A.shape)
    for i in range(len(A)):
        age=np.where(pos>0,age+1,0); pos=np.where((pos>0)&(X[i]|(age>=hold)),0,pos); pos=np.where((pos==0)&S[i],1,pos); out[i]=pos
    w=pd.DataFrame(out,index=days,columns=cols)/N; t=(w-w.shift(1)).abs().sum(axis=1); return (w.shift(1)*R).sum(axis=1)-t.shift(1).fillna(0)*c,w
for lim in (5,10,20):
    for nm,tr in (('50d',s50_),('100d',s100)):
        r,w=dip(lim,tr,10); show(f'coin dips rsi<{lim} above {nm} top10',r,w)

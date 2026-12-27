exec(open('/home/claude/tfnn/t9.py').read().split("# +1 up / long")[0])
# 4) "Up four days in a row: higher within five days 73% of the time; five days in a row: 83%"
r1=spy.pct_change(); up=(r1>0).astype(int); st=up.groupby((up==0).cumsum()).cumsum()
mx=pd.concat([spy.shift(-k) for k in range(1,6)],axis=1).max(axis=1); ok=spy.shift(-5).notna()
def ln(m,n):
    m=m&ok; a=(mx/spy>1)[m]; b=(spy.shift(-5)/spy>1)[m]; print(f'  {n:26s} {m.sum():5d} times: a higher close at some point in the next 5 days {100*a.mean():.0f}%, still higher on day 5 {100*b.mean():.0f}%, average {100*(spy.shift(-5)/spy-1)[m].mean():+.2f}%')
print(f'S&P 500, {spy.index[0].date()} on'); ln(st==4,'4th up day in a row'); ln(st==5,'5th up day in a row'); ln(spy>0,'any day at all'); ln(st==0,'after a down day')
# 5) "a high-volume low gets tested again about 90% of the time". US stocks 2021-26: a new 60-day closing low that then bounces at least 2 usual days
R=np.where(np.abs(r)<.6,r,np.nan); sd=pd.DataFrame(R).ewm(span=35,min_periods=20).std().shift(1).values; dvm=pd.DataFrame(dv).rolling(20,min_periods=10).median().values; mv=pd.DataFrame(np.where(vo>0,vo,np.nan)).rolling(60,min_periods=40).median().shift(1).values
liq=(dvm>2e7)&(px>5)&~bad[None,:]&(sd>.004); P=np.cumprod(1+np.nan_to_num(R),0)
@njit
def lows(P,V,MV,sd,liq,H):
    n,m=P.shape; o=[]
    for j in range(m):
        t=61
        while t<n-H-15:
            if liq[t,j] and MV[t,j]>0 and P[t,j]<=P[t-60:t,j].min():
                b=-1
                for i in range(t+1,t+11):
                    if P[i,j]<P[t,j]: break
                    if P[i,j]>=P[t,j]*(1+2*sd[t,j]): b=i; break
                if b>0:
                    hit=0.
                    for i in range(b+1,b+H+1):
                        if P[i,j]<=P[t,j]*(1+.25*sd[t,j]): hit=1.; break
                    o.append((float(t),V[t,j]/MV[t,j],hit)); t=b
            t+=1
    return o
for H in(21,63,126):
    d=pd.DataFrame(lows(P,vo,mv,sd,liq,H),columns=['t','q','hit']); print(f'back to the low within {H} trading days: '+', '.join(f'{n} {100*x.hit.mean():.0f}% ({len(x)})' for n,x in(('normal volume (under 1.3x)',d[d.q<1.3]),('1.3-2x',d[(d.q>=1.3)&(d.q<2)]),('over 2x',d[d.q>=2]),('over 4x',d[d.q>=4]))))

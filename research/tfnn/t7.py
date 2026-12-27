exec(open('/home/claude/tfnn/base.py').read())
# 1) Tom O'Brien / Tim Ord: is volume on a break or a retest of an old low/high worth anything? US stocks, about 6 years, only those trading over $20m a day.
R=np.where(np.abs(r)<.6,r,np.nan); print('days',len(D),str(D[0])[:10],str(D[-1])[:10])
sd=pd.DataFrame(R).ewm(span=35,min_periods=20).std().shift(1).values; dvm=pd.DataFrame(dv).rolling(20,min_periods=10).median().values
liq=(dvm>2e7)&(px>5)&~bad[None,:]&(sd>.004)
Zs=np.clip(R/sd,-8,8); Zs=np.where(liq,Zs,np.nan); mk=np.nanmean(Zs,axis=1)          # the average stock that day
rel=np.nan_to_num(np.where(np.isfinite(R),np.clip(np.nan_to_num(R)/np.where(sd>0,sd,np.nan),-8,8)-mk[:,None],0.))
CR=np.vstack([np.zeros((1,rel.shape[1])),np.cumsum(rel,0)]); P=np.cumprod(1+np.nan_to_num(R),0)
@njit
def ev(P,V,sd,liq,CR,sgn,mode,look,gap,H):
    n,m=P.shape; out=[]
    for j in range(m):
        last=-99
        for t in range(look+1,n-H-1):
            if not liq[t,j] or t-last<10: continue
            a=t-look; b=t-gap; k=a
            for i in range(a,b+1):
                if sgn*P[i,j]>sgn*P[k,j]: k=i          # sgn -1: lowest close, +1: highest close
            if k<=a+1 or k>=b: continue                # has to be a real turning point with bars on both sides
            if not(V[k,j]>0 and V[t,j]>0): continue
            x=sgn*(P[t,j]/P[k,j]-1)/sd[t,j]            # how far beyond the old extreme, in usual days
            y=sgn*(P[t-1,j]/P[k,j]-1)
            if mode==0: ok=x>0 and y<=0                # closes through it today
            else: ok=-.75<=x<=0 and y<=0 and sgn*(P[t,j]-P[t-1,j])>0      # comes back to it and closes on the right side
            if ok:
                last=t; out.append((float(t),V[t,j]/V[k,j],CR[t+6,j]-CR[t+1,j],CR[t+11,j]-CR[t+1,j],CR[t+21,j]-CR[t+1,j]))
    return out
def show(nm,rows,want):
    d=pd.DataFrame(rows,columns=['t','q','h5','h10','h20']); d['mo']=pd.Series(pd.to_datetime(D[d.t.astype(int)])).dt.to_period('M').values
    print(f'\n{nm}: {len(d)} cases. TFNN expects {want}')
    def ln(x):
        s=[]
        for h in('h5','h10','h20'):
            g=x.groupby('mo')[h].agg(['sum','size']); mu=x[h].mean(); e=np.sqrt(((g['sum']-mu*g['size'])**2).sum())/g['size'].sum(); s.append(f'{mu:+.2f} (t {mu/e:+.1f})')
        return ' | '.join(s)
    for a,b,c in((0,.6,'much lighter volume'),(.6,.9,'lighter'),(.9,1.1,'same'),(1.1,2,'heavier'),(2,1e9,'more than double')):
        x=d[(d.q>=a)&(d.q<b)]; print(f'  {c:20s} {len(x):6d}  after 5/10/20 days, usual days against the average stock: {ln(x)}')
print('up is +, down is -')
show('closes BELOW an old low',ev(P,vo,sd,liq,CR,-1,0,60,5,21),'minus on heavy volume, a bounce (+) on light')
show('closes ABOVE an old high',ev(P,vo,sd,liq,CR,1,0,60,5,21),'plus on heavy volume, a failure (-) on light')
show('comes back to an old LOW and holds above it',ev(P,vo,sd,liq,CR,-1,1,60,5,21),'plus on light volume')
show('comes back to an old HIGH and stays under it',ev(P,vo,sd,liq,CR,1,1,60,5,21),'minus on light volume')

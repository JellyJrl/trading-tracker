exec(open('/home/claude/tfnn/base.py').read())
# 2) Basil Chapman's wave: count higher peaks A, B, C, D from the lowest low. "In a buy mode it should go to at least four higher peaks"; "at D other things can happen".
rng=np.random.default_rng(11); X=ohlc.load(); MK=[k for k in X if k not in('TVC:VIX',)]
def shuffled(a):
    o=a.o.values/a.c.shift(1).values; h=a.h.values/a.o.values; l=a.l.values/a.o.values; c=a.c.values/a.o.values; i=np.arange(1,len(a)); rng.shuffle(i); p=1.; R=[]
    for k in i: op=p*o[k]; R.append((op,op*h[k],op*l[k],op*c[k])); p=op*c[k]
    return pd.DataFrame(R,columns=['o','h','l','c'])
@njit
def waves(h,l,c,e9,e14,look,mode):
    """mode 0: count from B. mode 1: only if the 9 average is above the 14 when B is made (his buy mode). Returns starts at B, reached D, bars where D is confirmed"""
    n=len(c); nb=0; nd=0; D=[]; B_=[]; t=look
    while t<n-2:
        lo=True
        for i in range(t-look,t):
            if l[i]<=l[t]: lo=False; break
        if not lo: t+=1; continue
        s=t; base=l[s]; cnt=0; pk=-1.; i=s+1; use=False; done=False
        while i<n-1:
            if l[i]<base: break
            if h[i]>=h[i-1] and h[i]>h[i+1] and h[i]>pk:
                pk=h[i]; cnt+=1
                if cnt==2:
                    use=(mode==0) or e9[i]>e14[i]
                    if use: nb+=1; B_.append(i+1)
                if cnt==4:
                    if use: nd+=1; D.append(i+1)
                    done=True; break
            i+=1
        if not done and i>=n-1:
            if use and cnt<4: nb-=1       # still running at the end of the data
            break
        t=i if i>t else t+1
    return nb,nd,D,B_
def run(f,mode):
    nb=nd=0; A=[];Bs=[]
    for k in MK:
        a=f(X[k]); c=a.c; v=c.pct_change().rolling(20).std().values; cc=c.values
        x=waves(a.h.values,a.l.values,cc,c.ewm(span=9,adjust=False).mean().values,c.ewm(span=14,adjust=False).mean().values,20,mode); nb+=x[0]; nd+=x[1]
        for L,Q in((x[2],A),(x[3],Bs)):
            for e in L:
                if e+20<len(cc) and v[e]>0: Q.append([(cc[e+q]/cc[e]-1)/v[e] for q in(5,10,20)])
    return nb,nd,np.array(A),np.array(Bs)
allv=[]
for k in MK:
    c=X[k].c; v=c.pct_change().rolling(20).std(); allv.append(pd.concat([(c.shift(-q)/c-1)/v for q in(5,10,20)],axis=1).dropna().values)
base=np.vstack(allv).mean(0); print('markets',len(MK),'any day, next 5/10/20 days in usual days:',np.round(base,2))
for mode,nm in((0,'from any 20-day low, once peak B is in'),(1,'same, only with the 9 average above the 14 (his buy mode)')):
    print(nm)
    for f,g in((lambda a:a,'real prices'),(shuffled,'shuffled, meaningless prices')):
        if g[0]=='s': xs=[run(f,mode) for _ in range(5)]; nb=sum(x[0] for x in xs); nd=sum(x[1] for x in xs); print(f'  {g:30s} {nb:5d} reached B, {100*nd/nb:.0f}% went on to D'); continue
        nb,nd,A,B=run(f,mode); print(f'  {g:30s} {nb:5d} reached B, {100*nd/nb:.0f}% went on to D')
        for Q,w in((B,'after B'),(A,'after D')):
            m=Q.mean(0); se=Q.std(0)/len(Q)**.5; print(f'     {w}: next 5/10/20 days '+' | '.join(f'{x:+.2f} (against any day {x-b:+.2f}, t {(x-b)/s:+.1f})' for x,b,s in zip(m,base,se)),len(Q))

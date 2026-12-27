exec(open('/home/claude/tfnn/base.py').read())
rng=np.random.default_rng(7)
X=ohlc.load(); MK=[k for k in X if k not in('TVC:VIX',)]
# random walks with the same daily swings, gaps and ranges: shuffle each market's own days
def shuffled(a):
    o=a.o.values/a.c.shift(1).values; h=a.h.values/a.o.values; l=a.l.values/a.o.values; c=a.c.values/a.o.values; i=np.arange(1,len(a)); rng.shuffle(i); p=1.; R=[]
    for k in i: op=p*o[k]; R.append((op,op*h[k],op*l[k],op*c[k])); p=op*c[k]
    return pd.DataFrame(R,columns=['o','h','l','c'])
def td(a,sg):
    """sg=1: tops (closes above the close four bars earlier). Returns counts for his two claims and the moves after a finished, confirmed pattern"""
    c=a.c.values*1.; hi=a.h.values if sg>0 else -a.l.values; c=c if sg>0 else -c; n=0; st=[0,0,0,0]; after=[]; cc=a.c.values; vol=pd.Series(cc).pct_change().rolling(20).std().values
    for i in range(4,len(c)-12):
        n=n+1 if c[i]>c[i-4] else 0
        if n==8:
            top=hi[i]>=hi[i-7:i+1].max(); done=c[i+1]>c[i-3]; st[0]+=1; st[1]+=done; st[2]+=top; st[3]+=top and done
        if n==9:
            m=hi[i-8:i+2]; k=int(m.argmax())      # bar 8, 9 or the one after has to hold the extreme
            if k>=7 and vol[i]>0: e=i+1; after.append([-sg*(cc[e+h]/cc[e]-1)/vol[i] for h in(1,2,5,10)])
    return st,after
def tot(f):
    S_=np.zeros(4); A=[]
    for k in MK:
        for sg in(1,-1): s,a=td(f(X[k]),sg); S_+=s; A+=a
    return S_,np.array(A)
for nm,f in(('real prices',lambda a:a),('shuffled, meaningless prices',shuffled)):
    s,a=tot(f); print(f'{nm}: {int(s[0])} counts reached bar 8. Bar 8 the extreme: {int(s[2])}, finished {100*s[3]/s[2]:.0f}%. Any bar 8: finished {100*s[1]/s[0]:.0f}%.')
    m=a.mean(0); t=m/(a.std(0)/len(a)**.5); print('   after a confirmed TD9 (against the count), in usual days: '+', '.join(f'{h} days {x:+.2f} (t {y:+.1f})' for h,x,y in zip((1,2,5,10),m,t)),f'| {len(a)} patterns, right after 2 days {100*(a[:,1]>0).mean():.0f}%')
# AB=CD: once price is back past B, does it get to C + AB before falling back below C?
@njit
def ab(P,thr,rmax,rmin):
    n=len(P); d=1; ext=P[0]; exi=0; pv=[(0,P[0],0)]; hit=0; tot=0; exp=0.; act=False; C=0.; T=0.
    used=-1
    for i in range(1,n):
        p=P[i]
        if act:
            if p>=T: hit+=1; tot+=1; act=False
            elif p<C: tot+=1; act=False
        if d>0:
            if p>ext: ext=p; exi=i
            elif ext-p>=thr: pv.append((exi,ext,1)); d=-1; ext=p; exi=i
        else:
            if p<ext: ext=p; exi=i
            elif p-ext>=thr: pv.append((exi,ext,-1)); d=1; ext=p; exi=i
        if d==1 and not act and len(pv)>=4 and pv[-1][2]==-1 and pv[-1][0]!=used:
            c=pv[-1][1]; b=pv[-2][1]; a=pv[-3][1]; AB=b-a
            if AB>0 and c>a:
                rr=(b-c)/AB
                if rmin<=rr<=rmax and p>b:
                    used=pv[-1][0]
                    if p<c+AB: act=True; C=c; T=c+AB; exp+=(p-c)/(T-c)
                    
    return hit,tot,exp
print('\nAB=CD: after price passes B, how often it reaches the 1-to-1 level before breaking C')
for lo,hi in((0.,.382),(.382,.618),(.618,1.),(0.,1.)):
    r_=[0,0,0.]; q=[0,0,0.]; z_=[0,0,0.]
    for c,x in Z.items():
        for sg in(1,-1):
            v=sg*x.values; w=v.copy(); rng.shuffle(w)
            for D_,s in((r_,v),(z_,w)):
                a=ab(np.cumsum(s),2.,hi,lo); D_[0]+=a[0];D_[1]+=a[1];D_[2]+=a[2]
    for c,(x,ok) in S.items(): a=ab(np.cumsum(x.values),2.,hi,lo); q[0]+=a[0];q[1]+=a[1];q[2]+=a[2]
    f=lambda u:f'{100*u[0]/u[1]:.0f}% of {u[1]} (pure chance {100*u[2]/u[1]:.0f}%)'; print(f'  pullback {lo:.3f}-{hi:.3f}: futures {f(r_)} | US stocks rising {f(q)} | shuffled futures {f(z_)}')

exec(open('/home/claude/tfnn/base.py').read())
# Gartley (bullish): X low, A high, B gives back about 61.8% of XA, C below A, D about 78.6% of XA with CD close to AB. Buy D, target 61.8% of A-D back up, stop just under X.
@njit
def gart(P,thr,b0,b1,d0,d1,s0,s1,tf,sf,maxd,cost):
    n=len(P); out=[]; d=1; ext=P[0]; exi=0; pv=[(0,P[0],0)]; t0=-1; e=0.;st=0.;tg=0.
    for i in range(1,n):
        p=P[i]
        if t0>=0 and (p<=st or p>=tg or i-t0>=maxd): out.append((t0,(p-e-cost)/(e-st),1. if p>=tg else 0.,(tg-e)/(e-st))); t0=-1
        if d>0:
            if p>ext: ext=p; exi=i
            elif ext-p>=thr: pv.append((exi,ext,1)); d=-1; ext=p; exi=i
        else:
            if p<ext: ext=p; exi=i
            elif p-ext>=thr: pv.append((exi,ext,-1)); d=1; ext=p; exi=i
        if d==-1 and len(pv)>=5 and pv[-1][2]==1 and t0<0:
            C=pv[-1][1];B=pv[-2][1];A=pv[-3][1];X=pv[-4][1]; xa=A-X; ab=A-B
            if xa>0 and ab>0 and C<A and B>X and b0<=ab/xa<=b1:
                q=(A-p)/xa; r=(C-p)/ab
                if d0<=q<=d1 and s0<=r<=s1 and p>X:
                    e=p; st=X-sf*xa; tg=p+tf*(A-p); t0=i
    return out
def go(*a):
    F_=[];S_=[]
    for c,x in Z.items():
        for sg in(1,-1):
            for i,y,w,rr in gart(sg*x.cumsum().values,*a): F_.append((x.index[i],y,w,rr))
    for c,(x,ok) in S.items():
        o=ok.values
        for i,y,w,rr in gart(x.cumsum().values,*a):
            if o[i]: S_.append((x.index[i],y,w,rr))
    r=[]
    for q,sp in((F_,'2014-01-01'),(S_,'2024-01-01')):
        d=pd.DataFrame(q,columns=['t','y','w','rr']); d['y']=d.y.clip(-3,5); need=(1/(1+d.rr)).mean(); r.append(f'{len(d):5d} trades, target hit {100*d.w.mean():.0f}%, break-even needs {100*need:.0f}%, average {d.y.mean():+.3f}R (early {d.y[d.t<sp].mean():+.2f}, late {d.y[d.t>=sp].mean():+.2f}, t {d.y.mean()/d.y.std()*len(d)**.5:+.1f})')
    return r
print('Gartley on daily closes. futures | US stocks 2021-26')
for nm,a in (('as taught: B 0.55-0.68, D 0.74-0.84, CD 0.8-1.3 of AB',(2.,.55,.68,.74,.84,.8,1.3,.618,.02,60,.05)),('wrong numbers: B 0.35-0.48, D 0.74-0.84',(2.,.35,.48,.74,.84,.5,3.,.618,.02,60,.05)),('wrong numbers: B 0.55-0.68, D 0.55-0.70',(2.,.55,.68,.55,.70,.5,1.3,.618,.02,60,.05)),('any shape, D anywhere 0.5-0.95',(2.,.2,.95,.5,.95,.3,3.,.618,.02,60,.05))):
    f,s=go(*a); print(' ',nm); print('     futures',f); print('     stocks ',s)
# Santa rally: last five trading days of the year and first two of the next
P=pd.Series(1.,index=[0])
def etf(sym):
    for line in open('bondetf.txt'):
        if line.startswith(sym+'|'):
            s,st,txt=line.rstrip('\n').split('|',2); d=int(st); R=[(d,0,0)]
            for t in txt.split(','):
                if not t: continue
                g=1
                if t[0]=='+': g,t=t[1:].split(':'); g=int(g)
                a,k=[int(x)/1e4 for x in t.split('/')]; d+=g; R.append((d,a,k))
            A=np.array(R); return pd.Series((1+A[:,1])*(1+A[:,2]),index=pd.Timestamp('2001-01-01')+pd.to_timedelta(A[:,0]-1,'D')).cumprod()
spy=etf('AMEX:SPY'); r7=[]; r3=[]
for y in range(2002,2026):
    a=spy[spy.index.year==y]; b=spy[spy.index.year==y+1]
    if len(b)<2: continue
    r7.append((y,b.iloc[1]/a.iloc[-6]-1)); 
    q=a[a.index<=f'{y}-12-28']; r3.append((y,a.iloc[-1]/q.iloc[-1]-1))
x=np.array([v for _,v in r7]); base=(spy.shift(-7)/spy-1).dropna(); print(f'\nSanta rally, S&P 500, {len(x)} years: average {100*x.mean():+.2f}%, up {100*(x>0).mean():.0f}% of years; any seven days: {100*base.mean():+.2f}%, up {100*(base>0).mean():.0f}%')
x=np.array([v for _,v in r3]); print(f'from the 28 December close to the year end: average {100*x.mean():+.2f}%, up {100*(x>0).mean():.0f}%')
u=r7[-10:]; print('last ten:',[f'{y}: {100*v:+.1f}%' for y,v in u])
# the member's own target: 1.2 times the amount risked
@njit
def gart12(P,thr,maxd,cost):
    n=len(P); out=[]; d=1; ext=P[0]; exi=0; pv=[(0,P[0],0)]; t0=-1; e=0.;st=0.;tg=0.
    for i in range(1,n):
        p=P[i]
        if t0>=0 and (p<=st or p>=tg or i-t0>=maxd): out.append((t0,(p-e-cost)/(e-st),1. if p>=tg else 0.)); t0=-1
        if d>0:
            if p>ext: ext=p; exi=i
            elif ext-p>=thr: pv.append((exi,ext,1)); d=-1; ext=p; exi=i
        else:
            if p<ext: ext=p; exi=i
            elif p-ext>=thr: pv.append((exi,ext,-1)); d=1; ext=p; exi=i
        if d==-1 and len(pv)>=5 and pv[-1][2]==1 and t0<0:
            C=pv[-1][1];B=pv[-2][1];A=pv[-3][1];X=pv[-4][1]; xa=A-X; ab=A-B
            if xa>0 and ab>0 and C<A and B>X and .55<=ab/xa<=.68:
                q=(A-p)/xa; r=(C-p)/ab
                if .74<=q<=.84 and .8<=r<=1.3 and p>X: e=p; st=X-.02*xa; tg=e+1.2*(e-st); t0=i
    return out
F_=[x for c,q in Z.items() for sg in(1,-1) for x in gart12(sg*q.cumsum().values,2.,60,.05)]; S_=[x for c,(q,ok) in S.items() for x in gart12(q.cumsum().values,2.,60,.05) if ok.values[x[0]]]
for nm,q in(('futures',F_),('stocks',S_)): a=np.array(q); print(nm,len(a),f'target 1.2 to 1: hit {100*a[:,2].mean():.0f}%, break-even needs 45%, average {np.clip(a[:,1],-3,5).mean():+.2f}R')

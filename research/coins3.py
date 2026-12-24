exec(open('coins2.py').read().split("if __name__=='__main__':")[0])
import json
def dump(nm,r):
    base=pd.Timestamp('1990-01-01'); json.dump({int((d-base).days):round(float(x),6) for d,x in r.items() if d>=pd.Timestamp('2017-06-01') and x!=0},open(f'leg_{nm}.json','w'))
short=(D[10]+D[20]+D[30])/3
# don20 alone, in plain steps, held at the size set on entry
def fixed(sig,N,vt=0.5,cap=1.0,cost=c,div=None,maxpos=None):
    e=E[N].values; s=(sig.values>0)&e; vv=(vt/vol).clip(upper=cap).fillna(0).values/(div or N); Rv=R.fillna(0).values; k=len(cols); w=np.zeros(k); out=[]; nt=0; hold=[]
    for i in range(len(days)):
        g=float((w*Rv[i]).sum()); w=w*(1+Rv[i])/(1+g) if g>-1 else w*0; on=s[i]; 
        want=np.where(on&(w<=0),vv[i],np.where(on,w,0)); 
        if maxpos: 
            new=np.where(on&(w<=0))[0]; free=maxpos-int(((w>0)&on).sum())
            if len(new)>free:
                order=new[np.argsort(-C.iloc[i].reindex(cols).fillna(0).values[new])]; want[order[max(0,free):]]=0
        t=np.abs(want-w).sum(); nt+=(np.abs(want-w)>1e-9).sum(); out.append(g-t*cost); w=want; hold.append((w>0).sum())
    r=pd.Series(out,index=days); return r,nt/len(days)*365,np.mean(hold)
if __name__=='__main__':
    for k in (10,20,30,60):
        for N in (5,10): r,t,h=fixed(D[k],N); show(f'don{k} top{N} fixed size vol50/N',r); print(f'       {t:.0f} orders a year, {h:.1f} held')
    r1,w=go(short,10,vt=0.5,band=0.2); r2,t,h=fixed(D[20],10); r3,t,h=fixed(D[20],5)
    b=(P[['btc','eth']]>P[['btc','eth']].rolling(50).mean()).astype(float)*0.25; tt=(b-b.shift(1).fillna(0)).abs().sum(axis=1); r0=(b.shift(1)*R[['btc','eth']]).sum(axis=1)-tt.shift(1).fillna(0)*c
    print(pd.DataFrame({'now':r0,'short10':r1,'d20t10':r2,'d20t5':r3})['2018':].corr().round(2))
    dump('coin_short10',r1); dump('coin_d20t10',r2); dump('coin_d20t5',r3); dump('coin_now',r0)

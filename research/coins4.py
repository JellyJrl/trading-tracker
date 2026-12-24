import json
exec(open('coins2.py').read().split("if __name__=='__main__':")[0])
L=json.load(open('coin_lists.json')); mp={'eos':'eos_eth','trx':'trx_eth','matic':'matic_eth','shib':'shib_eth','avax':'avaxc','leo':'leo_eth','vet':'vet_eth','qtum':'qtum_eth','icx':'icx_eth','ae':'ae_eth','aion':'aion_eth','btm':'btm_eth','lrc':'lrc_eth','nas':'nas_eth','zil':'zil_eth','zro':'zrx'}
have=set(cols); cov=[]
def Ev(N):
    e=pd.DataFrame(False,index=days,columns=cols)
    for d,x in L.items():
        d0=pd.Timestamp(d); d1=d0+pd.offsets.MonthBegin(1); got=[mp.get(c,c) for c in x[:N] if mp.get(c,c) in have]; cov.append((d,len(got))); e.loc[(e.index>=d0)&(e.index<d1),got]=True
    return e
E['v10']=Ev(10); E['v20']=Ev(20); E['v5']=Ev(5)
c1=[n for d,n in cov if d>='2018']; print('priced coins among the 10 most traded: ',[n for d,n in cov[:len(L)] if d[5:7]=='01'])
from importlib import reload
def fixed(sig,N,div,vt=0.5,cap=1.0,cost=c):
    e=E[N].values; s=(sig.values>0)&e; vv=(vt/vol).clip(upper=cap).fillna(0).values/div; Rv=R.fillna(0).values; w=np.zeros(len(cols)); out=[]; nt=0
    for i in range(len(days)):
        g=float((w*Rv[i]).sum()); w=w*(1+Rv[i])/(1+g); on=s[i]; want=np.where(on&(w<=0),vv[i],np.where(on,w,0)); t=np.abs(want-w).sum(); nt+=(np.abs(want-w)>1e-9).sum(); out.append(g-t*cost); w=want
    return pd.Series(out,index=days),nt/len(days)*365
for k in (10,20,30):
    for N,dv in (('v5',5),('v10',10),('v20',20),(10,10),(20,20)): r,t=fixed(D[k],N,dv); show(f'don{k} list {N}',r); 
def dump(nm,r):
    base=pd.Timestamp('1990-01-01'); json.dump({int((d-base).days):round(float(x),6) for d,x in r.items() if d>=pd.Timestamp('2017-06-01') and x!=0},open(f'leg_{nm}.json','w'))
b=(P[['btc','eth']]>P[['btc','eth']].rolling(50).mean()).astype(float)*0.25; tt=(b-b.shift(1).fillna(0)).abs().sum(axis=1); r0=(b.shift(1)*R[['btc','eth']]).sum(axis=1)-tt.shift(1).fillna(0)*c
E['be']=pd.DataFrame(False,index=days,columns=cols); E['be'][['btc','eth']]=True
rb,_=fixed(D[20],'be',2); r10,_=fixed(D[20],'v10',10); r20,_=fixed(D[20],'v20',20); 
sd=lambda x:x['2018':].std(); 
for nm,x in (('c_now',r0),('c_be20',rb),('c_v10',r10),('c_v20',r20)): y=x*sd(r0)/sd(x); dump(nm,y); show(nm+' scaled to the same swings',y)
print(pd.DataFrame({'now':r0,'be20':rb,'v10':r10,'v20':r20})['2018':].corr().round(2))

import sys,random,datetime as dt,numpy as np,pandas as pd,itertools
sys.path.insert(0,'/root/claude-science-work/claude-042486f3/.cache'); from audit_lib2 import *
O=pd.read_csv('/home/claude/pack/data/dip_orders.csv'); O['u']=3*O.atr_pct/(1-O.atr_pct/100); O['R']=(O.result_pct_before_costs-.3)/O.u
O['y']=O.date.str[:4].astype(int); need=O.list.map(lambda l:4 if l in('kr5','tw5','th3') else 1.5); ok=np.array([l in lists_for(y) for l,y in zip(O.list,O.y)]); E=O[(O.selloff_ratio>=need)&ok&(O.list!='in2021')&(O.filled==1)]
for a,b in((2003,2026),(2018,2026)):
    x=E[E.y.between(a,b)]; m=x.R.mean(); g=x.groupby('y').R.agg(['sum','size']); se=np.sqrt(((g['sum']-m*g['size'])**2).sum())/len(x)*np.sqrt(len(g)/(len(g)-1)); print('1.2 grouped by year',a,b,round(m,3),'t',round(m/se,1),'years up',(x.groupby('y').R.mean()>0).sum(),'of',len(g))
D,Tr,_=xrun(); print('2.8 taken trades at the +25% cap',(Tr.result>=24.99).sum(),'of',len(Tr))
# 6.5 price limits
S3=E[E.list.isin(['tw5','kr5','th3'])]; st=S3[S3.result_pct_before_costs<=-.9*S3.u]; print('6.5 stops in TW/KR/TH, eligible',st.groupby('list').size().to_dict(),'| closed on day one (Taiwan, since mid-2015):',((st.list=='tw5')&(st.date>'2015-06-05')&(st.days_until_closed<=1)).sum())
tk=Tr[Tr.list.isin(['tw5','kr5','th3'])]; print('   taken',len(tk),'stops',(tk.result<=-.9*3*tk.atr/(1-tk.atr/100)).sum())
def sr(n=40,**kw):
    g=[];w=[]
    for i in range(n):
        r=random.Random(1000+i); d,_,_=xrun(choose=lambda c,date:[o for o in c if r.random()>.2],**kw); g.append(cagr(d.E.values)); w.append(mdd(d.E.values))
    return f'{100*np.mean(g):.0f}% drop {100*np.mean(w):.0f}%'
print('   base',sr(),'| every such stop one more limit day worse (10% TW, 30% KR TH)',sr(res=lambda o:o['result']-({'tw5':10,'kr5':30,'th3':30}.get(o['list'],0) if o['result']<=-.9*3*o['atr']/(1-o['atr']/100) else 0)))
# 6.3 order caps as the account grows
import os; os.chdir('/home/claude/research'); sys.path.insert(0,'/home/claude/research'); from feat import table
F=pd.concat([table(['feat_a.txt']),table(['feat_b.txt'],cache='feat_oos.pkl')]); TO={(a,b,c.toordinal()):t for a,b,c,t in zip(F.set,F.sym,F.date,F.to)}
MINT={'za1':1,'th3':3,'uk2021':1.29,'kr5':5,'tw5':5}
src=open('/root/claude-science-work/claude-042486f3/.cache/audit_lib2.py').read().replace('size=f/(3*o["atr"]/(1-o["atr"]/100)/100)','size=f/(3*o["atr"]/(1-o["atr"]/100)/100); k_=min(1,CAP*TURN(o,d)*1e6/(size*E*98418)); size*=k_').replace('risk=f*E,','risk=f*k_*E,')
ns={}; exec(compile(src,'cap','exec'),ns); known=[0,0]
def years(cap,mult):
    def T(o,d):
        t=TO.get((o['list'],o['symbol'],d)); return t if t else MINT.get(o['list'],10)*mult
    ns['CAP']=cap; ns['TURN']=T; out=[]; t1=[]
    for y in range(2018,2025):
        for m in(1,4,7,10):
            s=dt.date(y,m,1); d,_,_=ns['xrun'](s.isoformat(),dt.date(min(y+5,2026),12 if y+5>=2026 else m,20).isoformat()); e=d.E.values; out.append(e[364]); h=np.flatnonzero(e>=1e6/98418); t1.append(h[0]/365.25 if len(h) else 9)
    return f'12 months from $98K: middle {100*(np.median(out)-1):.0f}%, average {100*(np.exp(np.mean(np.log(out)))-1):.0f}% | years to $1M {np.median(t1):.1f}'
for cap,mult,n in((9,1,'no cap'),(.05,1,'5% of a day, others at the minimum turnover'),(.01,5,'1%, others at 5x the minimum'),(.01,1,'1%, others at the minimum')): print('6.3',n,'|',years(cap,mult))
# 5.1 bounds
exec(open('/dev/null').read())

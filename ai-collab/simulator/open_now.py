"""Tonight's real open positions (from data.json) hit with every day and every five-day stretch since 2002, together."""
import json,sys,os,statistics as st
from plan_sim import *
import whole_risk as W
F=sys.argv[1]; D=json.load(open(F)); E=[z for z in D['live_test']['days'] if z['equity']][-1]['equity']
C={'ZT':('US2',2000),'MTN':('US10',100),'M6E':('EUR',12500),'MJY':('JPY',1250000),'M6A':('AUD',10000),'6M':('MXP',500000),'1OZ':('GOLD',1),'MHG':('COPPER',2500),'MZC':('CORN',5)}
P=[]
for t in D['trades']:
    if t['status']!='Filled': continue
    k=next((c for c in C if t['symbol'].startswith(c)),None)
    if not k: print('not covered:',t['symbol']); continue
    m,mult=C[k]; s=-1 if t.get('side')=='short' else 1; P.append((t['symbol'],m,s*t['shares']*mult*t['fill'],t['risk']))
print('account',E,'| all stops hit:',round(sum(p[3] for p in P)),f'({sum(p[3] for p in P)/E:.1%})','| size of all positions',round(sum(abs(p[2]) for p in P)), f'({sum(abs(p[2]) for p in P)/E:.1f}x the account)')
def loss(mv,stops): 
    o={}
    for s,m,v,r in P: x=v*(mv.get(m) or 0); o[s]=max(x,-r) if stops else x
    return o
days=[d for d in W.JD if d>=day('2002-02-01')]
for n in(1,5):
    A=[]
    for i in range(len(days)-n+1):
        mv={}
        for m in {p[1] for p in P}:
            v=1
            for d in days[i:i+n]: v*=1+(W.JOINT[d][m] or 0)
            mv[m]=v-1
        A.append((sum(loss(mv,True).values()),sum(loss(mv,False).values()),i,mv))
    a=sorted(A); L=len(a); w=a[0]
    print(f'{n} day(s): 1 in 20 {a[L//20][0]/E:.1%}, 1 in 100 {a[L//100][0]/E:.1%}, worst {w[0]/E:.1%} ({dt.date.fromordinal(days[w[2]])}); with no stops at all worst {min(x[1] for x in A)/E:.1%}')
    print('   worst one by position:',{k:round(v) for k,v in loss(w[3],True).items()})

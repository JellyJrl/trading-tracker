# Does the month-end part survive being traded at the evening check (4 pm New York = 21:00 UK) and not at the official closes it was tested on? July 2020 to Dec 2026
import warnings; warnings.filterwarnings('ignore')
import numpy as np, pandas as pd, tvfut
b0=pd.Timestamp('2001-01-01'); N={}
for line in open('ny16.txt'):
    line=line.rstrip('\n')
    if '!|' not in line: continue
    s,st,txt=line.split('|',2); h,rest=txt.split(',',1); tk,p=map(float,h.split(':')); d=int(st); D=[d]; P=[p]
    for t in rest.split(','):
        if not t: continue
        if t[0]=='+': g,t=t[1:].split(':'); d+=int(g)
        else: d+=1
        p+=int(t)*tk; D.append(d); P.append(p)
    N[s]=pd.Series(P,index=b0+pd.to_timedelta(np.array(D)-1,'D'))
F=tvfut.load()
def day(k): d,P,t=F[k]; s=pd.Series(P,index=b0+pd.to_timedelta(d,'D')); s=s[~s.index.duplicated(keep='last')]; return s[s.index.dayofweek<5]
S={k:day(k) for k in N}; cal=S['CME_MINI:ES1!'].index; cal=cal[cal<='2026-12-23']; full=pd.DataFrame({k:S[k].reindex(cal).ffill(limit=3) for k in S})
P4=pd.DataFrame({k:N[k].reindex(cal) for k in N}); print('days with a 4 pm price',P4.notna().sum().to_dict(),'of',int((cal>=P4.first_valid_index()).sum())); print('weekdays',N['CBOT:ZN1!'].index.dayofweek.value_counts().to_dict())
gapd=(P4-full).loc['2020-07-02':]; print('4 pm price minus official close, typical size in swings:',{k:round((gapd[k]/full[k].diff().ewm(span=60).std()).abs().median(),3) for k in N}); print('and on average',{k:round((gapd[k]/full[k].diff().ewm(span=60).std()).mean(),3) for k in N})
ym=pd.Series(cal.year*12+cal.month,index=cal); m=ym.values; left=ym.groupby(ym).cumcount(ascending=False).values.copy(); left[m==m[-1]]+=6
def run(P,sigP=None,stop=None):
    Q=P.ffill(); sg=(sigP if sigP is not None else P).ffill(); R=sg.pct_change(); sd=R.ewm(span=60,min_periods=40).std(); z=(R/sd.shift(1)).clip(-8,8); g=(z['CME_MINI:ES1!']-z['CBOT:ZN1!']).groupby(ym).cumsum().values; out={k:np.zeros(len(cal)) for k in Q}; pos={k:0 for k in Q}; ent={}; cost={'CME_MINI:ES1!':.005,'CBOT:ZN1!':.0225,'CBOT:ZB1!':.015}
    ok=P.notna().values.all(axis=1)
    for i in range(60,len(cal)-1):
        for k in Q:
            w=(-int(np.sign(g[i])) if left[i+1]<5 and m[i+1]==m[i] and abs(g[i])>=1 else 0) if 'ES' in k else (1 if left[i+1]<5 else 0)
            if w!=pos[k] and ok[i]: out[k][i]-=cost[k]*abs(w-pos[k]); pos[k]=w; ent[k]=(Q[k].iat[i],sd[k].iat[i])
            if pos[k]: e,s=ent[k]; out[k][i+1]+=pos[k]*(Q[k].iat[i+1]-Q[k].iat[i])/e/s
    x=pd.DataFrame(out,index=cal); return (x['CBOT:ZN1!']+x['CBOT:ZB1!'])/2,x['CME_MINI:ES1!']
def sh(x):
    o=[]
    for a,b in (('2020-08','2023-06'),('2023-07','2026-12'),('2020-08','2026-12')): y=x[a:b]; mo=y.groupby([y.index.year,y.index.month]).sum(); n=len(mo); o.append(f"{mo.mean()*12:+5.1f} Sh{mo.mean()/mo.std()*np.sqrt(12):+.2f}")
    return ' | '.join(o)
P4f=P4.where(P4.notna(),np.nan); pre=full[full.index<P4.first_valid_index()]; join4=pd.concat([pre+(P4.loc[P4.first_valid_index()]-full.loc[P4.first_valid_index()]),P4.loc[P4.first_valid_index():]])
print('swings a year, Sharpe: Aug 2020 to June 2023 | July 2023 to Dec 2026 | all')
b,s=run(full); print('official closes      bonds',sh(b),'  S&P',sh(s),'  both',sh(b+s)); B0,S0=b,s
b,s=run(join4); print('4 pm New York prices bonds',sh(b),'  S&P',sh(s),'  both',sh(b+s)); mo=lambda x:x['2020-08':].groupby([x['2020-08':].index.year,x['2020-08':].index.month]).sum(); print('same months: correlation bonds',round(mo(b).corr(mo(B0)),2),'S&P',round(mo(s).corr(mo(S0)),2))
t=pd.DataFrame({'b_close':mo(B0),'b_4pm':mo(b),'s_close':mo(S0),'s_4pm':mo(s)}).round(1); print(t.tail(30).T.to_string())
# last day of the month: how far bonds move between the official close (3 pm) and 4 pm
z4=((P4-full)/full.diff().ewm(span=60).std().shift(1)); L=left==0; f=z4[L].loc['2020-07':]; nl=z4[~L].loc['2020-07':]
for k in N: print(k,'official close to 4 pm on the last day: average',round(f[k].mean(),3),'t',round(f[k].mean()/f[k].std()*np.sqrt(f[k].count()),1),'| other days',round(nl[k].mean(),3),'| entry evening',round(z4[left==5][k].loc['2020-07':].mean(),3))
import json
z0=pd.Timestamp('1990-01-01')
for nm,x in (('b_4pm',b),('s_4pm',s),('b_day',B0),('s_day',S0)): json.dump({int((i-z0).days):round(float(v),5) for i,v in x['2020-08':].items() if v!=0},open(f'leg_m_{nm}.json','w'))

# Builds the shared data files from Claude's working files. Moves are in "usual days" of each market, not prices.
import os,sys,json,gzip,csv,subprocess,datetime as dt,warnings; warnings.filterwarnings('ignore')
os.chdir('/home/claude/research'); sys.path.insert(0,'/home/claude/research'); OUT='/home/claude/newsim/data/'
import numpy as np,pandas as pd,ohlc
from tvbook import PT,use
use(PT); B=json.load(open('basket16.json')); co=B['cols']; ls=np.array(B['last_sd']); z=dt.date(1990,1,1); X=PT[co]; mid=(X.rolling(200).max()+X.rolling(200).min())/2; X_=ohlc.load()
HL={'SP500':'CME_MINI:ES1!','NASDAQ':'CME_MINI:NQ1!','NIKKEI':'CME:NKD1!','US2':'CBOT:ZT1!','US10':'CBOT:ZN1!','US30':'CBOT:ZB1!'}
hl={}
for k,s in HL.items():
    a=X_[s]; r=a.c.pct_change(); v=r.abs().rolling(60,min_periods=20).mean().shift(1); p=a.c.shift(1); u=1/v
    hl[k]=pd.DataFrame({'o':(a.o/p-1)*u,'h':(a.h/p-1)*u,'l':(a.l/p-1)*u,'c':r*u})
D=pd.DataFrame([np.array(x[4])/np.where(np.array(x[3])>0,x[3],np.nan) for x in B['days']],index=[pd.Timestamp(z+dt.timedelta(x[0])) for x in B['days']],columns=co); scale={}
for k in hl:
    y=pd.concat([D[k],hl[k].c],axis=1,keys=['a','b']).dropna(); y=y[y.b.abs()>1e-9]; scale[k]=y.a.std()/y.b.std(); print(k,'matches the futures closes: correlation',round(y.a.corr(y.b),3),'scale',round(scale[k],3))
W=gzip.open(OUT+'basket.csv.gz','wt',newline=''); w=csv.writer(W); w.writerow(['date','market','signal','usual_day','move','above_exit','weight','spread','open_vs_close','high_vs_close','low_vs_close'])
for d,pv,s,S,dp,wt in B['days']:
    day=z+dt.timedelta(d); t=pd.Timestamp(day); 
    for i,k in enumerate(co):
        c=X.at[t,k] if t in X.index else np.nan; m=mid.at[t,k] if t in X.index else np.nan; e=['','','']
        if k in hl and t in hl[k].index and hl[k].loc[t].notna().all():
            # high, low and open against the close, turned into usual days with each market's own average ratio
            q=hl[k].loc[t]; g=scale[k]*S[i]/ls[i]; e=[(q.o-q.c)*g,(q.h-q.c)*g,(q.l-q.c)*g]
        f=lambda x,n=5:'' if not np.isfinite(x) else repr(round(float(x),n))
        if s[i]==0 and dp[i]==0 and not S[i]: continue
        w.writerow([day,k,s[i],f(S[i]/ls[i]),f(dp[i]/ls[i]),f((c-m)/ls[i],4),wt[i],pv]+[f(x,6) if x!='' else '' for x in e])
W.close()
json.dump({k:{'usd_per_usual_day':round(B['mult'][i]*ls[i],4),'step':.02 if k in('SP500','NASDAQ','NIKKEI') else 1} for i,k in enumerate(co)},open(OUT+'markets.json','w'),indent=1)

# dips: the plan's six countries, filled or not. coins and gold; month end; margin
o=pd.read_csv('/home/claude/pack/data/dip_orders.csv'); o=o[o.list!='in2021']; o.to_csv(OUT+'dips.csv.gz',index=False,compression='gzip')
g={'BITSTAMP:BTCUSD/50/10/0':'btc','BITSTAMP:ETHUSD/50/10/0':'eth','BITSTAMP:XRPUSD/50/10/0':'xrp','TVC:GOLD/200/5/0':'gold'}
rows=[]
for l in open('/home/claude/trading-tracker/research/plan_legs.txt'):
    i=l.index(' ',4); k=l[4:i]; d=0
    if k not in g: continue
    for t in l[i+1:].strip().split(';'):
        if t: a,b=t.split(':'); d+=int(a); rows.append((z+dt.timedelta(d),g[k],float(b[:-1])/1e4,b[-1]))
pd.DataFrame(rows,columns=['date','what','result','state']).sort_values(['date','what']).to_csv(OUT+'coins_gold.csv.gz',index=False,compression='gzip')
j=lambda n:{int(k):v for k,v in json.load(open(n)).items()}
S5,ZN,ZB,WI,M=j('leg_m_s451.json'),j('leg_m_zn4.json'),j('leg_m_zb4.json'),j('leg_m_win.json'),j('/home/claude/trading-tracker/research/basket_margin15.json')
pd.DataFrame([(z+dt.timedelta(d),int(d in WI),S5.get(d,0),ZN.get(d,0),ZB.get(d,0),M.get(d)) for d in sorted(set(S5)|set(ZN)|set(ZB)|set(WI)|set(M)) if d>=4700],columns=['date','window','sp500','bond10','bond30','basket_margin']).to_csv(OUT+'month_end.csv',index=False)

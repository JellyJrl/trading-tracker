import pandas as pd, numpy as np
B='pst/data/futures/adjusted_prices_csv/'
def load(i):
    d=pd.read_csv(B+i+'.csv'); d['t']=pd.to_datetime(d.iloc[:,0]); s=d.groupby(d['t'].dt.normalize())[d.columns[1]].last(); return s[s.index.dayofweek<5]
v=load('VIX'); print('VIX futures',v.index[0].date(),v.index[-1].date(),v.iloc[[0,-1]].values)
dv=v.diff(); sd=dv.ewm(span=35,min_periods=20).std(); 
# exposure in vol units, short only
def st(r,nm):
    o=[]
    for a,b in (('2007-01-01','2024-03-28'),('2007-01-01','2012-12-31'),('2013-01-01','2017-12-31'),('2018-01-01','2024-03-28')):
        x=r[(r.index>=a)&(r.index<=b)]; e=(1+x).cumprod(); o.append(f"{100*(e.iloc[-1]**(256/len(x))-1):4.0f}% dd{100*(1-e/e.cummax()).max():3.0f} Sh{x.mean()/x.std()*16:5.2f} worst day {100*x.min():.0f}%")
    print(f'{nm:38s}',' | '.join(o))
for nm,sig in (('always short',pd.Series(1.0,index=v.index)),('short below 20-day average',(v<v.rolling(20).mean()).astype(float)),('short below 50-day average',(v<v.rolling(50).mean()).astype(float)),('short below 100-day average',(v<v.rolling(100).mean()).astype(float)),('short, 5-day avg below 20-day avg',(v.rolling(5).mean()<v.rolling(20).mean()).astype(float))):
    p=-sig*0.01/sd  # 1% of the account a day, 16% a year
    st((p.shift(1)*dv-(p-p.shift(1)).abs().shift(1)*0.05).fillna(0),nm)

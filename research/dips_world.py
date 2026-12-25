# Reads the "dips any list" export and measures the plan's dips per country
import sys,math,collections,json
import numpy as np, datetime as dt
FXR={'South Korea':{2012:1126,2013:1095,2014:1053,2015:1131,2016:1160,2017:1130,2018:1100,2019:1165,2020:1180,2021:1144,2022:1292,2023:1305,2024:1364,2025:1420,2026:1440},
 'Taiwan':{y:30.5 for y in range(2012,2027)},'Brazil':{2012:1.95,2013:2.16,2014:2.35,2015:3.33,2016:3.49,2017:3.19,2018:3.65,2019:3.94,2020:5.15,2021:5.39,2022:5.16,2023:5.0,2024:5.39,2025:5.6,2026:5.4},
 'Turkey':{2012:1.8,2013:1.9,2014:2.19,2015:2.72,2016:3.02,2017:3.65,2018:4.83,2019:5.67,2020:7.0,2021:8.9,2022:16.6,2023:23.8,2024:32.8,2025:39.5,2026:45},
 'Thailand':{y:33 for y in range(2012,2027)},'Israel':{y:360 for y in range(2012,2027)},'Indonesia':{2012:9400,2013:10450,2014:11870,2015:13390,2016:13300,2017:13380,2018:14240,2019:14150,2020:14580,2021:14300,2022:14850,2023:15230,2024:15850,2025:16450,2026:16700},
 'Saudi Arabia':{y:3.75 for y in range(2012,2027)},'South Africa':{y:100*v for y,v in {2012:8.2,2013:9.6,2014:10.8,2015:12.8,2016:14.7,2017:13.3,2018:13.2,2019:14.4,2020:16.5,2021:14.8,2022:16.4,2023:18.4,2024:18.3,2025:17.8,2026:17}.items()},
 'Hong Kong':{y:7.8 for y in range(2012,2027)},'China SS':{y:6.8 for y in range(2012,2027)},'China SZ':{y:6.8 for y in range(2012,2027)},'India':{2012:53,2013:58,2014:61,2015:64,2016:67,2017:65,2018:68,2019:70,2020:74,2021:74,2022:79,2023:83,2024:84,2025:87,2026:90}}
B=dt.date(2003,1,1)
def load(path,country):
    """list of (symbol, day since 2003, ATR %, 6-month gain %, turnover in $M a day, result % or None, days held)"""
    O=[]; info={}
    for line in open(path):
        line=line.rstrip('\n')
        if not line: continue
        s,nb,txt=line.split('|',2); info[s]=None if nb=='none' else int(nb); d=0
        for t in txt.split(';'):
            if not t: continue
            f=t.split(':'); d+=int(f[0]); y=(B+dt.timedelta(d)).year; to=10**(int(f[3])/10)/FXR[country].get(y,FXR[country][2026])/1e6
            O.append((s,d,int(f[1])/10,int(f[2]),to,int(f[4])/100 if len(f)>5 else None,int(f[5]) if len(f)>5 else 0))
    return O,info
def busy(O):
    """how busy each day is against the median of the past 250 weekdays, counted on all setups in O"""
    c=collections.Counter(o[1] for o in O); lo=min(c); hi=max(c); cal=[d for d in range(lo,hi+1) if (B+dt.timedelta(d)).weekday()<5]; arr=[c.get(d,0) for d in cal]; tb={}
    for i,d in enumerate(cal):
        if i<60: tb[d]=0; continue
        w=sorted(arr[max(0,i-250):i]); tb[d]=c.get(d,0)/max(1,w[len(w)//2])
    return tb
def line(X):
    if len(X)<20: return f'{len(X):5d} trades'
    r=np.array([min(x[5],25) for x in X])-0.3; ap=np.array([x[2] for x in X]); R=r/(3*ap/(1-ap/100)); return f'{len(X):5d} trades {100*(r>0).mean():3.0f}% wins {r.mean():+5.2f}% each ({r.mean()/r.std()*math.sqrt(len(r)):+4.1f}) {R.mean():+.3f}R'
if __name__=='__main__':
    country,path=sys.argv[1],sys.argv[2]; mins=[float(x) for x in sys.argv[3].split(',')] if len(sys.argv)>3 else [1,3,10]
    O,info=load(path,country); known=[s for s,n in info.items() if n is not None]; print(f'== {country}: {len(info)} companies, TradingView knows {len(known)}, {len(O)} setups')
    for m in mins:
        U=[o for o in O if o[4]>=m]
        if len(U)<50: print(f'  turnover >= ${m}M: only {len(U)}'); continue
        tb=busy(U); print(f'  turnover >= ${m}M a day: {len(set(o[0] for o in U))} companies')
        for a,b in ((2013,2017),(2018,2020),(2021,2023),(2024,2026)):
            p=[o for o in U if a<=(B+dt.timedelta(o[1])).year<=b and o[3]>=20]; f=[o for o in p if o[5] is not None]; print(f'    {a}-{str(b)[2:]}  busy days: {line([o for o in f if tb.get(o[1],0)>=1.5])}  | other days: {line([o for o in f if tb.get(o[1],0)<1.5])}')

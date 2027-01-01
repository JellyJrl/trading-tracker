"""Extra, thought of after the result: where does the plan's gain from the ranking come from?  python3 oldlists.py <simulator/data/dips.csv.gz> <folder>"""
import sys,os,numpy as np,pandas as pd; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','vanished')); import engine, ranking as rk
o=pd.read_csv(sys.argv[1]); o['date']=pd.to_datetime(o.date); o=o.rename(columns={'atr_pct':'ap','six_month_gain_pct':'mom','result_pct_before_costs':'res','selloff_ratio':'busy'}); o['fill']=o.filled.astype(float); o['grp']=o.list.str[:2]
need={'kr':4,'tw':4,'th':4}; o=o[(o.mom>=20)&(o.busy>=o.grp.map(need).fillna(1.5))]; print(o.groupby('list').date.agg(['min','max','size']).to_string())
us=[('us2003','2003','2008'),('us2009','2009','2014'),('us2015','2015','2020'),('us2021','2021','2026')]; uk=[('uk2015','2015','2020'),('uk2021','2021','2026')]
def prep(x): x=x.copy(); x['R']=np.where(x.fill>0,engine.netR(x),0.0); g=x.groupby('date'); x['n']=g.symbol.transform('size'); x['up']=g.mom.rank(ascending=False,method='first'); x['dn']=g.mom.rank(method='first'); x['month']=x.date.dt.year*12+x.date.dt.month; return x
def part(L): return pd.concat([o[(o.list==l)&(o.date>=a)&(o.date<=f'{b}-12-31')] for l,a,b in L])
A={}
for n,L in (('US, all four lists',us),('US 2003-08',us[:1]),('US 2009-14',us[1:2]),('US 2015-20',us[2:3]),('US 2021-26',us[3:]),('UK',uk),('South Korea, old list',[('kr5','2013','2026')]),('Taiwan, old list',[('tw5','2013','2026')]),('Thailand',[('th3','2013','2026')]),('South Africa',[('za1','2013','2026')])):
    x=prep(part(L)); x=x[x.n>5]
    if (x.fill>0).sum()>40: rk.line(n,x); A[n]=x

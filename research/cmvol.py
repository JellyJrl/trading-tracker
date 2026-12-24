import glob,os,pandas as pd,numpy as np
V={}
for f in glob.glob('coinmetrics/csv/*.csv'):
    s=os.path.basename(f)[:-4]; h=open(f).readline().strip().split(',')
    if 'volume_reported_spot_usd_1d' not in h: continue
    d=pd.read_csv(f,usecols=['time','volume_reported_spot_usd_1d'],parse_dates=['time'],index_col='time').iloc[:,0].dropna()
    if len(d)>30: V[s]=d
V=pd.DataFrame(V).sort_index(); V.to_pickle('cm_vol_all.pkl'); print(V.shape,V.index[0].date(),V.index[-1].date())
m=V.rolling(30,min_periods=15).median()
for d in ('2018-01-05','2019-01-05','2020-01-05','2021-01-05','2022-01-05','2022-07-05','2023-01-05','2024-01-05','2025-01-05','2026-01-05','2026-05-20'):
    x=m.loc[d].dropna().sort_values(ascending=False); print(d,len(x),' '.join(x.index[:34]))

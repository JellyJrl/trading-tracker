import glob, os, numpy as np, pandas as pd, re, time
t0=time.time()
P={};V={};C={}
for f in glob.glob('coinmetrics/csv/*.csv'):
    s=os.path.basename(f)[:-4]
    h=open(f).readline().strip().split(',')
    use=['time']+[c for c in ('PriceUSD','ReferenceRateUSD','volume_reported_spot_usd_1d','CapMrktCurUSD','CapMrktEstUSD') if c in h]
    if not any(c in h for c in ('PriceUSD','ReferenceRateUSD')): continue
    d=pd.read_csv(f,usecols=use,parse_dates=['time'],index_col='time')
    p=None
    if 'ReferenceRateUSD' in d: p=d['ReferenceRateUSD']
    if 'PriceUSD' in d: p=d['PriceUSD'] if p is None else p.combine_first(d['PriceUSD'])
    if p.notna().sum()<60: continue
    P[s]=p
    if 'volume_reported_spot_usd_1d' in d: V[s]=d['volume_reported_spot_usd_1d']
    c=None
    if 'CapMrktCurUSD' in d: c=d['CapMrktCurUSD']
    if 'CapMrktEstUSD' in d: c=d['CapMrktEstUSD'] if c is None else c.combine_first(d['CapMrktEstUSD'])
    if c is not None: C[s]=c
P=pd.DataFrame(P).sort_index(); V=pd.DataFrame(V).reindex(P.index); C=pd.DataFrame(C).reindex(P.index)
P=P[P.index>='2014-01-01']; V=V.loc[P.index]; C=C.loc[P.index]
P.to_pickle('coins_P.pkl'); V.to_pickle('coins_V.pkl'); C.to_pickle('coins_C.pkl')
print(P.shape,V.shape,C.shape,round(time.time()-t0,1),'s')
for y in range(2015,2027):
    d=pd.Timestamp(f'{y}-01-02')
    print(y,'prices',P.loc[d].notna().sum(),'vol',V.loc[d].notna().sum(),'cap',C.loc[d].notna().sum())

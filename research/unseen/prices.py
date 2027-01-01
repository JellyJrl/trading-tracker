"""Joined-up prices for South Korea and Taiwan from the two archives named in PLAN.md.
python3 -I prices.py kr <marcap folder> <out.npz>   |   python3 -I prices.py tw <taiwan-market-history folder> <out.npz>   |   twchart = Taiwan with cash dividends left in, like a TradingView chart
Saves days x companies: O H L C (in step with the last price), V (turnover in dollars), M (market that day), LIM (1 = closed at its lowest price allowed), dates, codes."""
import sys,glob,warnings,numpy as np,pandas as pd
warnings.filterwarnings('ignore')
KRW={2001:1291,2002:1251,2003:1192,2004:1145,2005:1024,2006:955,2007:929,2008:1100,2009:1276,2010:1156,2011:1108,2012:1126,2013:1095,2014:1053,2015:1131,2016:1160,2017:1130,2018:1100,2019:1165,2020:1180,2021:1144,2022:1292,2023:1305,2024:1364,2025:1420,2026:1440}
def korea(src):
    d=pd.concat([pd.read_parquet(f'{src}/data/marcap-{y}.parquet',columns=['Code','Date','Open','High','Low','Close','Changes','Volume','Amount','Market']) for y in range(2001,2027)],ignore_index=True)
    d=d[d.Market!='KONEX'].drop_duplicates(['Code','Date']).sort_values(['Code','Date'],ignore_index=True); d.columns=['code','date','O','H','L','C','chg','vol','V','m']
    d=d[d.C>0].reset_index(drop=True); d['pc']=d.groupby('code').C.shift(1); ref=d.C-d.chg; d['ref']=np.where(ref>0,ref,d.pc); d['ref']=d.ref.where(d.pc.notna(),d.ref)
    d['f']=np.where(d.pc.notna(),d.ref/d.pc,1.0); d['ok']=(d.O>0)&(d.vol>0); d['V']/=d.date.dt.year.map(KRW); d['m']=np.where(d.m=='KOSPI',1,2)
    lim=np.where(d.date>='2015-06-15',.30,np.where((d.date<'2005-03-28')&(d.m==2),.12,.15)); d['lim']=(d.C<=d.L)&(d.C/d.ref-1<=-(lim-.01)); return d
def taiwan(src,chart=False):
    R=[]
    for k,m in ((1,'twse'),(2,'tpex')):
        for f in sorted(glob.glob(f'{src}/data/{m}/*/*.csv.gz')):
            x=pd.read_csv(f,dtype=str,usecols=lambda c:c not in('name','trades')); x['date']=f[-15:-7]; x['m']=k; R.append(x)
    d=pd.concat(R,ignore_index=True); d=d[d.code.str.fullmatch('[1-9][0-9]{3}')]; d['date']=pd.to_datetime(d.date)
    for c in ('open','high','low','close','volume','value','change','next_ref'): d[c]=pd.to_numeric(d[c].str.replace(',',''),errors='coerce')
    e=pd.concat([pd.read_csv(f,dtype=str) for f in glob.glob(f'{src}/data/twse-exright/*/*.csv.gz')]); e['date']=pd.to_datetime(e.date); e['rp']=pd.to_numeric(e.ref_price.str.replace(',',''),errors='coerce'); e['ppc']=pd.to_numeric(e.prev_close.str.replace(',',''),errors='coerce')
    d=d.merge(e.drop_duplicates(['date','code'])[['date','code','rp','ppc','type']],how='left',on=['date','code']).sort_values(['code','date','m'],ignore_index=True).drop_duplicates(['code','date'],keep='last').reset_index(drop=True)
    g=d.groupby('code'); d['pc']=g.close.transform(lambda s:s.ffill().shift(1)); d['pn']=g.next_ref.shift(1); d['ref']=d.close-d.change
    days=np.sort(d.date.unique()); pos=pd.Series(np.arange(len(days)),index=days); d['t']=d.date.map(pos).values; tr=d.t.where(d.close.notna()); d['lt']=tr.groupby(d.code).transform(lambda s:s.ffill().shift(1)); away=d.t-d['lt']
    # days after a trading Saturday that the archive does not have: the whole market's reference differs from the last close
    liq=d[(d.flag!='X')&(d.value>1e7)&d.pc.notna()]; sat=((liq.ref/liq.pc-1).abs()>.001).groupby(liq.date).mean(); sat=set(sat.index[sat>.4]); print('after a missing Saturday:',sorted(str(x)[:10] for x in sat))
    f=np.ones(len(d)); X=(d.flag=='X').values; pc=d.pc.values
    a=X&d.rp.notna().values; f[a]=(d.rp/d.ppc).values[a]                                             # TWSE dividends and rights: official reference
    if chart: f[a&(d.type=='息').values]=1.0
    b=X&~a&(d.m==2).values&d.pn.notna().values&(abs(d.pn/d.pc-1)>.0005).values&(away==1).values; f[b]=(d.pn/d.pc).values[b]       # TPEX: reference given the evening before
    if chart: f[b&(d.pn/d.pc>.93).values]=1.0                                                        # the archive does not say which kind it is; small ones are nearly always cash
    c=~X&~d.date.isin(sat).values&((d.ref/d.pc-1).abs()>.02).values; f[c]=(d.ref/d.pc).values[c]     # back from a halt with a new reference
    j=X&~a&~b&((d.close/d.pc-1).abs()>.105).values|(X&~a&~b&(away>=3).values&((d.open/d.pc-1).abs()>.03).values); f[j]=(d.open/d.pc).values[j]   # capital cut or split without a printed reference: first price
    f=np.where(np.isfinite(f)&(f>0),f,1.0); print('adjusted days: dividend table',a.sum(),'TPEX reference',b.sum(),'after a halt',c.sum(),'first price',j.sum())
    d['f']=f; d['ok']=d.close.notna()&(d.volume>0); lim=np.where(d.date>='2015-06-01',.10,.07); d['lim']=(d.close<=d.low)&(d.close/(d.pc*d.f)-1<=-(lim-.008)); d['V']=d.value/30.5
    return d.rename(columns={'open':'O','high':'H','low':'L','close':'C'})
if __name__=='__main__':
    which,src,out=sys.argv[1:4]; d=korea(src) if which=='kr' else taiwan(src,which=='twchart')
    F=d.groupby('code').f.cumprod().values; D=np.sort(d.date.unique()); S=np.sort(d.code.unique()); i=np.searchsorted(D,d.date.values); j=np.searchsorted(S,d.code.values); ok=d.ok.values
    P={k:np.full((len(D),len(S)),np.nan) for k in 'OHLCV'}
    for k in 'OHLC': P[k][i[ok],j[ok]]=(d[k].values/F)[ok]
    P['V'][i[ok],j[ok]]=d.V.values[ok]; M=np.zeros((len(D),len(S)),np.int8); M[i,j]=d.m.values; LIM=np.zeros((len(D),len(S)),bool); LIM[i[ok],j[ok]]=d.lim.values[ok]
    bad=(P['H']<np.maximum(P['O'],P['C'])*.999)|(P['L']>np.minimum(P['O'],P['C'])*1.001); print('rows with an impossible high or low',int(bad.sum())); P['H']=np.fmax(P['H'],np.fmax(P['O'],P['C'])); P['L']=np.fmin(P['L'],np.fmin(P['O'],P['C']))
    r=P['C'][1:]/P['C'][:-1]-1; print(which,len(D),'days',len(S),'companies; one-day moves over 31%:',int((abs(r)>.31).sum()),'over 11%:',int((abs(r)>.11).sum()))
    np.savez(out,M=M,LIM=LIM,D=D.astype('datetime64[D]'),S=S.astype(str),**P)

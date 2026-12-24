import pandas as pd, numpy as np, json, re
V=pd.read_pickle('cm_vol_all.pkl'); m=V.rolling(30,min_periods=15).median()
fiat='usd krw eur jpy gbp try brl aud cad chf rub ngn uah pln czk zar mxn sgd thb idr inr vnd php ars cop kzt ron huf nok sek dkk aed sar ils hkd cny cnh twd myr nzd bidr idrt eurs eurc eurt eurcv xsgd'.split()
stab='usdt usdc busd fdusd dai pax tusd husd usdk gusd ust ustc susd frax usdd usdp lusd usde susde usds usd0 pyusd rlusd usd1 usdj usdn mim fei usdx ausd usdg usdf usdb crvusd gho usdr qc qcash zb bitcny ckusd bitusd nusd u_unitedstables usdq usdm wusd cusd eusd xusd usdy buidl usual usdtb usdz usda bsc-usd bfusd dusd rusd'.split()
def bad(s):
    b=re.sub(r'_(eth|trx|omni|avaxc|bsc|sol|base|1|2).*$','',s)
    return b in fiat or b in stab or s in fiat or s in stab or s.startswith(('w','cb','st','r','m','l','b'))and b in ('weth','wbtc','wbnb','cbbtc','cbeth','steth','reth','meth','wsteth','lseth','renbtc','hbtc','btcb','wbeth','bnsol','jitosol','msol','wsol','weeth','lbtc') or b in ('xaut','paxg','xaum','usdt','usdc') or s.endswith(('on','x')) and s in ('tslax','nvdax','spyx','aaplx','qqqx','tslaon','nvdaon') or re.search(r'(up|down|bull|bear|3l|3s)$',s) is not None and s not in ('jup','cup','ups','bull')
good=[c for c in V if not bad(c)]; mg=m[good]
L={}; U={}
for d in pd.date_range('2017-07-01','2026-05-01',freq='MS'):
    x=mg.loc[:d-pd.Timedelta(days=1)].iloc[-1].dropna().sort_values(ascending=False); L[str(d.date())]=list(x.index[:30])
    for k,c in enumerate(x.index[:30]): U[c]=min(U.get(c,99),k+1)
for d in ('2018-01-01','2019-07-01','2021-01-01','2022-01-01','2022-07-01','2023-07-01','2024-07-01','2025-07-01','2026-05-01'): print(d,' '.join(L[d][:22]))
t20=[c for c,k in U.items() if k<=20]; print(len(U),'ever in the top 30;',len(t20),'ever in the top 20'); print(' '.join(sorted(t20)))
json.dump(L,open('coin_lists.json','w'))

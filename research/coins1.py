import numpy as np, pandas as pd, itertools, sys
P=pd.read_pickle('coins_P.pkl'); V=pd.read_pickle('coins_V.pkl'); C=pd.read_pickle('coins_C.pkl')
bad=set('''busd buidl_eth crvusd_eth dai eurc_eth fdusd_eth frax_eth gusd husd lusd_eth pax paxg pyusd_eth renbtc sai sdai_eth susde_eth tusd tusd_eth tusd_trx usdc usdc_avaxc usdc_eth usdc_trx usdd_eth usde_eth usdk usdm_eth usdt usdt_avaxc usdt_eth usdt_omni usdt_trx wbtc weth xaut hbtc bnb_eth avaxp avaxx flow_native leo_eos pol_eth'''.split())
cols=[c for c in P if c not in bad]; P=P[cols]; C=C[cols]; V=V.reindex(columns=cols)
P=P[P.index>='2016-06-01']; C=C.loc[P.index]; V=V.loc[P.index]
R=P.pct_change(fill_method=None); R=R.where(R.abs()<5)
print(len(cols),'coins'); 
for y in (2018,2020,2021,2022,2024,2026): print(y, ' '.join(C.loc[f'{y}-01-02'].dropna().sort_values(ascending=False).index[:22]))
days=P.index; c=0.002
def metrics(r,a='2018-01-01',b='2026-05-24'):
    r=r[(r.index>=a)&(r.index<=b)]; e=(1+r).cumprod(); n=len(r); g=e.iloc[-1]**(365/n)-1; dd=(1-e/e.cummax()).max(); sh=r.mean()/r.std()*np.sqrt(365); return g,dd,sh
def run(N=20,rule='sma',look=50,weight='equal',top=None,rank=30,mkt=0,volT=0.0,reb=30,gross=1.0,cost=c):
    # universe: the N biggest at the start of each month, known the day before
    elig=pd.DataFrame(False,index=days,columns=cols); cur=[]
    lastm=None
    for i,d in enumerate(days):
        if d.month!=lastm:
            lastm=d.month
            if i>0:
                x=C.iloc[i-1].where(P.iloc[i-1].notna()).dropna().sort_values(ascending=False); cur=list(x.index[:N])
        elig.loc[d,cur]=True
    if rule=='sma': on=P>P.rolling(look,min_periods=look).mean()
    elif rule=='don':
        hi=P.rolling(look,min_periods=look).max(); mid=(hi+P.rolling(look,min_periods=look).min())/2
        s=pd.DataFrame(np.nan,index=days,columns=cols); s[P>=hi]=1; s[P<mid]=0; on=s.ffill().fillna(0)>0
    elif rule=='mom': on=P>P.shift(look)
    on=on&elig
    if mkt: on=on.mul((P['btc']>P['btc'].rolling(mkt).mean()).astype(int),axis=0)>0
    if top:
        m=(P/P.shift(rank)-1).where(on); on=on&(m.rank(axis=1,ascending=False)<=top)
    vol=R.rolling(30,min_periods=20).std()*np.sqrt(365)
    if weight=='equal': w=on.astype(float)/(top or N)
    elif weight=='share': w=on.astype(float).div(on.sum(axis=1).clip(lower=3),axis=0)
    else: w=(on.astype(float)*(volT/vol)).clip(upper=weight if isinstance(weight,float) else 0.5)/ (top or N)*1.0
    w=w.fillna(0)*gross
    t=(w-w.shift(1).fillna(0)).abs().sum(axis=1)
    r=(w.shift(1)*R).sum(axis=1)-t.shift(1).fillna(0)*cost
    return r,w
def show(nm,r,w=None):
    a=metrics(r); b=metrics(r,'2018-01-01','2021-12-31'); d=metrics(r,'2022-01-01'); 
    y=r[r.index>='2018-01-01'].groupby(r[r.index>='2018-01-01'].index.year).apply(lambda x:round(100*((1+x).prod()-1)))
    print(f"{nm:46s} {a[0]*100:5.0f}% dd{a[1]*100:3.0f} Sh{a[2]:.2f} | 18-21 {b[0]*100:5.0f}% Sh{b[2]:.2f} | 22-26 {d[0]*100:5.0f}% dd{d[1]*100:3.0f} Sh{d[2]:.2f} | {' '.join(map(str,y.values))}"+(f" | hold {w.gt(0).sum(axis=1).mean():.1f} turn {(w-w.shift(1)).abs().sum(axis=1).mean()*365:.0f}x" if w is not None else ''))
b=(P[['btc','eth']]>P[['btc','eth']].rolling(50).mean()).astype(float)*0.25; t=(b-b.shift(1).fillna(0)).abs().sum(axis=1); show('BTC+ETH 25% each over 50-day',(b.shift(1)*R[['btc','eth']]).sum(axis=1)-t.shift(1).fillna(0)*c,b)
for N in (10,20):
    for rule,look in (('sma',20),('sma',50),('sma',100),('don',20),('don',50),('mom',30)):
        r,w=run(N,rule,look); show(f'top{N} {rule}{look} equal 1/N',r,w)

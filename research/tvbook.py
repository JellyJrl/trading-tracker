# The 24-market trend basket on TradingView's own futures prices, 2002 to 23 Dec 2026
import numpy as np, pandas as pd, sys, json
import fut, don2, tvfut
RAW=tvfut.load()
M={'SP500':'CME_MINI:ES1!','NASDAQ':'CME_MINI:NQ1!','DOW':'CBOT_MINI:YM1!','RUSSELL':'CME_MINI:RTY1!','DAX':'EUREX:FDAX1!','EUROSTX':'EUREX:FESX1!','CAC':'EURONEXT:FCE1!','FTSE100':'ICEEUR:Z1!','NIKKEI':'CME:NKD1!','NIKKEI_OSE':'OSE:NK2251!','HANG':'HKEX:HSI1!','SPI200':'ASX24:AP1!','AEX':'EURONEXT:FTI1!','SMI':'EUREX:FSMI1!',
 'US2':'CBOT:ZT1!','US5':'CBOT:ZF1!','US10':'CBOT:ZN1!','US30':'CBOT:ZB1!','UB':'CBOT:UB1!','BUND':'EUREX:FGBL1!','BOBL':'EUREX:FGBM1!','SCHATZ':'EUREX:FGBS1!','BTP':'EUREX:FBTP1!','OAT':'EUREX:FOAT1!','GILT':'ICEEUR:R1!',
 'EUR':'CME:6E1!','GBP':'CME:6B1!','JPY':'CME:6J1!','AUD':'CME:6A1!','CAD':'CME:6C1!','CHF':'CME:6S1!','NZD':'CME:6N1!','MXP':'CME:6M1!',
 'GOLD':'COMEX:GC1!','SILVER':'COMEX:SI1!','COPPER':'COMEX:HG1!','PLAT':'NYMEX:PL1!','PALLAD':'NYMEX:PA1!',
 'CRUDE_W':'NYMEX:CL1!','BRENT':'ICEEUR:BRN1!','GAS_US':'NYMEX:NG1!','GASOLINE':'NYMEX:RB1!','HEATOIL':'NYMEX:HO1!',
 'CORN':'CBOT:ZC1!','WHEAT':'CBOT:ZW1!','SOYBEAN':'CBOT:ZS1!','SOYOIL':'CBOT:ZL1!','SOYMEAL':'CBOT:ZM1!','KCWHEAT':'CBOT:KE1!','SUGAR11':'ICEUS:SB1!','COFFEE':'ICEUS:KC1!','COCOA':'ICEUS:CC1!','COTTON':'ICEUS:CT1!','LCATTLE':'CME:LE1!','LHOGS':'CME:HE1!','FCATTLE':'CME:GF1!'}
CLS={}
for a,l in {'Equity':'SP500 NASDAQ DOW RUSSELL DAX EUROSTX CAC FTSE100 NIKKEI NIKKEI_OSE HANG SPI200 AEX SMI','Bond':'US2 US5 US10 US30 UB BUND BOBL SCHATZ BTP OAT GILT','FX':'EUR GBP JPY AUD CAD CHF NZD MXP','Metal':'GOLD SILVER COPPER PLAT PALLAD','Energy':'CRUDE_W BRENT GAS_US GASOLINE HEATOIL','Ags':'CORN WHEAT SOYBEAN SOYOIL SOYMEAL KCWHEAT SUGAR11 COFFEE COCOA COTTON LCATTLE LHOGS FCATTLE'}.items():
    for i in l.split(): CLS[i]=a
K24='SP500 NASDAQ DAX NIKKEI US2 US10 US30 BUND EUR JPY AUD CAD MXP GBP GOLD SILVER COPPER PLAT CRUDE_W GAS_US CORN WHEAT SOYBEAN SUGAR11'.split()
b0=pd.Timestamp('2001-01-01'); X={}
for i,s in M.items():
    D,p,t=RAW[s]; x=pd.Series(p,index=b0+pd.to_timedelta(D,'D')); x=x[~x.index.duplicated(keep='last')]; X[i]=x[x.index.dayofweek<5]
PT=pd.DataFrame(X).sort_index(); PT=PT[PT.index<='2026-12-23'].ffill(limit=5)
OLD=fut.P.copy()   # older file, 1995 to Mar 2024: only used before TradingView's prices start, so signals and sizes are ready in 2003
def splice(PT,OLD):
    idx=PT.index.union(OLD.index[OLD.index<PT.index[0]]); O={}
    for c in PT.columns:
        x=PT[c].reindex(idx); f=PT[c].first_valid_index(); o=c if c in OLD else {'BRENT':'BRENT-LAST','NIKKEI_OSE':'NIKKEI'}.get(c)
        if o in OLD and OLD[o].first_valid_index()<f:
            y=OLD[o].reindex(idx).ffill(limit=5); y=y-y.asof(f)+PT[c].loc[f]; x=x.where(x.index>=f,y)
        O[c]=x
    return pd.DataFrame(O)
PT=splice(PT,OLD)
def use(Pn,cl=CLS):
    for m_ in (don2,fut):
        m_.P=Pn; m_.dP=Pn.diff(); m_.sd=m_.dP.ewm(span=35,min_periods=20).std(); m_.Z=(m_.dP/m_.sd.shift(1)).clip(-12,12); m_.cls=cl
PER=(('2003-01-01','2024-03-28'),('2003-01-01','2012-12-31'),('2013-01-01','2017-12-31'),('2018-01-01','2024-03-28'),('2024-04-01','2026-12-23'),('2018-01-01','2026-12-23'),('2003-01-01','2026-12-23'))
def show(nm,r):
    print(f"{nm:34s}",' | '.join('%4.0f%% dd%3.0f Sh%5.2f'%(100*x[0],100*x[1],x[2]) for x in (fut.m(r,a,b) for a,b in PER)))
def dump(nm,r):
    base=pd.Timestamp('1990-01-01'); json.dump({int((d-base).days):round(float(x),6) for d,x in r.items() if d>=pd.Timestamp('2002-12-01') and x!=0},open(f'leg_{nm}.json','w'))
if __name__=='__main__':
    print(' '*34,' | '.join(f'{a[:7]}..{b[:7]}' .ljust(18) for a,b in PER))
    old=fut.P.copy(); D_old=fut.don(200); r_old,t=don2.book2(D_old,cols=K24,band=99); show('older futures file (to Mar 24)',r_old[r_old.index<='2024-03-28'].reindex(PT.index[PT.index>='2002-06-03']).fillna(0))
    use(PT); D=fut.don(200); r,t=don2.book2(D,cols=K24,band=99); show('TradingView futures, 24 markets',r); print('orders a year',round(t))
    j=pd.concat([r_old,r],axis=1).dropna(); j=j[(j.index>='2003')&(j.index<='2024-03-28')]; print('correlation of the two, daily',round(j.corr().iloc[0,1],2),' monthly',round(j.resample('ME').sum().corr().iloc[0,1],2))
    print('by year',{str(y):round(100*((1+x).prod()-1)) for y,x in r[r.index>='2003'].groupby(r[r.index>='2003'].index.year)})
    dump('tv24',r)

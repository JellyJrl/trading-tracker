# What one contract of each market moves on a normal day, against what the basket wants on a $98K account
from tvbook import *
use(PT)
fx={'EUR':1.0676,'USD':1.0}
C={'SP500':[('MES',5)],'NASDAQ':[('MNQ',2)],'DAX':[('FDXS',1*1.0676)],'NIKKEI':[('MNK',0.5)],'US2':[('ZT',2000)],'US10':[('MTN (ultra 10y)',100),('ZN',1000)],'US30':[('MWN (ultra 30y)',100),('ZB',1000)],'BUND':[('FGBL',1000*1.0676)],
 'EUR':[('M6E',12500)],'JPY':[('MJY',1250000)],'AUD':[('M6A',10000)],'CAD':[('MCD',10000)],'MXP':[('6M',500000)],'GBP':[('M6B',6250)],'GOLD':[('1OZ',1),('MGC',10)],'SILVER':[('SIC',100),('SIL',1000)],'COPPER':[('MHG',2500)],'PLAT':[('PLM',10),('PL',50)],
 'CRUDE_W':[('MCL',100)],'GAS_US':[('MNG',1000)],'CORN':[('MZC',5)],'WHEAT':[('MZW',5)],'SOYBEAN':[('MZS',5)],'SUGAR11':[('SB',1120)]}
s=fut.sd.iloc[-1]; D=fut.don(200); w=fut.weights(K24); E=98418
# scale: same as book2 on the last day
S=D[K24].fillna(0); live=PT[K24].notna(); ww=live*w; ww=ww.div(ww.sum(axis=1),axis=0); base=((S*ww).shift(1)*fut.Z[K24].fillna(0)).sum(axis=1); pv=base.rolling(250).std().iloc[-1]
print('portfolio move per unit',round(pv,4),'-> multiplier at 20%%: %.1f'%(0.2/16/pv))
print(f"{'market':9s}{'now':>5s}{'price':>10s}{'day move':>10s} {'contract':18s}{'$ a day each':>12s} {'wanted $ at 10%':>15s}{'lots':>6s} {'at 20%':>8s}{'lots':>6s}")
for i in K24:
    for k,(nm,mult) in enumerate(C[i]):
        d=s[i]*mult; want=lambda t: t/16/pv*ww[i].iloc[-1]*E
        print(f"{i:9s}{int(S[i].iloc[-1]):5d}{PT[i].iloc[-1]:10.5g}{s[i]:10.4g} {nm:18s}{d:12.0f} {want(.1):15.0f}{want(.1)/d:6.1f} {want(.2):8.0f}{want(.2)/d:6.1f}")

# Can the basket be simpler? Only markets with a small contract, and shorter lists
from tvbook import *
use(PT); D=fut.don(200)
S={'24 as tested':K24,'22: small contracts only':[c for c in K24 if c not in('BUND','SUGAR11')],
 '16':'SP500 NASDAQ NIKKEI US2 US10 US30 EUR JPY AUD MXP GOLD COPPER CRUDE_W GAS_US CORN SOYBEAN'.split(),
 '12':'SP500 NIKKEI US10 US30 EUR JPY GOLD COPPER CRUDE_W GAS_US CORN SOYBEAN'.split(),
 '22 without US gold':[c for c in K24 if c not in('BUND','SUGAR11','GOLD')],
 'no stock indexes':[c for c in K24 if CLS[c]!='Equity' and c not in('BUND','SUGAR11')]}
print(' '*34,' | '.join(f'{a[:7]}..{c[:7]}'.ljust(18) for a,c in PER))
for k,l in S.items(): r,t=don2.book2(D,cols=l,band=99); show(k,r); print(f'{"":36s}{t:.0f} orders a year')

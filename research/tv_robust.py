# How sturdy is the 24-market basket on TradingView's futures? Everything is scaled to the same 20% a year of movement
from tvbook import *
use(PT); ALL=[c for c in PT.columns if c not in('NIKKEI_OSE','UB','SCHATZ','BOBL')]
def b(sig,cols=K24,**k): return don2.book2(sig,cols=cols,band=99,**k)
print(' '*34,' | '.join(f'{a[:7]}..{c[:7]}'.ljust(18) for a,c in PER))
D={n:fut.don(n) for n in (50,100,150,200,250,300,400)}
for n in D: show(f'{n}-day, 24 markets',b(D[n])[0])
show('mix of 100/200/300',b((D[100]+D[200]+D[300])/3)[0])
show('200-day, a day late',b(D[200].shift(1).fillna(0))[0])
show('200-day, double costs',b(D[200],cost=0.02)[0])
show('200-day, all %d markets'%len(ALL),b(D[200],cols=ALL)[0])
show('200-day, not one of the 24',b(D[200],cols=[c for c in ALL if c not in K24])[0])
show('200-day, only rises',b(D[200].clip(lower=0))[0])
for a in ('Equity','Bond','FX','Metal','Energy','Ags'): show('only '+a,b(D[200],cols=[c for c in K24 if CLS[c]==a])[0])
for a in ('Equity','Bond','FX','Metal','Energy','Ags'): show('without '+a,b(D[200],cols=[c for c in K24 if CLS[c]!=a])[0])

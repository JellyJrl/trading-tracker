# Is the bond half better when shares are ahead (funds must buy bonds) than when bonds are ahead?
import warnings; warnings.filterwarnings('ignore')
src=open('me5.py').read().split("print('swings a year and Sharpe")[0]; exec(src)
B=(z['ZN']+z['ZB'])/2/.97; g=pd.Series(gap,index=cal).shift(1); same=ym==ym.shift(1); w=pd.Series(left<5,index=cal)
g0=pd.Series(gap,index=cal)[left==5]; g0.index=g0.index.year*12+g0.index.month; G0=ym.map(g0)   # gap on the evening before the window
for nm,m in (('all months',w),('shares ahead by 1+',w&(G0>=1)),('about level',w&(G0.abs()<1)),('bonds ahead by 1+',w&(G0<=-1)),('shares ahead by 3+',w&(G0>=3)),('bonds ahead by 3+',w&(G0<=-3))):
    print('bonds, '+nm.ljust(22),sh(B.where(m).fillna(0)),f"| per month {B.where(m).groupby(ym).sum(min_count=1).mean():+.2f} swings in {B.where(m).groupby(ym).sum(min_count=1).count()} months")
for nm,m in (('shares ahead by 1+',w&(G0>=1)),('bonds ahead by 1+',w&(G0<=-1))): print('S&P itself, '+nm.ljust(18),sh(z['ES'].where(m).fillna(0)))

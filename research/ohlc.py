# daily open, high, low, close from backtest/daily_export.pine in "ohlc" mode
import numpy as np, pandas as pd
def load(path='ohlc.txt'):
    out={}; b0=pd.Timestamp('2001-01-01')
    for line in open(path):
        line=line.rstrip('\n')
        if not line or line.startswith('SET '): continue
        s,st,txt=line.split('|',2)
        if not txt or txt=='none': continue
        d=int(st); c=1.0; R=[(d,1.0,1.0,1.0,1.0)]
        for t in txt.split(','):
            if not t: continue
            g=1
            if t[0]=='+': g,t=t[1:].split(':'); g=int(g)
            a,h,l,k=[int(x)/1e4 for x in t.split('/')]; d+=g; o=c*(1+a); c=o*(1+k); R.append((d,o,o*(1+h),o*(1+l),c))
        A=np.array(R); out[s]=pd.DataFrame(A[:,1:],index=b0+pd.to_timedelta(A[:,0],'D'),columns=['o','h','l','c'])
    return out
if __name__=='__main__':
    for s,x in load().items(): print(s,len(x),x.index[0].date(),x.index[-1].date(),round(x.c.iloc[-1]/x.c.iloc[0],3))

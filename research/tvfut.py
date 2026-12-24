# TradingView futures: joined-up (back-adjusted) daily closes, 2002 to 23 Dec 2026
import numpy as np, datetime as dt
T0=dt.date(2001,1,1)
def load(path='tvfut/fut_ticks.txt'):
    out={}
    for line in open(path):
        line=line.rstrip('\n')
        if not line: continue
        s,start,txt=line.split('|',2)
        head,rest=txt.split(',',1); tick,first=head.split(':'); tick=float(tick); p=float(first)
        d=int(start); D=[d]; P=[p]
        for x in rest.split(','):
            if not x: continue
            if x[0]=='+' and ':' in x: a,b=x[1:].split(':'); d+=int(a)
            else: d+=1; b=x
            p+=int(b)*tick; D.append(d); P.append(p)
        out[s]=(np.array(D),np.array(P),tick)
    return out
if __name__=='__main__':
    F=load()
    for s,(D,P,t) in F.items(): print(f'{s:16s} {len(D):5d} {T0+dt.timedelta(int(D[0]))} {T0+dt.timedelta(int(D[-1]))} tick {t:<10g} first {P[0]:.5g} last {P[-1]:.6g}  maxgap {np.diff(D).max()}')

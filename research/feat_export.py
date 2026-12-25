# writes orders in the format of plan.js from the feature table; score replaces the six-month gain as the ranking, keep says which rows may be ordered
import numpy as np, pandas as pd
NAME={'kr':'kr5','tw':'tw5','th':'th3','za':'za1'}
def export(D,path,score=None,keep=None,top=25,minm=20,mintb=1.2):
    Z=D[(D.mom>=minm)&(D.tb>=mintb)].copy(); Z['s']=Z.mom if score is None else np.round(score(Z)*1000).astype(int)
    if keep is not None: Z=Z[keep(Z)]
    out=[]
    for st,g in Z.groupby('set'):
        syms=list(dict.fromkeys(g.sym)); ix={s:i for i,s in enumerate(syms)}; out+=[f'SET {NAME.get(st,st)}','SYMS '+' '.join(syms)]
        for d,h in g.groupby('d'):
            h=h.sort_values('s',ascending=False).head(top); out.append(f'D{d} {h.tb.iloc[0]:.2f} '+' '.join(f"{ix[a]},{round(b*10)},{c}"+('' if np.isnan(r) else f',{round(min(r,25)*100)},{max(1,int(hh))}') for a,b,c,r,hh in zip(h.sym,h.ap,h.s,h.r,h.h)))
    open(path,'w').write('\n'.join(out)+'\n')
if __name__=='__main__':
    from feat import table; import sys
    D=table(sys.argv[1:]); export(D,'o_base.txt')

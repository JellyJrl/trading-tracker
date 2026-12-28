# The borrowed-bar trick on companies where the truth is known: hide open, high and low of a third of the companies, 2003-2014
import numpy as np, pandas as pd
from engine import *
z=np.load('mat.npz',allow_pickle=True); D=z['D'];S=z['S'];M=z['M'];O,H,L,C,V,ok=[z[k] for k in('O','H','L','C','V','ohl')]
e=np.searchsorted(D,np.datetime64('2015-03-01')); O,H,L,C,V,ok,M,D=O[:e],H[:e],L[:e],C[:e],V[:e],ok[:e],M[:e],D[:e]
full=np.where((M.any(0))&((np.isfinite(C)&~ok).sum(0)==0))[0]; t=frame(orders(O,H,L,C,V,ok,10e6),D,S)
for sd in(1,2,3):
    pick=np.random.default_rng(sd).permutation(full)[:len(full)//3]; mask=np.zeros_like(ok); mask[:,pick]=True
    O2,H2,L2,n=borrow(O,H,L,C,ok,D,sd,mask); b=frame(orders(O2,H2,L2,C,V,ok,10e6),D,S); sy=set(S[pick]); r=[]
    for q in(t,b):
        q=q[q.sym.isin(sy)&(q.date>='2003-01-01')&q.date.lt('2015-01-01')]; q=q[M[q.i.astype(int),q.j.astype(int)]]; f=q[(q.mom>=20)&(q.fill==1)&q.res.notna()]; r.append((len(q),(q[q.mom>=20]).fill.mean(),len(f),netR(f).mean(),100*(f.res>.3).mean()))
    print(sd,'companies',len(pick),'| truth: setups %d filled %.3f trades %d %+.3fR win %.0f%%'%r[0],'| borrowed: setups %d filled %.3f trades %d %+.3fR win %.0f%%'%r[1])

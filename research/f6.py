# Rules fixed on 2003-2020 US data, then looked at on lists and years that were not used: python3 f6.py feat_b.txt
import sys, numpy as np, pandas as pd
from feat import table; from dayf import add
D=add(table(sys.argv[1:],cache='feat_oos.pkl'),need={'us':1.5,'uk':1.5,'za':1.5,'kr':4,'tw':4,'th':4}); D['lim']=D.mk.map({'us':1.5,'uk':1.5,'za':1.5,'kr':4,'tw':4,'th':4})
D=D[((D['set']!='us2021')&(D['set']!='uk2021'))|(D.y>=2021)]; D=D[(D['set']!='uk2015')|((D.y>=2015)&(D.y<=2020))]
X=D[(D.tb>=D.lim)&(D.mom>=20)].sort_values(['set','d','mom'],ascending=[True,True,False]).groupby(['set','d']).head(8)
def ln(x): f=x[x.fill==1]; n=len(f); return f"{x.d.nunique():4d} days {n:4d} fills {100*(f.R>0).mean():3.0f}% {f.R.mean():+.3f}R t{f.R.mean()/f.R.std()*np.sqrt(n):+4.1f}" if n>3 else f"{n} fills"
for s,x in X.groupby('set'):
    print(s,ln(x)); 
    for nm,k in {'day 1':x.streak==1,'day 2':x.streak==2,'day 3+':x.streak>=3,'day 7+':x.streak>=7,'ATR<3.45':x.M_ap<3.45,'ATR 3.45-3.63':(x.M_ap>=3.45)&(x.M_ap<3.63),'ATR 3.63+':x.M_ap>=3.63,'day3+ & ATR>=3.45':(x.streak>=3)&(x.M_ap>=3.45),'the rest':~((x.streak>=3)&(x.M_ap>=3.45)),'busy <2.5x':x.tb<2.5,'busy 2.5-3.5':(x.tb>=2.5)&(x.tb<3.5),'busy 3.5+':x.tb>=3.5}.items(): print('    ',nm.ljust(20),ln(x[k]))

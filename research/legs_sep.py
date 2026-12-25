src=open('me5.py').read().split("per=[('2003','2010')")[0]; exec(src)
z0=pd.Timestamp('1990-01-01')
for nm,k,c in (('zn4','ZN',.045),('zb4','ZB',.03)): b,n,r=leg(k,bond,4,c); json.dump({int((i-z0).days):round(float(v),5) for i,v in b.items() if v!=0},open(f'leg_m_{nm}.json','w')); print(nm,round(b['2003':].sum()/24,2))

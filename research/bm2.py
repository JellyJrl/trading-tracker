# Basis momentum, a closer look: which markets, which look-back, which contract is traded, how often it is adjusted
exec(open('bm1.py').read().split("print('Sharpe 2003-10")[0])
S={}
def bmom(n): return (Z1-Z2).rolling(n,min_periods=int(n*.8)).sum()
R=lambda s:s.rank(axis=1,pct=True)
micro=[r for r in roots if r.split(':')[1] in ('CL','NG','GC','SI','HG','ZC','ZW','ZS','ZM','ZL')]; big=[r for r in us if r not in micro]; soft=[r for r in roots if r not in us]
grp={'energy':['CL','RB','HO','NG','BRN'],'metals':['GC','SI','HG','PL','PA'],'grains':['ZC','ZW','KE','ZS','ZM','ZL'],'animals':['LE','GF','HE'],'softs':['SB','KC','CC','CT']}
L=(40,60,90,120,180,250)
print('Sharpe 2003-10, 2011-17, 2018-26, all. Costs 0.03 swings'); C=.03
for nm,c in (('all 23',roots),('US 18',us),('10 with small contracts',micro),('the other 8 US',big)):
    print(nm); 
    for n in L: print(f'   {n:3d} days',sh(run(bmom(n),Z1,c,C)),'| traded in the second contract',sh(run(bmom(n),Z2,c,C)))
    mix=sum(R(bmom(n)[c]) for n in (60,120,250))/3; print('   60+120+250 ',sh(run(mix,Z1,c,C)),'| second contract',sh(run(mix,Z2,c,C)),'| a week later',sh(run(mix.shift(5),Z1,c,C)))
mix=sum(R(bmom(n)[us]) for n in (60,120,250))/3
for k,v in grp.items():
    out=[r for r in us if r.split(':')[1] not in v]; inn=[r for r in roots if r.split(':')[1] in v]; m=sum(R(bmom(n)[out]) for n in (60,120,250))/3; m2=sum(R(bmom(n)[inn]) for n in (60,120,250))/3; print(f'without {k}'.ljust(18),sh(run(m,Z1,out,C)),f'| only {k}'.ljust(16),sh(run(m2,Z1,inn,C)))
x=run(mix,Z1,us,C); x=x/x.rolling(250,min_periods=100).std().shift(1)*.10/16; print('US 18, 60+120+250, at 10% a year swings: by year %',(x.groupby(x.index.year).sum()*100).round(0).dropna().astype(int).to_dict()); q=(1+x.fillna(0)).cumprod(); print('gain a year',round(100*(q.iloc[-1]**(252/x.notna().sum())-1),1),'worst drop',round(100*(1-q/q.cummax()).max(),1)); x.to_pickle('bm_us.pkl')
# is it only shares/dollar in disguise? correlation with the trend basket and the S&P
T=tab('tvfut/fut_ticks.txt').reindex(cal).ffill(limit=3); e=T['CME_MINI:ES1!'].pct_change(); print('correlation with the S&P',round(x.corr(e),2))

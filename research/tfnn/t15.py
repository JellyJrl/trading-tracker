import os
exec(open("/home/claude/tfnn/t9.py").read().split("# +1 up / long")[0])
# Tim Ord, every S&P 500 interview from April 2023 to December 2026 (325). A word count decides the stance: bullish phrases against cautious ones, gold talk left out.
# The rule (more bullish than cautious phrases = clearly bullish, cautious at least double = cautious) was fixed on 41 interviews already read ('r') and then used on the others ('n').
L=[x.split() for x in open('/home/claude/tfnn/ord_calls.txt').read().replace('\n',';').split(';') if x.strip()]
T=pd.DataFrame([(pd.Timestamp(a),int(b),int(c),d) for a,b,c,d in L],columns=['t','bull','bear','k']).sort_values('t'); s=spy; H=(5,10,21,42)
ix=s.index.searchsorted(T.t.values); T=T[ix<len(s)]; ix=ix[ix<len(s)]
for h in H: T[h]=[100*(s.iloc[i+h]/s.iloc[i]-1) if i+h<len(s) else np.nan for i in ix]
T['c']=np.where(T.bull>T.bear,1,np.where((T.bear>=2*T.bull)&(T.bear>0),-1,0))
q=s[(s.index>='2023-04-01')]; b={h:100*(q.shift(-h)/q-1).dropna() for h in H}
def ln(n,x): print(f'  {n:26s} {len(x):3d} | '+' | '.join(f'{h} days {x[h].mean():+.2f}% up {100*(x[h].dropna()>0).mean():.0f}%' for h in H))
for nm,X in(('NEW interviews, not read before',T[T.k=='n']),('all',T)):
    print(nm); ln('clearly bullish',X[X.c==1]); ln('mixed',X[X.c==0]); ln('cautious',X[X.c==-1])
print('  any day since April 2023       '+' | '.join(f'{h} days {b[h].mean():+.2f}% up {100*(b[h]>0).mean():.0f}%' for h in H))
# luck: slide his calls along the calendar, keeping their order
N=T[T.k=='n'].reset_index(drop=True); rng=np.random.default_rng(3)
for h in H:
    v=N[h].values; c=(N.c.values==1); g=lambda c:np.nanmean(v[c])-np.nanmean(v[~c]); r0=g(c); sim=np.array([g(np.roll(c,k)) for k in range(5,len(c)-5)]); print(f'  {h:2d} days: bullish minus the rest {r0:+.2f}%, matched or beaten by luck {100*(sim>=r0).mean():.0f}% of the time')
# as a trade: hold the S&P only while his last interview was clearly bullish / not cautious
last=pd.Series(T.c.values,index=T.t.values); last=last[~last.index.duplicated(keep='last')].reindex(q.index,method='ffill').shift(1); y=q.pct_change()
for n,m in(('always in',pd.Series(True,index=q.index)),('only after a clearly bullish interview',last==1),('out after a cautious one',last>=0)):
    e=(1+y.where(m,0).fillna(0)).cumprod(); print(f'  S&P 500 {n:40s} {100*(e.iloc[-1]**(252/len(e))-1):5.1f}% a year, worst drop {100*(1-e/e.cummax()).max():.0f}%, in the market {100*m.mean():.0f}% of days')

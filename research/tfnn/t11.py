exec(open('/home/claude/tfnn/t9.py').read().split("# +1 up / long")[0])
# 6) Tim Ord's bottom signals, rebuilt from all US stocks (2021-26): the breadth thrust and the TRIN ("Arms index") panic readings
R=np.where(np.abs(r)<.6,r,np.nan); ok=(dv>5e5)&(px>1)&~bad[None,:]&np.isfinite(R)
A=((R>0)&ok).sum(1).astype(float); Dn=((R<0)&ok).sum(1).astype(float); AV=np.where((R>0)&ok,np.nan_to_num(vo),0).sum(1); DV=np.where((R<0)&ok,np.nan_to_num(vo),0).sum(1)
ix=pd.DatetimeIndex(D); g=(A+Dn)>500; q=pd.DataFrame({'ad':A/np.maximum(Dn,1),'trin':(A/np.maximum(Dn,1))/(AV/np.maximum(DV,1)),'br':A/np.maximum(A+Dn,1)},index=ix)[g]
s=spy.reindex(q.index).ffill(); print('days',len(q),'median stocks a day',int(np.median((A+Dn)[g])))
fw=lambda m,h:(s.shift(-h)/s-1)[m].dropna()*100
def first(m,gap=10):
    o=[];l=-99
    for i in np.where(m.values)[0]:
        if i-l>gap: o.append(i)
        l=i
    z=pd.Series(False,index=m.index); z.iloc[o]=True; return z
def show(n,m):
    print(f'{n}: {int(m.sum())} times'+''.join(f' | {h} days {fw(m,h).mean():+.1f}% (up {100*(fw(m,h)>0).mean():.0f}%)' for h in(5,10,21,63)))
anyd=pd.Series(True,index=q.index); show('any day',anyd)
a3=q.ad.rolling(3).mean(); low=a3.rolling(10).min().shift(1)
show('3-day advance/decline from under 0.7 to 3 within 10 days',first((a3>=2.95)&(low<=.7))); show('   same, from under 0.7 to 2',first((a3>=2)&(low<=.7)))
e=q.br.ewm(span=10,adjust=False).mean(); m=first((e>=.615)&(e.rolling(10).min().shift(1)<=.4)); show('Zweig breadth thrust, 0.40 to 0.615 in 10 days',m); print('   dates',[str(x)[:10] for x in m[m].index])
t3,t5,t10=(q.trin.rolling(k).mean() for k in(3,5,10)); print('TRIN median',round(q.trin.median(),2))
show('TRIN averages of 3, 5 and 10 days all over 1.2',first((t3>1.2)&(t5>1.2)&(t10>1.2)))
u=[x.quantile(.9) for x in(t3,t5,t10)]; show('   all three in their highest tenth',first((t3>u[0])&(t5>u[1])&(t10>u[2])))
w=(q.br<.25); show('for comparison, any day when 3 in 4 stocks fell',first(w,0)); d=s/s.rolling(20).max()-1; show('for comparison, S&P 500 5% or more under its 20-day high',first(d<-.05))

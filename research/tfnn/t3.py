exec(open('/home/claude/tfnn/base.py').read()); sys.path.insert(0,'/home/claude/newsim'); import plan_sim as p, bisect
# 1. would any of these ideas have improved the plan's own US dips, 2021-26?
names=[str(n) for n in pd.read_csv('uss_meta.csv',index_col=0).index]; col={n:i for i,n in enumerate(names)}; od=[pd.Timestamp(x).toordinal() for x in D]
def piv(P,thr):
    d=1; ext=P[0]; pv=[]
    for q in P[1:]:
        if d>0:
            if q>ext: ext=q
            elif ext-q>=thr: pv.append((ext,1)); d=-1; ext=q
        else:
            if q<ext: ext=q
            elif q-ext>=thr: pv.append((ext,-1)); d=1; ext=q
    return pv,d,ext
rows=[]
for d in p.DIPS:
    for q in p.DIPS[d]:
        if q['list']!='us2021' or q['sell']<1.5 or q['gain']<20 or not q['filled'] or q['sym'] not in col: continue
        c=col[q['sym']]; i=bisect.bisect_right(od,d); 
        if c not in S or i<120: continue
        x=np.nan_to_num(r[max(0,i-160):i,c]); s=np.std(x[-35:]); P=np.cumsum(x/s); vv=vo[max(0,i-160):i,c]
        R=(q['res']-.3)/(3*q['atr']/(1-q['atr']/100)); pv,dd,ext=piv(P,3.)
        ratio=np.nan; ret=np.nan
        if dd<0 and len(pv)>=3 and pv[-1][1]==1:
            C,Bb,Aa=pv[-1][0],pv[-2][0],pv[-3][0]; ratio=(C-P[-1])/(Aa-Bb) if Aa>Bb else np.nan
        # retracement of the last big upswing (60 days)
        k=P[-60:]; hi=k.argmax(); lo=k[:hi+1].min(); ret=(k[hi]-k[-1])/(k[hi]-lo) if k[hi]>lo else np.nan
        dn=0
        while dn<20 and len(P)>dn+5 and P[-1-dn]<P[-5-dn]: dn+=1
        rows.append((d,R,ratio,ret,dn,vv[-1]/np.nanmean(vv[-21:-1]) if np.nanmean(vv[-21:-1])>0 else np.nan))
d=pd.DataFrame(rows,columns='d R abcd ret td vol'.split()); d['y']=[dt.date.fromordinal(x).year for x in d.d]
def show(nm,m):
    a,b=d[m],d[~m]; g=lambda q:q.groupby('d').R.mean(); se=lambda q:g(q).std()/len(g(q))**.5; ea,la=a[a.y<=2023].R.mean(),a[a.y>2023].R.mean(); eb,lb=b[b.y<=2023].R.mean(),b[b.y>2023].R.mean()
    print(f'  {nm:58s} {len(a):5d} dips {a.R.mean():+.3f}R against {b.R.mean():+.3f}R for the others | 2021-23 {ea:+.2f}/{eb:+.2f}, 2024-26 {la:+.2f}/{lb:+.2f} | +-{se(a):.2f}')
print('US dips of the plan 2021-26, filled:',len(d),f'average {d.R.mean():+.3f}R')
show('AB=CD finished (second fall 0.9 to 1.1 times the first)',d.abcd.between(.9,1.1)); show('second fall 1.2 to 1.35 times the first (1.272)',d.abcd.between(1.2,1.35)); show('price near the 38.2% pullback (0.35-0.41)',d.ret.between(.35,.41)); show('price near the 50% pullback (0.47-0.53)',d.ret.between(.47,.53)); show('price near the 61.8% pullback (0.59-0.65)',d.ret.between(.59,.65)); show('price near the 78.6% pullback (0.75-0.82)',d.ret.between(.75,.82)); show('TD count at 9 or more',d.td>=9); show('TD count 7 to 9',d.td.between(7,9)); show('volume lighter than usual',d.vol<1)
# 2. thin holiday markets: the plan's month-end trades and basket in late December
m=pd.DataFrame([(k,)+v for k,v in p.MONTH.items()],columns=['d','w','sp','b10','b30','mar']); m['t']=[pd.Timestamp(dt.date.fromordinal(x)) for x in m.d]; m['pnl']=m.sp*1.0+(m.b10+m.b30)*.5
w=m[(m.w)|(m.pnl.abs()>.03)]; mo=w.groupby([w.t.dt.year,w.t.dt.month]).pnl.sum(); mo=mo[mo.index.get_level_values(0)>=2003]
dec=mo[mo.index.get_level_values(1)==12]; oth=mo[mo.index.get_level_values(1)!=12]
print(f'\nMonth-end trades, result per month in usual days (S&P + bonds): December {dec.mean():+.2f}, up in {(dec>0).sum()} of {len(dec)} years, worst {dec.min():+.2f} | other months {oth.mean():+.2f}, up {100*(oth>0).mean():.0f}%, worst {oth.min():+.2f}')
print('  Decembers:',{int(k[0]):round(v,1) for k,v in dec.items()})
Zb=pd.DataFrame({c:Z[c] for c in p.NAMES}); a=Zb.abs().mean(axis=1); h=(a.index.month==12)&(a.index.day>=21); print(f'  how far markets move on an average day, 21-31 December against the rest: {a[h].mean()/a[~h].mean():.2f} times')
T=[]; R=p.run('2003-01-01',**p.LIVE); e=pd.Series(R.eq,index=[pd.Timestamp(dt.date.fromordinal(R.start+i)) for i in range(len(R.eq))]); y=e.pct_change(); 
L=[(yr,e.asof(pd.Timestamp(yr,12,31))/e.asof(pd.Timestamp(yr,12,20))-1) for yr in range(2003,2026)]; x=pd.Series(dict(L)); 
print(f'  whole plan 21-31 December: average {100*x.mean():+.1f}%, up {(x>0).sum()} of {len(x)} years, worst {100*x.min():.0f}%; an average 11 days of the year {100*(e.pct_change(11).mean()):+.1f}%')
# 3. Steve Rhodes' sums
import math
print('\nLosing trades in a row to lose half the account:',{f'{int(q*100)}%':math.ceil(math.log(.5)/math.log(1-q)) for q in(.01,.02,.05)},'| 1% a trade, $100,000 down to $100:',math.ceil(math.log(.001)/math.log(.99)))

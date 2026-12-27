exec(open('/home/claude/tfnn/base.py').read())
# 3) Tim Ord's calls on the S&P 500: interviews sampled evenly from the playlist, May 2023 to Nov 2026. The stance is my reading of excerpts from each transcript, not a blind test. Left out: 9 April 2024 (only gold) and December 2026 (too recent).
def etf(sym):
    for line in open('bondetf.txt'):
        if line.startswith(sym+'|'):
            s,st,txt=line.rstrip('\n').split('|',2); d=int(st); R=[(d,0,0)]
            for t in txt.split(','):
                if not t: continue
                g=1
                if t[0]=='+': g,t=t[1:].split(':'); g=int(g)
                a,k=[int(x)/1e4 for x in t.split('/')]; d+=g; R.append((d,a,k))
            A=np.array(R); return pd.Series((1+A[:,1])*(1+A[:,2]),index=pd.Timestamp('2001-01-01')+pd.to_timedelta(A[:,0]-1,'D')).cumprod()
spy=etf('AMEX:SPY'); print('S&P data to',spy.index[-1].date())
# +1 up / long, 0 sideways, waiting or out, -1 down or pullback first
C='''2023-05-11 1
2023-06-29 1
2023-08-03 1
2023-09-05 -1
2023-10-05 1
2023-11-02 1
2023-12-05 1
2024-01-04 1
2024-02-13 1
2024-03-12 0
2024-05-07 1
2024-06-04 1
2024-07-02 1
2024-08-06 1
2024-09-19 -1
2024-10-29 1
2024-12-05 0
2025-01-21 1
2025-02-18 0
2025-03-18 1
2025-04-17 1
2025-05-15 1
2025-06-12 0
2025-07-17 -1
2025-08-14 -1
2025-09-16 1
2025-10-16 1
2025-11-13 1
2025-12-18 1
2026-01-22 1
2026-02-24 1
2026-03-26 0
2026-04-28 1
2026-05-26 0
2026-07-07 1
2026-08-11 1
2026-09-08 1
2026-10-08 1
2026-11-12 0'''
L=[x.split() for x in C.split('\n')]; rows=[]
for d,s in L:
    i=spy.index.searchsorted(pd.Timestamp(d))
    rows.append((d,int(s),*[100*(spy.iloc[i+h]/spy.iloc[i]-1) if i+h<len(spy) else np.nan for h in(10,21,42)]))
T=pd.DataFrame(rows,columns=['date','call','w2','m1','m2']); print(T.round(1).to_string(index=False))
base={h:100*(spy.shift(-h)/spy-1)[(spy.index>='2023-05-01')].dropna() for h in(10,21,42)}
for c,n in((1,'bullish'),(0,'sideways or waiting'),(-1,'pullback first')):
    x=T[T.call==c]; print(f'{n:22s} {len(x):2d} calls: next 2 weeks {x.w2.mean():+.1f}% (up {100*(x.w2.dropna()>0).mean():.0f}%), month {x.m1.mean():+.1f}% (up {100*(x.m1.dropna()>0).mean():.0f}%), two months {x.m2.mean():+.1f}% (up {100*(x.m2.dropna()>0).mean():.0f}%)')
print('any day since May 2023:  '+', '.join(f'{h} days {b.mean():+.1f}% (up {100*(b>0).mean():.0f}%)' for h,b in base.items()))

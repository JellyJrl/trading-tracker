# After the results: do shares that beat expectations keep going? Bought at the first close after the report, against the average share, Feb 2021 to Dec 2026
import warnings; warnings.filterwarnings('ignore')
from uss_lib import *
import bisect
from earn1 import E,B
col={s:i for i,s in enumerate(M.ticker if 'ticker' in M else M.index)}; day=[(x-B).days for x in dates]; F=pd.DataFrame(adj).ffill().values; rows=[]
mem=[s for s in E if s in col]; print(len(mem),'of',len(E),'names found;',dates.iloc[0].date(),dates.iloc[-1].date()); J=np.array([col[s] for s in mem])
mret=np.nanmean(np.where(alive[1:,J]&alive[:-1,J],F[1:,J]/F[:-1,J]-1,np.nan),axis=1); mk=np.concatenate([[1],np.cumprod(1+np.nan_to_num(mret))])
for s in mem:
    j=col[s]
    for d,a,e in E[s]:
        i=bisect.bisect_left(day,d)            # first close after the report (reports show up a day later in the export)
        if i>=T-2 or i<25 or not alive[i,j] or not alive[i-2,j] or a!=a or e!=e: continue
        w=[ (F[min(i+h,T-1),j]/F[i,j])/(mk[min(i+h,T-1)]/mk[i])-1 if i+h<T else np.nan for h in (1,5,10,20,40,60)]; re=(F[i,j]/F[i-2,j])/(mk[i]/mk[i-2])-1
        rows.append([s,i,(a-e)/100/px[i-2,j],re,dv[i,j]]+w)
D=pd.DataFrame(rows,columns=['s','i','sue','re','dv','h1','h5','h10','h20','h40','h60']); D=D[(D.sue.abs()<.2)]; D['y']=[dates.iloc[i].year for i in D.i]; D['q']=[dates.iloc[i].year*4+(dates.iloc[i].month-1)//3 for i in D.i]; print(len(D),'reports')
D['qs']=D.groupby('q').sue.transform(lambda x: pd.qcut(x.rank(method='first'),5,labels=False)); D['qr']=D.groupby('q').re.transform(lambda x: pd.qcut(x.rank(method='first'),5,labels=False)); H=['h1','h5','h10','h20','h40','h60']
for nm,c in (('surprise','qs'),('first reaction','qr')):
    print('by',nm,'(lowest fifth to highest), % against the average share after 1, 5, 10, 20, 40, 60 days'); print((D.groupby(c)[H].mean()*100).round(2).to_string())
t=lambda x:f"{100*x.mean():+.2f}% t{x.mean()/x.std()*np.sqrt(x.notna().sum()):+.1f} n{x.notna().sum()}"
for nm,k in (('big beat and big jump',(D.qs==4)&(D.qr==4)),('big miss and big fall',(D.qs==0)&(D.qr==0)),('big beat but fell',(D.qs==4)&(D.qr==0)),('big miss but rose',(D.qs==0)&(D.qr==4))): print(nm.ljust(24),' '.join(h+' '+t(D[k][h]) for h in ('h5','h20','h60'))); print('      by year, 20 days',(D[k].groupby('y').h20.mean()*100).round(1).to_dict())
print('\nWhen do shares really react? size of the market-adjusted move on each day around the export day (0)')
RR=np.where(alive,R,np.nan); mr=np.concatenate([[0],np.nan_to_num(mret)]); acc={k:[] for k in range(-4,6)}; late=[]
for s in mem:
    j=col[s]
    for d,a,e in E[s]:
        i=bisect.bisect_left(day,d)
        if i>=T-6 or i<30 or not alive[i-5:i+6,j].all(): continue
        x=RR[i-4:i+6,j]-mr[i-4:i+6]; vol=np.nanmedian(np.abs(RR[i-30:i-5,j])); 
        if not vol>0: continue
        x=x/vol; k=int(np.argmax(np.abs(x[2:7]))); late.append((s,d,k-2,(a-e)/100/px[i-5,j] if a==a and e==e else np.nan)); 
        for q in range(10): acc[q-4].append(abs(x[q]))
print({k:round(np.mean(v),2) for k,v in acc.items()}); L=pd.DataFrame(late,columns=['s','d','k','sue']); print('biggest move falls on day',L.k.value_counts(normalize=True).round(2).sort_index().to_dict())
w=L.groupby('s').k.apply(lambda x:(x==1).mean()); print('names whose biggest move is mostly on day +1:',(w>.5).sum(),w[w>.5].index.tolist()[:20])

import numpy as np, pandas as pd
A=np.load('uss_A.npy'); D=pd.read_csv('uss_days.csv',header=None)[0]; M=pd.read_csv('uss_meta.csv',index_col=0)
t=pd.to_datetime(D,utc=True).dt.tz_convert('America/New_York'); d=t.dt.normalize().dt.tz_localize(None)
keep=(~d.duplicated(keep='last')).values; A=A[keep]; d=d[keep].reset_index(drop=True)
px=A[:,:,0].astype(float); pc=A[:,:,1].astype(float)/100; vo=A[:,:,2].astype(float); ca=A[:,:,3].astype(float)
same=np.array([True]+[np.nanmean(px[i]==px[i-1])>0.8 for i in range(1,len(px))]); same[0]=False; wk=(d.dt.dayofweek>=5).values&(np.arange(len(d))>0)
ok=~(same|wk); px,pc,vo,ca=px[ok],pc[ok],vo[ok],ca[ok]; d=d[ok].reset_index(drop=True); print('trading days',len(d),d.iloc[0].date(),d.iloc[-1].date())
gap=d.diff().dt.days; print('gaps over 5 days:',[(d[i].date(),int(gap[i])) for i in np.where(gap>5)[0]])
rat=np.full(px.shape,np.nan); rat[1:]=px[1:]/px[:-1]-1
r=np.where(np.isfinite(pc),pc,rat); 
# after a gap in the daily files the percentage covers one day only, so use the price ratio unless a split makes it absurd
g=(gap>4).values; 
for i in np.where(g)[0]: r[i]=np.where(np.isfinite(rat[i])&(np.abs(rat[i])<0.45),rat[i],r[i])
r[~np.isfinite(px)]=np.nan; first=np.isnan(np.vstack([np.full((1,px.shape[1]),np.nan),px[:-1]])); r[first]=0; r=np.where(np.isfinite(px),np.nan_to_num(r),np.nan)
nm=M['name'].fillna('').str; bad=(nm.contains(r'\bWarrant|\bRight(?:s)?\b|\bUnit(?:s)?\b|Preferred|Notes due|Debenture|% |Acquisition Corp|Depositary Shares Each|Trust Preferred|Closed End|\bFund\b|\bETF\b',regex=True)).values
np.savez_compressed('uss_panel.npz',px=px.astype(np.float32),r=r.astype(np.float32),vo=vo.astype(np.float32),ca=ca.astype(np.float32),bad=bad); d.to_csv('uss_dates.csv',index=False,header=False)
dv=px*vo; print('names kept',(~bad).sum()); 
for y in (2021,2023,2026): i=np.where(d.dt.year==y)[0][40]; print(d[i].date(),'over $5, $2B and $20M a day:',int(((px[i]>5)&(ca[i]>2e9)&(dv[i]>2e7)&~bad).sum()))
print('extreme days',int((np.abs(r)>1).sum()))

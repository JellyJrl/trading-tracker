from fut import *
def book2(sig,cols=None,a='2002-06-01',classw=True,tgt=0.20,band=0.5,pv=True,cost=0.01,cap=4.0,every=1,minv=60):
    """sig in {-1,0,1}. Position sizes are set at entry and only touched again when they drift more than `band` from where they should be (checked every `every` days)."""
    cols=cols or list(P.columns); s=sig[cols].where(P[cols].notna()).fillna(0).values; S=sd[cols].values; DP=dP[cols].fillna(0).values; idx=P.index; k=len(cols)
    w=weights(cols).values if classw else np.ones(k)/k; live=P[cols].notna().values
    z=np.where(np.isfinite(Z[cols].values),Z[cols].values,0); size=np.zeros(k); E=1.0; out=[]; ntr=0; start=idx.searchsorted(pd.Timestamp(a))
    # portfolio volatility of the signal itself, measured the day before, sets the overall scale
    ww=live*w; ww=ww/ww.sum(axis=1,keepdims=True); base=np.sum(np.vstack([np.zeros((1,k)),(s*ww)[:-1]])*z,axis=1); pvol=pd.Series(base).rolling(250,min_periods=minv).std().shift(1).fillna(np.nanmedian(pd.Series(base).rolling(250).std())).values
    const=np.median(pvol[start:start+500]); gross=[]
    for i in range(start,len(idx)):
        pnl=float((size*DP[i]).sum()); E0=E; E+=pnl
        lev=tgt/16/(pvol[i] if pv else const); lev=min(lev,60)
        with np.errstate(all='ignore'): want=np.nan_to_num(s[i]*ww[i]*lev*E/S[i])
        flip=(np.sign(want)!=np.sign(size)); drift=(np.abs(want-size)>band*np.abs(want))&(want!=0) if (i%every==0) else np.zeros(k,bool)
        ch=flip|drift; new=np.where(ch,want,size); tc=float(np.nansum(np.abs(new-size)*np.nan_to_num(S[i]))*cost); E-=tc; ntr+=int(ch.sum()); size=new; out.append(E/E0-1)
    r=pd.Series(out,index=idx[start:]); return r,ntr/((idx[-1]-idx[start]).days/365.25)
if __name__=='__main__':
    D2=don(200)
    for nm,kw in (('equal weight, no vol control',dict(classw=False,pv=False,band=99)),('class weight, no vol control',dict(pv=False,band=99)),('class weight + vol control at entry',dict(band=99)),('... resize when 50% off, daily check',dict(band=.5)),('... resize when 50% off, weekly',dict(band=.5,every=5)),('... resize when 30% off, weekly',dict(band=.3,every=5)),('... resize when 20% off, daily',dict(band=.2))):
        r,t=book2(D2,**kw); show('don200 '+nm,r); print(f'      {t:.0f} orders a year')
    S3=(don(50)+don(100)+don(200))/3
    # three speeds: position steps of a third
    r,_=port((don(50)+don(100)+don(200))/3); show('three speeds, ideal',r)
    r,_=port((don(100)+don(200)+don(300))/3); show('100/200/300, ideal',r)

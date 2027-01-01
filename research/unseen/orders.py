"""All setups on the price tables of prices.py with the plan's dip rules (engine.py of ../vanished, unchanged).  python3 orders.py <folder with kr.npz, tw.npz, twchart.npz>"""
import sys,os,numpy as np,pandas as pd; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','vanished')); import engine
NAMES={'kr':{1:'KOSPI',2:'KOSDAQ'},'tw':{1:'TWSE',2:'TPEX'},'twchart':{1:'TWSE',2:'TPEX'}}
if __name__=='__main__':
    W=sys.argv[1]
    for k in ('kr','tw','twchart'):
        z=np.load(f'{W}/{k}.npz'); O,H,L,C,V=(z[x] for x in 'OHLCV'); ok=~np.isnan(C); D=pd.DatetimeIndex(z['D']); S=z['S']
        R=engine.orders(O,H,L,C,V,ok,5e6); q=engine.frame(R,D,S); M=z['M']; LIM=z['LIM']; i=q.i.values.astype(int); j=q.j.values.astype(int)
        q['market']=[NAMES[k].get(x,'') for x in M[i,j]]
        end=q.end.values.astype(int); q['lockstop']=(q.how==2)&LIM[np.maximum(end,0),j]      # stopped on a day that closed at its lowest price allowed
        nxt=np.full(len(q),np.nan)                                                            # next traded open after such a day
        for a in np.where(q.lockstop)[0]:
            o=O[end[a]+1:end[a]+120,j[a]]; g=np.where(~np.isnan(o)&~LIM[end[a]+1:end[a]+120,j[a]])[0]; lim=C[i[a],j[a]]*(1-q.ap.values[a]/100); p=min(O[i[a]+1,j[a]],lim); nxt[a]=100*((o[g[0]] if len(g) else C[end[a],j[a]])/p-1)
        q['lockres']=nxt; q.to_parquet(f'{W}/orders_{k}.parquet'); print(k,len(q),'setups',q.market.value_counts().to_dict(),q.date.min().date(),q.date.max().date())

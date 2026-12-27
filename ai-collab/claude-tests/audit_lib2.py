
import importlib.util, datetime as dt, random
from collections import defaultdict
import numpy as np, pandas as pd
sp=importlib.util.spec_from_file_location('simulate','/home/claude/pack/data/simulate.py'); S=importlib.util.module_from_spec(sp); sp.loader.exec_module(S)
day,num,ORDERS,DAILY,NEED,lists_for=S.day,S.num,S.ORDERS,S.DAILY,S.NEED,S.lists_for
def xrun(start="2018-01-01", end="2026-12-21", risk=0.05, places=8, per_evening=5, cost=0.3, need=NEED, coins=0.25, gold=1.0, basket=1.0, month_end=1.25,
         stocks=True, brake=0.25, rank=lambda o:o["gain"], choose=None, res=None, adj=None, fin=0.0, lists=lists_for, lev=4.0, costby=None):
    """Same rules as simulate.run, but logs parts, trades and exposure. res(o): replaces a trade's result. adj: dict part->daily function to shift its return. fin: yearly rate paid on stock borrowing"""
    a,b=day(start),day(end); E=SS=top=1.0; held=[]; pos={}; rows=[]; trades=[]; placed=0
    for d in range(a,b):
        date=dt.date.fromordinal(d); y=date.year; row=DAILY[d]; parts=dict(dips=0.0,coins=0.0,gold=0.0,basket=0.0,me_bond=0.0,me_sp=0.0,fin=0.0); still=[]; E0=E
        for p in held:
            if p["until"]>d: still.append(p); continue
            c=costby[p["list"]] if costby else cost
            g=p["size"]*(p["result"]-c)/100; parts["dips"]+=g; SS=max(1e-9,SS*(1+g/E)); top=max(top,SS); p.update(closed=d,pnl=g,ret=g/E0); trades.append(p)
        held=still
        if fin:
            inv=sum(p["size"] for p in held); parts["fin"]-=max(0,inv-E)*fin/365
        legs={"gold":gold} if y<2018 else {"btc":coins,"xrp" if y<2020 else "eth":coins,"gold":gold}
        for k in list(pos):
            if k not in legs: del pos[k]
        for k,w in legs.items():
            st=row[k+"_state"]
            if not st: continue
            v=pos.get(k) or w*E; r=float(row[k]); 
            if adj and k in adj: r+=adj[k]
            g=v*r; parts["gold" if k=="gold" else "coins"]+=g
            if st in ("bought","held"): pos[k]=v+g
            else: pos.pop(k,None)
        bk=num(row["basket"]); mb=num(row["month_end_bonds"]); ms=num(row["month_end_sp500"])
        if adj:
            if bk and "basket" in adj: bk+=adj["basket"]
            if mb and "me_bond" in adj: mb+=adj["me_bond"]
            if ms and "me_sp" in adj: ms+=adj["me_sp"]
        parts["basket"]=E*basket*bk; parts["me_bond"]=E*month_end/100*mb; parts["me_sp"]=E*month_end/100*ms
        pnl=sum(parts.values()); E=max(1e-9,E+pnl)
        inv=sum(p["size"] for p in held); 
        ordersize=0.0; norders=0; comm=inv/E; rcomm=sum(p["risk"] for p in held)/E
        if stocks and d in ORDERS:
            ok=lists(y); have={p["symbol"] for p in held}
            c=[o for o in ORDERS[d] if o["list"] in ok and o["ratio"]>=need[o["list"]] and o["symbol"] not in have]
            if choose: c=choose(c,date)
            c.sort(key=rank,reverse=True)
            at=sum(p["risk"] for p in held)/E; invested=inv/E; free=places-len(held); n=0
            margin=lev*(1-sum(v/E/(50 if k=="gold" else 10) for k,v in pos.items())-basket*num(row["basket_margin"])-(0.15*month_end if row["month_end_open"]=="1" else 0))
            f=risk/2 if SS<(1-brake)*top else risk
            for o in c:
                if free<=0 or n>=per_evening: break
                size=f/(3*o["atr"]/(1-o["atr"]/100)/100)
                if at+f>places*risk+1e-9 or invested+size>margin: continue
                at+=f; invested+=size; free-=1; n+=1; placed+=1; ordersize+=size; norders+=1
                if o["filled"]: held.append(dict(symbol=o["symbol"],list=o["list"],placed=d,until=d+o["days"],size=size*E,risk=f*E,szE=size,f=f,atr=o["atr"],gain=o["gain"],ratio=o["ratio"],result=res(o) if res else o["result"],raw=o["result"],E=E))
            comm=invested; rcomm=at
        rows.append(dict(date=date,E=E,committed=comm,risk_committed=rcomm,**{k:v/E0 for k,v in parts.items()},nheld=len(held),gross=sum(p["size"] for p in held)/E,risk_open=sum(p["risk"] for p in held)/E,orders=norders,order_gross=ordersize,coin=sum(v for k,v in pos.items() if k!="gold")/E,goldpos=pos.get("gold",0)/E,bmargin=num(row["basket_margin"]),me=row["month_end_open"]=="1"))
    return pd.DataFrame(rows).set_index("date"),pd.DataFrame(trades),placed
def cagr(E): return E[-1]**(365.25/len(E))-1
def mdd(E):
    E=np.asarray(E,float); return (1-E/np.maximum.accumulate(np.maximum(E,1.0))).max()
def strictx(fn,runs=60,seed0=1000,miss=.2):
    g=[];w=[]
    for i in range(runs):
        rnd=random.Random(seed0+i); E=fn(lambda c,date:[o for o in c if rnd.random()>miss]); g.append(cagr(E)); w.append(mdd(E))
    return np.array(g),np.array(w)

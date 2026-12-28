# python3 basket_replay.py   (about 4 minutes)
# Every contract change, stop and re-entry of the trend basket as its own event, inside the whole-account simulator.
# Written before any result: cost = guess (5% of a usual day, spread evenly) | real | harsh; roll stop = kept (as simulated) | fresh (as the live tool does) | fresh and size cut to 5%;
# after a stop = again the same evening (now) | the next evening | only after the signal has been off.
import sys, random, datetime as dt, inspect
import plan_sim as ps; from basket_costs import COST, HARSH
from multiprocessing import Pool
def bday(y,m,back):          # the back-th weekday before the end of the month
    d=(dt.date(y+(m==12),m%12+1,1)-dt.timedelta(1)); n=0
    while True:
        if d.weekday()<5:
            n+=1
            if n==back: return d
        d-=dt.timedelta(1)
Q=[2,5,8,11]; MON={'US2':(Q,3),'US10':(Q,3),'US30':(Q,3),'EUR':([3,6,9,12],12),'JPY':([3,6,9,12],12),'AUD':([3,6,9,12],12),'MXP':([3,6,9,12],12),'GOLD':([1,3,5,7,9,11],3),'COPPER':([2,4,6,8,11],3),'CRUDE_W':(range(1,13),9),'GAS_US':(range(1,13),5),'CORN':([2,4,6,8,11],3),'SOYBEAN':([12,2,4,6,7,8,10],3)}
RD={m:{bday(y,k,b).toordinal() for y in range(2002,2027) for k in ks} for m,(ks,b) in MON.items()}
# roll on the first trading day on or after the date
DAYS=sorted(ps.BASKET); import bisect
RD={m:{DAYS[bisect.bisect_left(DAYS,d)] for d in s if d<=DAYS[-1]} for m,s in RD.items()}
src=inspect.getsource(ps.run)
def sub(a,b):
    global src; assert src.count(a)==1,(src.count(a),a); src=src.replace(a,b)
sub("if o['rolls']: bk -= ROLLS[m] / 260 * 2 * o['fut_cost'] * p['lots'] * one","""if G['cost'] is None: bk -= ROLLS[m] / 260 * 2 * o['fut_cost'] * p['lots'] * one
                    elif out is None and sig == p['side'] and d in RD.get(m, ()):
                        bk -= 2 * fc(m) * p['lots'] * one; EV['rolls'] += 1; EV['rollcost'] += 2 * fc(m) * p['lots'] * one / money
                        if G['stop'] != 'kept' and room is not None and ud > 0:
                            f2 = (max(0, sig * room) / ud + 2) * ud; rk = f2 / p['ud'] * p['lots'] * one / money; EV['risk'].append((rk, m, d))
                            if G['stop'] == 'cut' and rk > .05:
                                keep_ = int(.05 * money / (f2 / p['ud'] * one) + 1e-9); bk += (p['lots'] - keep_) * one * fc(m); EV['cut'] += 1; p['lots'] = keep_
                            p['far'] = f2 - p['side'] * p['run']""")
sub("if out is not None: bk -= p['lots'] * one * o['fut_cost']; done.append((p['on'], d, m, 'stop', p['risk'])); fut.pop(m); p = None","if out is not None: bk -= p['lots'] * one * fc(m); done.append((p['on'], d, m, 'stop', p['risk'])); EV['stops'] += 1; EV['stopped'][m] = (p['side'], d); EV['still'] += sig == p['side']; fut.pop(m); p = None")
sub("if p: bk -= p['lots'] * one * o['fut_cost'];","if p: bk -= p['lots'] * one * fc(m);")
sub("bk -= lots * one * o['fut_cost']","bk -= lots * one * fc(m); EV['opens'] += 1; EV['again'] += m in EV['stopped'] and EV['stopped'][m][0] == sig; EV['stopped'].pop(m, None)")
sub("                if sig and ud > 0:\n","""                if m in EV['stopped'] and EV['stopped'][m][0] != sig: EV['stopped'].pop(m)
                if sig and ud > 0 and not (m in EV['stopped'] and (G['again'] == 'off' or (G['again'] == 'next' and EV['stopped'][m][1] == d))):
""")
G={}; EV={}
def fc(m): return ps.LIVE['fut_cost'] if G['cost'] in(None,'guess') else (COST if G['cost']=='real' else HARSH)[m]
ns=dict(vars(ps)); ns.update(G=G,EV=EV,fc=fc,RD=RD); exec(src,ns); run_=ns['run']
def run(cost=None,stop='kept',again='now',start='2018-01-01',**k):
    G.clear(); G.update(cost=cost,stop=stop,again=again); EV.clear(); EV.update(rolls=0,rollcost=0,risk=[],cut=0,stops=0,stopped={},still=0,opens=0,again=0); x=run_(start,**k); x.ev={a:(list(b) if a=='risk' else b) for a,b in EV.items()}; return x
def strict(n=60,miss=.2,**k):
    g=[];w=[]
    for i in range(n): r=random.Random(1000+i); x=run(choose=lambda c:[z for z in c if r.random()>miss],**k); g.append(x.gain); w.append(x.drop)
    return sum(g)/n,sum(w)/n
V=[('simulator as it is',{}),('events, guessed cost',dict(cost='guess')),('events, real cost',dict(cost='real')),('real cost, fresh stops (= the live tool)',dict(cost='real',stop='fresh')),('harsh cost, fresh stops',dict(cost='harsh',stop='fresh')),('live tool + size cut to 5% at a roll',dict(cost='real',stop='cut')),('live tool + back in next evening',dict(cost='real',stop='fresh',again='next')),('live tool + back in after signal off',dict(cost='real',stop='fresh',again='off'))]
def one(j):
    s,(n,k)=j; x=run(start=s,**k); g,w=strict(start=s,**k); a=run(start=s,stocks=False,month=False,coin=0,gold=0,**k); r=x.ev['risk']; o=[z for z in r if z[0]>.05]
    return f"{s[:4]} {n:42s} one run {x} | 60 runs {100*g:.1f}%, {100*w:.1f}% | basket alone {100*a.gain:.1f}%, {100*a.drop:.0f}% | rolls {x.ev['rolls']} cost {100*x.ev['rollcost']/(len(x.eq)/365.25):.2f}%/yr stops {x.ev['stops']} signal still on {x.ev['still']} back in {x.ev['again']} | rolls over 5% {len(o)}/{len(r)} worst {100*max(r)[0] if r else 0:.1f}% cut {x.ev['cut']}"
if __name__=='__main__':
    for s in('2018-01-01','2003-01-01'): a=ps.run(s); b=run(start=s); print('same as plan_sim:',abs(a.gain-b.gain)<1e-12 and abs(a.drop-b.drop)<1e-12,a)
    with Pool(2) as p:
        for l in p.imap(one,[(s,v) for s in('2018-01-01','2003-01-01') for v in V]): print(l,flush=True)

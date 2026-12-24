import subprocess, orjson, numpy as np, pandas as pd, sys, time
t0=time.time()
log=subprocess.run(['git','-C','uss','log','--reverse','--format=%H %cI'],capture_output=True,text=True).stdout.split('\n')
log=[l.split() for l in log if l.strip()]
# one line per file version
tree={}
p=subprocess.Popen(['git','-C','uss','cat-file','--batch'],stdin=subprocess.PIPE,stdout=subprocess.PIPE)
def blob(spec):
    p.stdin.write((spec+'\n').encode()); p.stdin.flush(); h=p.stdout.readline().split()
    if h[1]==b'missing': return None
    n=int(h[2]); b=p.stdout.read(n); p.stdout.read(1); return b
rows=[]; meta={}
import collections
D=[];S={}
PX=[];PC=[];VO=[];CA=[]
for k,(h,t) in enumerate(log):
    r={}
    for e in ('nasdaq','nyse','amex'):
        b=blob(f'{h}:{e}/{e}_full_tickers.json')
        if not b: continue
        try: j=orjson.loads(b)
        except Exception as x: print('bad',t,e); continue
        for x in j:
            s=x['symbol'].strip()
            if '^' in s: continue
            try: px=float(str(x['lastsale']).replace('$','').replace(',',''))
            except: continue
            def f(v):
                try: return float(str(v).replace('%','').replace(',',''))
                except: return np.nan
            r[s]=(px,f(x.get('pctchange')),f(x.get('volume')),f(x.get('marketCap')))
            if s not in meta: meta[s]=[x.get('name'),x.get('sector'),x.get('industry'),x.get('country'),e]
    if len(r)<3000: print('short day',t,len(r)); continue
    D.append(t)
    for s in r:
        if s not in S: S[s]=len(S)
    PX.append({S[s]:v for s,v in r.items()})
    if k%200==0: print(k,t,len(r),len(S),round(time.time()-t0),'s',flush=True)
n=len(S); A=np.full((len(D),n,4),np.nan,np.float32)
for i,r in enumerate(PX):
    ix=np.fromiter(r.keys(),int); A[i,ix]=np.array(list(r.values()),np.float32)
np.save('uss_A.npy',A); pd.Series(D).to_csv('uss_days.csv',index=False,header=False); pd.DataFrame.from_dict(meta,orient='index',columns=['name','sector','industry','country','ex']).reindex(list(S)).to_csv('uss_meta.csv')
print('done',A.shape,round(time.time()-t0),'s')

# Month-end part when 40% of the evening checks don't happen: positions can only change on the evenings that do
src=open('me5.py').read().split("per=[('2003','2010')")[0]; exec(src)
def lm(k,want,cost,ok):
    a=A[k]; c=a.c.values; S=sd[k].values; out=np.zeros(len(cal)); pos=0
    for i in range(60,len(cal)-1):
        w=want(i)[0]
        if ok[i] and w!=pos: out[i]-=cost/2*abs(w-pos); pos=w; e=c[i]; s=S[i]
        if pos: out[i+1]+=pos*(c[i+1]-c[i])/e/s
    return pd.Series(out,index=cal)
def tot(ok): b=(lm('ZN',bond,.045,ok)+lm('ZB',bond,.03,ok))/2; s=lm('ES',shares(5,1),.01,ok); return b,s
b0_,s0_=tot(np.ones(len(cal),bool)); rng=np.random.default_rng(3); r=[]
for q in (.1,.2,.4):
    B,S=[],[]
    for _ in range(12): b,s=tot(rng.random(len(cal))>q); B.append(b['2018':].sum()); S.append(s['2018':].sum())
    print(f'{100*q:.0f}% of evenings missed, 2018-26: bonds keep {np.mean(B)/b0_["2018":].sum():.2f}, S&P keeps {np.mean(S)/s0_["2018":].sum():.2f} of the gain')

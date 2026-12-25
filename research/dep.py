# order files with the buy depth chosen by how mature or broad the sell-off is
def rows(path='dep.txt'):
    cur=''; syms=''
    for l in open(path):
        l=l.rstrip('\n')
        if l.startswith('SET '): yield ('S',l); continue
        if l.startswith('SYMS '): yield ('S',l); continue
        a=l.split(' '); yield ('D',a[0],float(a[1]),int(a[2]),[x.split(',') for x in a[3:]])
def write(rule,out):
    L=[]
    for r in rows():
        if r[0]=='S': L.append(r[1]); continue
        _,d,tb,st,X=r; k=rule(st,tb)
        if k is None: continue
        L.append(f'{d} {tb:.2f} '+' '.join(','.join([x[0],x[1],x[2]]+([] if x[3+k]=='x' else [str(min(2500,int(x[3+k].split('_')[0]))),str(max(1,int(x[3+k].split('_')[1])))])) for x in X))
    open(out,'w').write('\n'.join(L)+'\n')
if __name__=='__main__':
    V={'live':lambda s,t:2,'half':lambda s,t:1,'close':lambda s,t:0,'half_d3':lambda s,t:1 if s>=3 else 2,'half_d5':lambda s,t:1 if s>=5 else 2,'half_d7':lambda s,t:1 if s>=7 else 2,'half_d3b':lambda s,t:1 if s>=3 and t>=3.5 else 2,'half_b35':lambda s,t:1 if t>=3.5 else 2,'close_d7b':lambda s,t:0 if s>=7 and t>=3.5 else 2,'skip1':lambda s,t:None if s==1 else 2,'skip12':lambda s,t:None if s in(1,2) else 2,'skip12half':lambda s,t:None if s in(1,2) else 1,'skip1half7':lambda s,t:None if s==1 else 1 if s>=7 else 2}
    for n,f in V.items(): write(f,f'od_{n}.txt')
    print(' '.join(V))

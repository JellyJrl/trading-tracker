# joins the "PART n" pieces saved by the browser tool back into one text: python3 pull_parts.py out.txt file1.json file2.json ...
import json,sys,re
out=sys.argv[1]; parts={}
for f in sys.argv[2:]:
    for blk in json.load(open(f)):
        t=blk.get('text','')
        i=t.find('[\n'); 
        if i<0: continue
        try: arr=json.loads(t[i:t.rfind(']')+1])
        except Exception as e: print('skip',f,e); continue
        if not arr or not str(arr[0]).startswith('PART '): continue
        n=int(arr[0][5:]); parts[n]=''.join(x[1:-1] for x in arr[1:])
ns=sorted(parts); print('parts',ns[0],ns[-1],len(ns),'missing',[i for i in range(ns[-1]+1) if i not in parts])
s=''.join(parts[i] for i in ns); open(out,'w').write(s); print(len(s),'characters')

# closes for checking the live tool against the backtest
src=open('me5.py').read().split("def leg(k,want")[0]; exec(src)
json.dump({k:{'days':[int((i-b0).days) for i in A[k].index],'px':[round(float(v),6) for v in A[k].c]} for k in ('ES','ZN','ZB')},open('tool_px.json','w'))
json.dump({'day':[int((i-b0).days) for i in cal],'left':[int(x) for x in left],'gap':[round(float(x),4) if x==x else None for x in gap]},open('tool_ref.json','w'))
print(len(cal),cal[0].date(),cal[-1].date())

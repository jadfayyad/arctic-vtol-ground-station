src=open('/tmp/bc/case.py').read().split("paths=")[0]
g=[208,300,400]+[round(400*1.15**k) for k in range(1,13)]
for ST_ in (57.0,26.0):
    ns={}; exec(src.replace("ST=57.0","ST=%s"%ST_),ns)
    net,alone,rev,var=ns['net'],ns['alone'],ns['rev'],ns['var']
    res={}
    for o,cap,vm in ((net,2400,1),(alone,1200,1.3)):
        cum=-o['capex'];pay=None;cums=[round(cum)]
        for y in range(1,16):
            fl=min(g[y-1],cap); cum+=rev(o,fl)-o['opex']-var(o,fl)*vm; cums.append(round(cum))
            if pay is None and cum>=0: pay=y
        res[o['name']]=(round(o['capex']),round(o['opex']),pay,cums)
    print("station",ST_)
    for k,v in res.items(): print(" ",k,v[:3]); print("   ",v[3])

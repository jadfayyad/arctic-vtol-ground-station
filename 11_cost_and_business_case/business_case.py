import json
ST=57.0  # M rub, one station mid
def opt(name,n_st,n_hub,n_uav,cov,ontime,staff_py,staff_months,logistics):
    capex = (n_st-n_hub)*ST + n_hub*ST*1.3 + n_uav*25 + 30
    sal=0.22  # M rub per person-month incl. northern pay, travel (vahta ~166k + taxes)
    staff = staff_py*sal*staff_months + 5*12*0.20   # stations + control centre
    energy = n_st*110*15/1000 *(1.0)                 # 110 MWh/yr * 15 rub/kWh
    maint = 0.025*(capex - n_uav*25)
    uav = n_uav*25*0.15
    ins = 0.01*capex
    comms = n_st*0.15
    opex = staff+energy+maint+uav+ins+comms+logistics
    return dict(name=name,capex=capex,opex=opex,cov=cov,ontime=ontime,parts=dict(staff=staff,energy=energy,maint=maint,uav=uav,ins=ins,comms=comms,log=logistics))
net = opt("16-station network",16,3,8,0.97,0.96, staff_py=16*2, staff_months=6, logistics=10)
# hubs year round: add 3 people * 6 extra months
net['opex']+=3*0.22*6
alone = opt("4 standalone",4,4,5,0.77,0.75, staff_py=4*3, staff_months=12, logistics=24)
P_MED=0.70; P_WX=0.15; MED=0.6
def rev(o,flights):
    # missions outside coverage are lost; late medical missions earn half
    f=flights*o['cov']/0.97
    med=f*MED*P_MED*(o['ontime']+0.5*(1-o['ontime']))/0.96*0.96
    wx=f*(1-MED)*P_WX
    return med+wx
def var(o,flights): return flights*o['cov']/0.97*0.03  # 30k/flight fuel, wear (alone: longer flights)
paths={"flat 400 (deck high case)":[208,300]+[400]*13,
       "growth +15%/yr after Y3":[208,300,400]+[round(400*1.15**k) for k in range(1,13)]}
out={}
for o in (net,alone):
    print(o['name'],"capex %.0f  opex %.0f"%(o['capex'],o['opex']),{k:round(v) for k,v in o['parts'].items()})
    for pn,p in paths.items():
        cum=-o['capex'];pay=None;rows=[]
        for y,fl in enumerate(p,1):
            vc=var(o,fl)*(1.3 if o is alone else 1)
            cf=rev(o,fl)-o['opex']-vc
            cum+=cf; rows.append((y,fl,round(rev(o,fl)),round(cf),round(cum)))
            if pay is None and cum>=0: pay=y
        # break-even flights/yr (operating)
        be=next(f for f in range(50,5000,10) if rev(o,f)-o['opex']-var(o,f)*(1.3 if o is alone else 1)>=0)
        print(" ",pn,"payback year",pay,"op-breakeven flights",be, rows[2], rows[6], rows[9], rows[-1])

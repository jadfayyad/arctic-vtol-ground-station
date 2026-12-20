# Station BOM (thousand rubles). (low, high)
M=1000
area=28.4*30.4+8.4*9.4   # hall + airlock outside hall, from CAD v3.1
bom = [
 # SS1
 ("SS1","Insulated steel hall, sandwich panel, ~940 m2 (mainland 12.5-33k/m2)", area*12.5, area*33),
 ("SS1","Arctic delivery + permafrost piles + labour (x1.0 on top = x2)", area*12.5, area*33),
 ("SS1","Electric heaters ~40 kW + ATEX exhaust fans + vapour detectors", 900, 1500),
 # SS2
 ("SS2","Rails, platform, capstan gearmotor, rope", 1200, 2000),
 ("SS2","2 insulated airlock doors with actuators, threshold heaters", 1600, 2600),
 ("SS2","RTK base (~350k) + laser beacon + deck clamp + lights", 800, 1200),
 # SS3 user's figures + dispenser
 ("SS3","Fuel store/pump/pipe/leak/wall entry (team figures)", 228, 319),
 ("SS3","Dispenser cabinet, EN1360 hose, nozzle, bonding reel, E-stop", 150, 300),
 # SS4
 ("SS4","Grid connection 45 kW", 300, 800),
 ("SS4","Diesel generator 50 kW (TSS AD-50S, 616k)", 620, 900),
 ("SS4","UPS + 2 spare lift batteries + charger", 400, 700),
 # SS5
 ("SS5","Load cells + indicator, diagnostics laptop", 200, 350),
 # SS6
 ("SS6","VSAT kit (KiteNet 51-100k) + backup sat terminal + server", 300, 600),
 ("All","Design, permits, commissioning (10 %)", 0, 0),
]
lo=sum(b[2] for b in bom); hi=sum(b[3] for b in bom)
bom[-1]=("All","Design, permits, commissioning (10 %)",lo*.1,hi*.1)
for b in bom: print(f"{b[0]:4} {b[1][:62]:63} {b[2]/M:6.1f} {b[3]/M:6.1f} M")
lo*=1.1;hi*=1.1; print("station total M rub", round(lo/M,1), round(hi/M,1), "mid", round((lo+hi)/2/M,1))
eq_lo=lo-2*area*12.5*1.1; eq_hi=hi-2*area*33*1.1
print("equipment only (no building)", round(eq_lo/M,1), round(eq_hi/M,1))

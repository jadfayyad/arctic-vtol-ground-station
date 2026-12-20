"""T4 UAV Turnaround Station: model content, taken from T4_Capella_Modelling_Guide (Team 4, Draft 1, 12 Dec 2026).
Section numbers in the comments are the guide's."""

# ============================================================== 1 OPERATIONAL ANALYSIS (SVN)
# 1.1 groups (operational entities) and the stakeholders inside them
GROUPS = {
    "g_cust": ("Customer", "Customer group of the SVN."),
    "g_ben": ("End beneficiaries", "Receive the service: medicine and weather and ice data."),
    "g_sys": ("System (station)", "The station as one stakeholder; it is not yet the system of interest."),
    "g_uavc": ("UAV and communications", "The aircraft and the links and services it flies with."),
    "g_sup": ("Suppliers (market)", "Market suppliers of fuel, power, medicine, resupply and aircraft data."),
    "g_auth": ("Authorities", "Certificates, permits and rules; receive compliance."),
    "g_host": ("Host site", "Port Operator, Harbour Master, Airport, Town Administration, Local Community and the "
                            "local Rescue Centre: provide site, berth, airfield and rescue cover; receive rent and "
                            "local fees; local jobs."),
}
# key: (name, parent group or entity key, is operational actor, role)
ENTITIES = {
    "cc": ("Control Centre / UAV Operator", "g_cust", False,
           "Customer. Flies the UAV, receives every request, sends the turnaround order, gives launch "
           "authorisation, pays the station."),
    "ships": ("Ships", "g_ben", False, "Shipowner, agent and crew. Receive medicine; send goods requests and medical "
                                       "requests; pay."),
    "mrcc": ("Maritime Rescue Centre (MRCC)", "g_ben", False,
             "Dikson, with sub-centres Tiksi and Pevek. Forwards medical requests; possible funder; beneficiary."),
    "awis": ("Arctic Weather and Ice Services", "g_ben", False, "Request weather flights; receive weather and ice data."),
    "station": ("T4 Turnaround Station", "g_sys", False, "Turns the UAV around on site. Contains the Station Operator."),
    "operator": ("Station Operator", "station", True,
                 "Trained turnaround operator: inspection, battery swap, parcel, refuelling, GO/NO-GO."),
    "uav": ("UAV SE-VTOL 35 kg", "g_uavc", False, "Carries parcel and weather sensors; delivers the service."),
    "comsat": ("Comms Satellites", "g_uavc", False, "C2 link and station link."),
    "gnss": ("GNSS and Weather Services", "g_uavc", False, "Position and weather."),
    "fuelen": ("Fuel and Energy Suppliers", "g_sup", False, "Fuel and grid power."),
    "hosp": ("Hospitals and Pharmacies", "g_sup", False, "Medicine (parcels)."),
    "maint": ("Maintenance and Logistics", "g_sup", False, "Planned, predictable resupply and spares."),
    "manuf": ("Aircraft Manufacturer (Mitsubishi)", "g_sup", False, "Aircraft data, limits, spare lift batteries."),
    "rosav": ("Rosaviatsiya (air)", "g_auth", False, "Certificates and permits; receives compliance."),
    "radio": ("Radio Authority", "g_auth", False, "Radio frequency permits (C2 link, RTK link, station link)."),
    "atom": ("Atomflot / Glavsevmorput", "g_auth", False, "NSR maritime rules."),
    "fire": ("Fire Safety Authority", "g_auth", False, "Fuel and battery room approval."),
    "port": ("Port Operator", "g_host", False, "Provides site and berth; receives rent and local fees."),
    "harbour": ("Harbour Master", "g_host", False, "Port rules and berth."),
    "airport": ("Airport", "g_host", False, "Airfield; no interference with airport traffic."),
    "town": ("Town Administration", "g_host", False, "Site permission; receives local fees."),
    "community": ("Local Community", "g_host", False, "Local jobs."),
    "rescue": ("Rescue Centre (local)", "g_host", False, "Rescue cover for the site."),
}

# 1.3 activities: key: (owner, name)
ACTIVITIES = {
    "a_goods": ("ships", "Request goods"), "a_medreq": ("ships", "Request medical help"),
    "a_recv": ("ships", "Receive medicine"), "a_pay": ("ships", "Pay for service"),
    "a_fwd": ("mrcc", "Forward medical request"),
    "a_wxreq": ("awis", "Request weather flight"), "a_wxuse": ("awis", "Use weather and ice data"),
    "a_plan": ("cc", "Plan mission"), "a_order": ("cc", "Issue turnaround order"), "a_auth": ("cc", "Authorise launch"),
    "a_fly": ("cc", "Fly UAV"), "a_archive": ("cc", "Archive turnaround records"), "a_paystn": ("cc", "Pay station"),
    "a_turn": ("station", "Turn UAV around"), "a_report": ("station", "Report turnaround record"),
    "a_comply": ("station", "Comply with rules"), "a_rent": ("station", "Pay rent and fees"),
    "a_service": ("operator", "Service UAV (inspect, swap battery, load parcel, refuel)"),
    "a_mission": ("uav", "Fly mission"), "a_deliver": ("uav", "Deliver parcel"),
    "a_collect": ("uav", "Collect weather and ice data"),
    "a_c2": ("comsat", "Provide C2 link"), "a_pos": ("gnss", "Provide position and weather"),
    "a_fuel": ("fuelen", "Supply fuel"), "a_power": ("fuelen", "Supply grid power"),
    "a_med": ("hosp", "Supply medicine"), "a_resupply": ("maint", "Deliver planned resupply"),
    "a_cert": ("g_auth", "Issue certificates and permits"), "a_check": ("g_auth", "Check compliance"),
    "a_site": ("g_host", "Provide site, berth, airfield and rescue cover"),
    "a_fees": ("g_host", "Collect rent and fees"),
}
# 1.4 value flows: (id, from activity, to activity, flow, type). V8 and V15 have two sources: one interaction each.
FLOWS = [
    ("V1", "a_goods", "a_plan", "goods request", "Information"),
    ("V2", "a_medreq", "a_fwd", "medical request", "Information"),
    ("V3", "a_fwd", "a_plan", "medical request (via MRCC)", "Information"),
    ("V4", "a_wxreq", "a_plan", "weather flight request", "Information"),
    ("V5", "a_pay", "a_plan", "payments", "Financial"),
    ("V6", "a_order", "a_turn", "turnaround order", "Information / Financial"),
    ("V7", "a_report", "a_archive", "record data (turnaround record, flight log)", "Information"),
    ("V8a", "a_fuel", "a_turn", "fuel", "Goods / service"),
    ("V8b", "a_power", "a_turn", "grid power", "Goods / service"),
    ("V9", "a_med", "a_turn", "supplies (medicine)", "Goods / service"),
    ("V10", "a_resupply", "a_turn", "planned resupply", "Goods / service"),
    ("V11", "a_site", "a_turn", "site, berth, airfield, rescue cover", "Goods / service"),
    ("V12", "a_rent", "a_fees", "rent + local fees", "Financial"),
    ("V13", "a_cert", "a_comply", "certificates and permits", "Political"),
    ("V14", "a_comply", "a_check", "compliance with maritime rules", "Political"),
    ("V15a", "a_c2", "a_mission", "C2 link", "Information"),
    ("V15b", "a_pos", "a_mission", "position, weather", "Information"),
    ("V16", "a_deliver", "a_recv", "parcel (medicine)", "Goods / service"),
    ("V17", "a_collect", "a_wxuse", "weather and ice data", "Information"),
    ("V18", "a_turn", "a_mission", "ready UAV (fuel, charged lift battery, parcel)", "Goods / service"),
    ("V19", "a_mission", "a_turn", "landed UAV, flight log", "Goods / Information"),
    ("V20", "a_auth", "a_turn", "launch authorisation", "Information"),
    ("V21", "a_fly", "a_mission", "flight commands (C2)", "Information"),
]
# 1.2 operational capabilities: key: (name, involved entities)
OCAPS = {
    "OC-1": ("Deliver medicine to a ship", ["ships", "mrcc", "cc", "station", "uav", "hosp"]),
    "OC-2": ("Collect Arctic weather and ice data", ["awis", "cc", "station", "uav", "gnss"]),
    "OC-3": ("Turn the UAV around at a station", ["cc", "station", "operator", "uav", "fuelen"]),
    "OC-4": ("Operate the station legally at a host site", ["g_auth", "g_host", "station"]),
    "OC-5": ("Keep the station supplied", ["fuelen", "hosp", "maint", "station"]),
}
OC_INCLUDES = [("OC-1", "OC-3"), ("OC-2", "OC-3")]

# 2.3 stakeholder needs (draft): (id, stakeholder entity, need, leads to)
NEEDS = [
    ("N-01", "ships", "Get medicine quickly after a medical request", "SR-01, SR-08"),
    ("N-02", "awis", "Get weather and ice data on request along the route", "SR-01, SR-08"),
    ("N-03", "cc", "Have the UAV ready for the next flight within a predictable time", "SR-01"),
    ("N-04", "cc", "Only release a UAV that is safe to fly", "SR-03"),
    ("N-05", "cc", "Know the state of every turnaround and get the flight logs", "SR-05"),
    ("N-06", "cc", "Always reach every station, even when a link fails", "SR-09"),
    ("N-07", "uav", "Receive fuel and a charged lift battery for the next flight plan", "SR-02"),
    ("N-08", "operator", "Work inside, not in -45 °C wind, polar night and snow", "SR-04"),
    ("N-09", "maint", "Resupply on a planned, predictable schedule", "SR-06"),
    ("N-10", "g_host", "No interference with port and airport, limited grid load", "SR-07"),
    ("N-11", "g_auth", "Fuel, batteries, radio and flights handled within the rules", "SR-03, SR-07"),
    ("N-12", "cc", "Stations available for the whole navigation season", "SR-08"),
]

# ============================================================== 2 SYSTEM ANALYSIS
SYSTEM_NAME = "T4 Turnaround Station"
SYSTEM_DESC = ("Ground station on the Northern Sea Route that turns around a 35 kg SE-VTOL hybrid quadplane for "
               "medical deliveries to ships and Arctic weather and ice data flights.")
# 2.5 actors: key: (name, human, OA entity it realises, why it is an actor)
SA_ACTORS = {
    "cc": ("Control Centre", False, "cc", "Sends orders and authorisation, receives records."),
    "uav": ("UAV SE-VTOL", False, "uav", "The serviced object."),
    "op": ("Station Operator", True, "operator", "Human in the loop (IDEF0 mechanism)."),
    "grid": ("Power Grid", False, "fuelen", "Host supply <= 45 kW."),
    "fuel": ("Fuel Supplier", False, "fuelen", "Fills the tank or drums."),
    "med": ("Medicine Supplier", False, "hosp", "Hospitals and Pharmacies: provides parcels."),
    "sat": ("Satellites / GNSS", False, "comsat", "Station link and RTK reference."),
    "env": ("Arctic Environment", False, None, "Cold, wind, snow, night: the design case -45 °C, 10 m/s."),
}
MISSION = ("M-1 Keep the NSR UAV fleet ready to fly in Arctic conditions",
           "Realises OC-1 and OC-2.", ["cc", "uav"])
# 2.2 capabilities: key: (name, description, realised OCs, extends)
CAPS = {
    "SC-1": ("Turn around an arriving UAV", "Recovery + service + release. SR-01, SR-02, SR-03, SR-04.", ["OC-3"], None),
    "SC-2": ("Turn around a resident UAV", "Bypasses recovery (IDEF0 path I1 -> A2).", [], "SC-1"),
    "SC-3": ("Prepare a medical mission", "Adds parcel loading (A4).", [], "SC-1"),
    "SC-4": ("Report to the control centre", "SR-05, SR-09.", [], None),
    "SC-5": ("Run within host and supply limits", "SR-06, SR-07, SR-08.", ["OC-4", "OC-5"], None),
}
# OC-1 and OC-2 are realised by the mission M-1 (2.2); kept here for the trace
MISSION_OCS = ["OC-1", "OC-2"]

# 2.6 functions. F0 is the IDEF0 A-0 box; F1..F10 group the leaves.
F0 = ("F0 Restore UAV operational readiness", "IDEF0 A-0.")
FGROUPS = {
    "F1": ("F1 Recover UAV", "IDEF0 A1 / ConOps step 1"), "F2": ("F2 Secure UAV", "A2 / step 2"),
    "F3": ("F3 Restore energy", "A3 / step 3"), "F4": ("F4 Configure payload", "A4 / step 4"),
    "F5": ("F5 Check readiness", "A5 / step 5"), "F6": ("F6 Release or hold UAV", "A6 / step 6"),
    "F7": ("F7 Keep shelter climate", "Mechanism"), "F8": ("F8 Supply electrical power", "Mechanism"),
    "F9": ("F9 Communicate and keep records", "Mechanism"), "F10": ("F10 Control turnaround sequence", "Control"),
}
# key: (owner: 'sys' or actor key, group or None, name, description, capabilities)
_T = ["SC-1"]
_TR = ["SC-1", "SC-2"]
_TRM = ["SC-1", "SC-2", "SC-3"]
FUNCS = {
    "F1.1": ("sys", "F1", "F1.1 Open airlock", "Inner and outer doors; interlocked by F10.2.", _T),
    "F1.2": ("sys", "F1", "F1.2 Present landing platform", "Platform bay -> airlock -> landing spot (27.0 m).", _T),
    "F1.3": ("sys", "F1", "F1.3 Guide UAV to landing", "IR beacon, RTK corrections.", _T),
    "F1.4": ("sys", "F1", "F1.4 Detect touchdown", "", _T),
    "F1.5": ("sys", "F1", "F1.5 Bring platform into bay", "", _T),
    "F2.1": ("sys", "F2", "F2.1 Clamp UAV to deck", "", _TR),
    "F2.2": ("sys", "F2", "F2.2 Connect power and wired data link", "", _TR),
    "F3.1": ("sys", "F3", "F3.1 Swap lift battery", "", _TR),
    "F3.2": ("sys", "F3", "F3.2 Charge lift batteries", "", _TR + ["SC-5"]),
    "F3.3": ("sys", "F3", "F3.3 Store fuel", "", _TR + ["SC-5"]),
    "F3.4": ("sys", "F3", "F3.4 Transfer and dispense fuel", "", _TR),
    "F3.5": ("sys", "F3", "F3.5 Vent fuel vapour", "", _TR),
    "F4.1": ("op", "F4", "F4.1 Load parcel", "Medical missions only. Done by the Station Operator.", _TRM),
    "F5.1": ("sys", "F5", "F5.1 Measure mass and CG", "", _TR),
    "F5.2": ("sys", "F5", "F5.2 Run built-in test over MAVLink", "", _TR),
    "F5.3": ("sys", "F5", "F5.3 Inspect UAV", "", _TR),
    "F5.4": ("sys", "F5", "F5.4 Decide GO / NO-GO", "", _TR),
    "F6.1": ("sys", "F6", "F6.1 Move UAV out through airlock", "", _TR),
    "F6.2": ("sys", "F6", "F6.2 Unclamp UAV", "", _TR),
    "F6.3": ("sys", "F6", "F6.3 Hold UAV (NO-GO)", "", _TR),
    "F7.1": ("sys", "F7", "F7.1 Heat hall", "+10 °C, never below +5 °C.", _TR + ["SC-5"]),
    "F7.2": ("sys", "F7", "F7.2 Heat floor slab", "", _TR),
    "F7.3": ("sys", "F7", "F7.3 Heat door thresholds", "", _T),
    "F7.4": ("sys", "F7", "F7.4 De-ice and dry UAV", "", _T),
    "F7.5": ("sys", "F7", "F7.5 Pre-warm lift battery", "+25 °C.", _TR),
    "F8.1": ("sys", "F8", "F8.1 Draw grid power", "<= 45 kW.", _TR + ["SC-5"]),
    "F8.2": ("sys", "F8", "F8.2 Generate standby power", "", ["SC-5"]),
    "F8.3": ("sys", "F8", "F8.3 Bridge outages (UPS)", "", _TR + ["SC-5"]),
    "F8.4": ("sys", "F8", "F8.4 Keep lift battery stock", "", _TR + ["SC-5"]),
    "F9.1": ("sys", "F9", "F9.1 Link to control centre", "Main + backup, switch <= 60 s.", _TR + ["SC-4"]),
    "F9.2": ("sys", "F9", "F9.2 Keep turnaround record", "", _TR + ["SC-4"]),
    "F9.3": ("sys", "F9", "F9.3 Download flight log", "", _TR + ["SC-4"]),
    "F10.1": ("sys", "F10", "F10.1 Sequence station phases", "Mission Manager (Stateflow chart).", _TR),
    "F10.2": ("sys", "F10", "F10.2 Enforce door interlock", "", _T),
    # actor functions
    "CC1": ("cc", None, "Issue turnaround order", "", _TR),
    "CC2": ("cc", None, "Authorise launch", "", _TR),
    "CC3": ("cc", None, "Archive turnaround records", "", _TR + ["SC-4"]),
    "CC4": ("cc", None, "Fly UAV (C2)", "Go-around and divert reports reach the control centre over the C2 link.",
            _T),
    "U1": ("uav", None, "Land", "", _T),
    "U2": ("uav", None, "Take off", "", _TR),
    "U3": ("uav", None, "Accept service", "Receives fuel, lift battery, parcel, clamp power and heat.", _TR),
    "U4": ("uav", None, "Report BIT and flight log", "Over the wired MAVLink link through the clamp.", _TR),
    "OP2": ("op", None, "Enter inspection result", "Inspection result and GO / NO-GO decision on the HMI.", _TR),
    "PG1": ("grid", None, "Supply grid power", "", _TR + ["SC-5"]),
    "FS1": ("fuel", None, "Deliver fuel", "", ["SC-5"]),
    "MS1": ("med", None, "Supply medicine parcels", "", ["SC-3", "SC-5"]),
    "SG1": ("sat", None, "Provide GNSS and satellite link", "", _TR + ["SC-4"]),
    "AE1": ("env", None, "Impose cold, wind and snow", "-45 °C, 10 m/s, polar night.", _TR + ["SC-5"]),
}

# 2.7 functional exchanges: key: (from, to, name, LA interfaces per hop, LA relay functions)
# A flow that crosses two interfaces in LA (for example through the link terminal) is relayed by the function named
# in the last field; one LA exchange per hop, each realising the SA exchange. None = no interface in the register.
SA_X = {
    "FE1": ("CC1", "F10.1", "turnaround order", ["ER-I-1", "IR-I-1"], ["F9.1"]),
    "FE2": ("F1.3", "U1", "IR beacon signal, RTK corrections", ["ER-I-3"], []),
    "FE3": ("U1", "F1.4", "UAV landed (load cell signal)", [None], []),
    "FE4a": ("F2.2", "U3", "clamp power", ["ER-E-2"], []),
    "FE4b": ("F2.2", "U4", "MAVLink wired link", ["ER-I-4"], []),
    "FE5": ("F3.4", "U3", "fuel", ["ER-M-1"], []),
    "FE6": ("F3.1", "U3", "charged lift battery", ["ER-M-2"], []),
    "FE7": ("U3", "F3.2", "removed lift battery", ["ER-M-3"], []),
    "FE8": ("MS1", "F4.1", "parcel", [None], []),
    "FE8b": ("F4.1", "U3", "medicine parcel", [None], []),
    "FE9": ("U4", "F5.2", "BIT data", ["ER-I-4", "IR-I-5"], ["F2.2"]),
    "FE10a": ("F5.1", "F5.4", "mass and CG", [None], []),
    "FE10b": ("F5.2", "F5.4", "BIT result", [None], []),
    "FE10c": ("F5.3", "F5.4", "inspection result", [None], []),
    "FE10d": ("OP2", "F5.3", "inspection result (HMI)", ["ER-I-5"], []),
    "FE11": ("F5.4", "CC2", "readiness status (GO / NO-GO)", ["IR-I-7", "ER-I-2"], ["F9.1"]),
    "FE12": ("CC2", "F6.1", "launch authorisation", ["ER-I-1", "IR-I-1", "IR-I-2"], ["F9.1", "F10.1"]),
    "FE13": ("U4", "F9.3", "flight log", ["ER-I-4", "IR-I-5", "IR-I-7"], ["F2.2", "F5.2"]),
    "FE14": ("F9.2", "CC3", "turnaround record + flight log", ["ER-I-2"], []),
    "FE15": ("PG1", "F8.1", "grid power", ["ER-E-1"], []),
    "FE16a": ("F8.1", "F7.1", "electrical power (hall)", ["IR-E-1"], []),
    "FE16b": ("F8.1", "F1.2", "electrical power (airlock, platform)", ["IR-E-2"], []),
    "FE16c": ("F8.1", "F3.4", "electrical power (fuel)", ["IR-E-3"], []),
    "FE16d": ("F8.3", "F10.1", "UPS-backed power (control)", ["IR-E-4/SC"], []),
    "FE16e": ("F8.3", "F5.4", "UPS-backed power (check)", ["IR-E-4/SS5"], []),
    "FE16f": ("F8.3", "F9.1", "UPS-backed power (comms)", ["IR-E-4/SS6"], []),
    "FE17": ("FS1", "F3.3", "fuel delivery", ["ER-M-5"], []),
    "FE18a": ("F10.1", "F1.1", "door commands", ["IR-I-2"], []),
    "FE18b": ("F10.1", "F1.2", "platform commands (out)", ["IR-I-2"], []),
    "FE18c": ("F10.1", "F1.5", "platform commands (in)", ["IR-I-2"], []),
    # sequence of FC-1 (3.3) and the remaining flows of the interface register
    "FE20": ("F1.1", "F1.2", "airlock open", [None], []),
    "FE21": ("F1.2", "F1.3", "platform at landing spot", [None], []),
    "FE22": ("F1.4", "F2.1", "touchdown detected", [None], []),
    "FE23": ("F2.1", "F2.2", "UAV latched", [None], []),
    "FE24": ("F2.2", "F1.5", "UAV secured and connected", [None], []),
    "FE25": ("F1.5", "F7.4", "UAV in heated bay", ["IR-I-3", "IR-I-9"], ["F10.1"]),
    "FE26": ("F7.4", "F5.2", "UAV de-iced and dry", [None], []),
    "FE27": ("F5.2", "F5.3", "BIT passed", [None], []),
    "FE28": ("F5.3", "F3.1", "inspection done", [None], []),
    "FE29": ("F3.1", "F4.1", "lift battery swapped", [None], []),
    "FE30": ("F4.1", "F3.4", "parcel loaded", [None], []),
    "FE31": ("F3.4", "F3.5", "fuel vapour", ["IR-M-2"], []),
    "FE32": ("F3.5", "F5.1", "hall vented", [None], []),
    "FE34": ("F6.1", "F6.2", "UAV at landing spot", [None], []),
    "FE35": ("F6.2", "U2", "UAV released", [None], []),
    "FE36": ("U2", "F9.2", "UAV departed", [None], []),
    "FE37": ("F3.3", "F3.4", "fuel (transfer line)", [None], []),
    "FE38": ("F8.4", "F3.1", "lift battery from stock", [None], []),
    "FE39": ("F3.2", "F8.4", "recharged lift battery", [None], []),
    "FE40": ("F7.4", "U3", "warm air (de-icing)", ["ER-E-3"], []),
    "FE41": ("F7.5", "U3", "battery pre-warm heat (+25 °C)", ["ER-E-3"], []),
    "FE42": ("F5.4", "F6.3", "NO-GO", [None], []),
    "FE43": ("F10.2", "F1.1", "door interlock permit", ["IR-I-2"], []),
    "FE44": ("AE1", "F7.1", "cold air and snow", ["ER-M-7/SS1"], []),
    "FE45": ("AE1", "F1.2", "snow on rails", ["ER-M-7/SS2"], []),
    "FE46": ("AE1", "F7.2", "heat loss at -45 °C", ["ER-E-5/SS1"], []),
    "FE47": ("AE1", "F7.3", "heat loss at the doors, wind load", ["ER-E-5/SS2"], []),
    "FE48": ("SG1", "F1.3", "GNSS signals (RTK base)", ["ER-I-6/SS2"], []),
    "FE49": ("SG1", "F9.1", "satellite link", ["ER-I-6/SS6"], []),
    "FE50": ("F8.1", "F8.3", "mains power", [None], []),
    "FE51": ("F8.2", "F8.1", "standby power", [None], []),
    "FE52": ("F10.1", "F3.5", "exhaust fan command", ["IR-I-9"], []),
    "FE53": ("F7.1", "F10.1", "bay and airlock temperatures", ["IR-I-10"], []),
    "FE54": ("F10.1", "F3.4", "dispenser enable (H-14)", ["IR-I-11"], []),
    "FE55": ("F8.1", "F10.1", "power status, load limit", ["IR-I-12"], []),
    "FE56": ("F10.1", "F9.2", "phase status", ["IR-I-8"], []),
    "FE57": ("F5.4", "F10.1", "GO / NO-GO", ["IR-I-6"], []),
    "FE58": ("F5.1", "F10.1", "mass and CG (load cells)", ["IR-I-4"], []),
    "FE59": ("F9.3", "F9.2", "flight log for the record", [None], []),
    "FE60": ("U4", "CC4", "go-around report, divert notice (C2 link)", [None], []),
}
# 3.3 functional chain FC-1: the functions in order (the exchange between each pair is looked up)
FC1_NAME = "FC-1 Nominal turnaround, arriving UAV, medical"
FC1_DESC = ("Call to UAV in the bay 4.3 min (Simulink, snow, 0 interlock faults); full turnaround typical 29 min, "
            "P95 37 min over 1,918 GO runs; 100 % within SR-01 (60 min), 58 % within H-16 (30 min). Service times "
            "are the [ASSUMED] triangular ranges of the Monte Carlo.")
FC1 = ["CC1", "F10.1", "F1.1", "F1.2", "F1.3", "U1", "F1.4", "F2.1", "F2.2", "F1.5", "F7.4", "F5.2", "F5.3", "F3.1",
       "F4.1", "F3.4", "F3.5", "F5.1", "F5.4", "CC2", "F6.1", "F6.2", "U2", "F9.2", "CC3"]

# 2.4 system requirements: (id, the system shall..., pass test, traced to, derived from)
SRS = [
    ("SR-01", "return a landed UAV ready for its next flight within 60 min",
     "20 timed turnarounds at -45 °C; <= 60 min in >= 95 % of runs", ["SC-1", "FC-1"], "N-01, N-02, N-03, N-12"),
    ("SR-02", "restore the UAV's energy to what the next flight needs",
     "Fuel and battery charge >= flight plan + reserve, every run", ["F3"], "N-07"),
    ("SR-03", "release no UAV that is not in the state its next flight needs",
     "Injected faults (low fuel, sensor, overweight, CG, unlatched): 100 % NO-GO", ["F5", "F6"], "N-04, N-11"),
    ("SR-04", "work down to -45 °C, in polar night and wind up to 10 m/s",
     "Climate chamber, 10 m/s wind and a night run: all functions work", ["F7", "sys"], "N-08"),
    ("SR-05", "pass every turnaround record and flight log to the control centre",
     "100 % of records received, all fields filled", ["F9.2"], "N-05"),
    ("SR-06", "hold enough consumables to run between planned resupplies",
     "Stock model, high case (400 flights): no shortage", ["F3.3", "F8.4"], "N-09"),
    ("SR-07", "stay within host limits: grid draw <= 45 kW, no port or airport interference",
     "Peak draw logged over a turnaround with heating on <= 45 kW", ["F8"], "N-10, N-11"),
    ("SR-08", "be available for at least 95 % of the navigation season",
     "Reliability model, then first-season data >= 95 %", ["sys"], "N-01, N-02, N-12"),
    ("SR-09", "keep each station linked to the control centre and its hub, with a backup link",
     "Link up >= 99 % of the season; switch to backup in <= 60 s when the main link is cut", ["F9.1"], "N-06"),
]
# derived (design) requirements used in run_turnaround_full.m: (id, text, derived from, traced to)
DRS = [
    ("H-16", "Turnaround goal <= 30 min (touchdown to launch)", "SR-01", ["FC-1"]),
    ("H-04", "De-ice and dry <= 10 min, only if iced", "SR-01, SR-04", ["F7.4"]),
    ("E-01", "Lift battery swap <= 5 min", "SR-01, SR-02", ["F3.1"]),
    ("H-09", "Load parcel (medical / supply flights)", "SR-01", ["F4.1"]),
    ("F-04", "Fuel flow 10 l/min", "SR-02", ["F3.4"]),
    ("F-05, H-14", "Bond and connect nozzle; fuelling interlocks", "SR-03, SR-04", ["F3.4"]),
    ("H-05", "Exhaust fans: vent after refuel", "SR-04 (safety)", ["F3.5"]),
    ("P-04", "Load cells check mass and centre of gravity", "SR-03", ["F5.1"]),
    ("H-13, C-03", "GO/NO-GO and launch authorisation from the control centre", "SR-03", ["F5.4", "CC2"]),
    ("DR-90", "Platform, clamp and load cells sized for a 90 kg UAV (future compatibility)", "SR-08",
     ["F1.2", "F2.1", "F5.1"]),
    ("DR-INT", "Inner and outer airlock doors are never open at the same time (interlock)", "SR-04",
     ["F10.2", "MSM"]),
]

# 3.4 Mission Manager states: (state, entry action (command), exit trigger (feedback), function of the phase)
STATES = [
    ("0 Idle", "-", "turnaround order received", "F10.1"),
    ("1 Inner door opening", "open inner door (guard: outer door closed)", "inner door fully open", "F1.1"),
    ("2 Platform bay->airlock", "drive platform to 16.7 m", "platform stopped at airlock", "F1.2"),
    ("3 Inner door closing", "close inner door", "inner door fully closed", "F1.1"),
    ("4 Outer door opening", "open outer door (guard: inner door closed)", "outer door fully open", "F1.1"),
    ("5 Platform extending", "drive platform to 27.0 m; beacon on", "platform at landing spot", "F1.2"),
    ("6 Landing", "RTK corrections, IR beacon", "UAV landed (load cells)", "F1.3"),
    ("7 Securing UAV", "close deck clamp", "clamp latched, power and data connected", "F2.1"),
    ("8 Platform retracting", "drive platform to airlock", "platform stopped at airlock", "F1.5"),
    ("9 Outer door closing", "close outer door", "outer door fully closed", "F1.1"),
    ("10 Inner door opening", "open inner door (guard: outer door closed)", "inner door fully open", "F1.1"),
    ("11 Platform airlock->bay", "drive platform into bay", "platform stopped in bay", "F1.5"),
    ("12 Inner door closing", "close inner door", "inner door fully closed", "F1.1"),
    ("13 Done", "report UAV in bay", "service starts (next: a Service state, see sim-gaps)", "F10.1"),
]
GUARDS = {1: "outer door closed", 4: "inner door closed", 10: "outer door closed"}  # guard on entering the state
DIVERT = (6, 8, "divert: 3 go-arounds or blizzard")
SM_NAME = "Mission Manager"
INTERLOCK = "Interlock: inner door and outer door are never open at the same time (DR-INT)"

# ============================================================== 4 LOGICAL ARCHITECTURE
LA_SYSTEM = "T4 Turnaround Station"
# 4.1 logical components: key: (name, responsibility, functions, requirements)
COMPS = {
    "SS1": ("SS1 Heated Shelter", "Keep the hall at +10 °C (never below +5 °C) and the battery room behind a fire "
            "wall; explosion-hazard room for fuelling.", ["F7.1", "F7.2", "F7.4", "F7.5", "F3.5"], "SR-04, SR-07"),
    "SS2": ("SS2 Securing Mechanism", "Guide the UAV down, bring it in through the airlock, hold it and move it out "
            "again.", ["F1.1", "F1.2", "F1.3", "F1.4", "F1.5", "F2.1", "F2.2", "F6.1", "F6.2", "F7.3"],
            "SR-01, SR-04"),
    "SS3": ("SS3 Fuel", "Store fuel >= 25 m away and dispense it in the warm hall.", ["F3.3", "F3.4"], "SR-02, SR-06"),
    "SS4": ("SS4 Electrical Power", "Supply power within 45 kW, back it up, swap and charge lift batteries.",
            ["F8.1", "F8.2", "F8.3", "F8.4", "F3.1", "F3.2"], "SR-02, SR-07"),
    "SS5": ("SS5 System Check", "Decide whether the UAV may fly: mass and CG, built-in test, operator check.",
            ["F5.1", "F5.2", "F5.3", "F5.4", "F6.3"], "SR-03"),
    "SS6": ("SS6 Communications and Records", "Link to control centre and hub with backup; keep records and logs.",
            ["F9.1", "F9.2", "F9.3"], "SR-05, SR-09"),
    "SC": ("SC Station Control (Mission Manager)", "Sequence the 14 phases and enforce the door interlock.",
           ["F10.1", "F10.2"], "SR-01, DR-INT"),
}
LA_OWNER = {f: k for k, v in COMPS.items() for f in v[2]}
LA_OWNER.update({f: v[0] for f, v in FUNCS.items() if v[0] != "sys"})

# 4.2 interface register: id: (from, to, type, carries). Spatial ones become constraints, the others component
# exchanges. Interfaces with several targets are split per target (id/target).
IFACES = {
    "ER-I-1": ("cc", "SS6", "I", "turnaround order, launch authorisation, cancel landing"),
    "ER-I-2": ("SS6", "cc", "I", "station status, readiness, turnaround record, flight log"),
    "ER-I-3": ("SS2", "uav", "I", "IR laser-beacon signal, RTK corrections"),
    "ER-I-4": ("SS2", "uav", "I", "wired MAVLink through the deck clamp (both ways)"),
    "ER-I-5": ("op", "SS5", "I", "inspection result, GO / NO-GO decision (HMI)"),
    "ER-I-6/SS2": ("sat", "SS2", "I", "GNSS signals for the RTK base"),
    "ER-I-6/SS6": ("sat", "SS6", "I", "satellite link"),
    "ER-S-1": ("uav", "SS2", "S", "UAV on the 5 x 5 m platform deck: touchdown area, clamp hold points, "
                                 "mass <= 35 kg (90 kg future)"),
    "ER-S-2/SS1": ("uav", "SS1", "S", "UAV envelope inside the bay (door clearance)"),
    "ER-S-2/SS2": ("uav", "SS2", "S", "UAV envelope through the 9.5 m airlock"),
    "ER-M-1": ("SS3", "uav", "M", "fuel (5-20 l at 10 l/min)"),
    "ER-M-2": ("SS4", "uav", "M", "charged lift battery (swap)"),
    "ER-M-3": ("uav", "SS4", "M", "removed lift battery"),
    "ER-M-4": ("SS1", "uav", "M", "medicine parcel, loaded by the Station Operator"),
    "ER-M-5": ("fuel", "SS3", "M", "fuel delivery to tank or drums"),
    "ER-M-6": ("med", "SS1", "M", "medicine parcels into the hall stock"),
    "ER-M-7/SS1": ("env", "SS1", "M", "cold air and snow through open doors; snow on the roof"),
    "ER-M-7/SS2": ("env", "SS2", "M", "cold air and snow through open doors; snow on rails"),
    "ER-E-1": ("grid", "SS4", "E", "grid power <= 45 kW"),
    "ER-E-2": ("SS2", "uav", "E", "clamp power to the UAV"),
    "ER-E-3": ("SS1", "uav", "E", "heat: de-icing and lift-battery pre-warm to +25 °C"),
    "ER-E-4": ("SS3", "uav", "E", "static bonding (earthing) before fuelling"),
    "ER-E-5/SS1": ("env", "SS1", "E", "heat loss at -45 °C, wind load 10 m/s"),
    "ER-E-5/SS2": ("env", "SS2", "E", "heat loss at -45 °C, wind load 10 m/s"),
    "IR-I-1": ("SS6", "SC", "I", "turnaround order, launch authorisation, cancel landing"),
    "IR-I-2": ("SC", "SS2", "I", "door, platform, beacon and clamp commands"),
    "IR-I-3": ("SS2", "SC", "I", "door angles, platform position, clamp latched"),
    "IR-I-4": ("SS5", "SC", "I", "UAV landed, mass and CG (load cells)"),
    "IR-I-5": ("SS2", "SS5", "I", "MAVLink pass-through from the clamp (both ways)"),
    "IR-I-6": ("SS5", "SC", "I", "GO / NO-GO"),
    "IR-I-7": ("SS5", "SS6", "I", "readiness status, inspection data, flight log for the record"),
    "IR-I-8": ("SC", "SS6", "I", "phase status: ready for landing, UAV in bay, UAV held"),
    "IR-I-9": ("SC", "SS1", "I", "heater, blower and exhaust fan commands"),
    "IR-I-10": ("SS1", "SC", "I", "bay and airlock temperatures, fuel vapour alarm"),
    "IR-I-11": ("SC", "SS3", "I", "dispenser enable / E-stop status (fuelling interlock H-14)"),
    "IR-I-12": ("SS4", "SC", "I", "power status, load-manager limit (peak <= 45 kW)"),
    "IR-S-1": ("SS2", "SS1", "S", "airlock walls, rails and platform bay inside the shell and on the slab"),
    "IR-S-2": ("SS3", "SS1", "S", "tank >= 25 m from the shelter, pipe wall entry, dispenser on the hall wall"),
    "IR-S-3": ("SS4", "SS1", "S", "battery room behind the fire wall, generator and switchboard placement"),
    "IR-S-4": ("SS2", "SS1", "S", "RTK base antenna on the heated mast on the shelter roof"),
    "IR-S-5": ("SS6", "SS1", "S", "link antennas on the roof, record store in the hall"),
    "IR-S-6": ("SS5", "SS2", "S", "load cells built into the platform chassis"),
    "IR-M-1": ("SS3", "SS1", "M", "fuel through the wall entry valves into the hall"),
    "IR-M-2": ("SS3", "SS1", "M", "fuel vapour removed by the exhaust fans"),
    "IR-E-1": ("SS4", "SS1", "E", "power to heaters, fans, blower, lights"),
    "IR-E-2": ("SS4", "SS2", "E", "power to door actuators, drive gearmotor, beacon, clamp, threshold heaters"),
    "IR-E-3": ("SS4", "SS3", "E", "power to pump, heated pump cabinet, dispenser"),
    "IR-E-4/SS5": ("SS4", "SS5", "E", "UPS-backed low-voltage power"),
    "IR-E-4/SS6": ("SS4", "SS6", "E", "UPS-backed low-voltage power"),
    "IR-E-4/SC": ("SS4", "SC", "E", "UPS-backed low-voltage power"),
    "IR-E-5": ("SS1", "SS2", "E", "heat from the hall and heated slab to the platform and airlock"),
}
IF_TYPE = {"I": "Information", "S": "Spatial", "M": "Material", "E": "Energy"}


def if_name(k):
    base, _, tgt = k.partition("/")
    return f"{base} {IFACES[k][3]}" + (f" (to {tgt})" if tgt else "")


# ============================================================== 5 PHYSICAL ARCHITECTURE
# node tree: key: (name, parent (None = top node, realises the LC of the same key), trace / description)
NODES = {
    "SS1": ("SS1 Heated Shelter", None, "CAD folder SS1_Heated_Shelter; Simulink Thermal Model"),
    "shell": ("Hangar Shell", "SS1", "Hall / bay, battery room behind fire wall. T4_SS1_Hangar_Shell"),
    "roof": ("Roof (with snow load)", "SS1", "T4_SS1_Roof, T4_SS1_Roof_Snow"),
    "roofunits": ("Roof Units", "SS1", "Heating and ventilation units. T4_SS1_Roof_Units"),
    "heaters": ("Bay Heaters", "SS1", "Simulink Thermal Model: heaters"),
    "slab": ("Heated Floor Slab", "SS1", "T4_SITE_Floor_Slab; Thermal Model: floors"),
    "exfans": ("Exhaust Fans and Vapour Alarms", "SS1", "Ex room. Trade slide; H-05"),
    "lamps": ("Wall Lamps, Windows, Trim", "SS1", "T4_SS1_Wall_Lamps, _Windows_Lit, _Trim"),
    "blower": ("De-icing Blower", "SS1", "run_turnaround_full.m (H-04)"),
    "SS2": ("SS2 Securing Mechanism", None, "CAD folder SS2_Securing_Mechanism; Simulink Shelter Mechanics"),
    "SS2.1": ("SS2.1 Landing Aid", "SS2", "SS2.1_Landing_Aid; Simulink UAV and Landing Aid"),
    "beacon": ("IR Laser Beacon", "SS2.1", "On the platform. T4_SS2-1_Laser_Beam"),
    "rtkant": ("RTK Base Antenna on Heated Mast", "SS2.1", "Shelter roof. New part"),
    "rtkrx": ("RTK Base Receiver", "SS2.1", "Inside the shelter. New part"),
    "rtkradio": ("RTK Correction Radio", "SS2.1", "New part"),
    "decklights": ("Deck Lights, Apron Edge Lights", "SS2.1", "T4_SS2-1_Deck_Lights, _Apron_Edge_Lights"),
    "windsock": ("Windsock and Mast", "SS2.1", "T4_SITE_Windsock, _Windsock_Mast"),
    "SS2.2": ("SS2.2 Platform and Haul", "SS2", "SS2.2_Platform_and_Haul; video T4_SS2-2_Haul_Mechanism"),
    "chassis": ("Platform Chassis", "SS2.2", "5 x 5 m deck, carries load cells. T4_SS2-2_Platform_Chassis"),
    "wheels": ("Wheels FL, FR, RL, RR", "SS2.2", "T4_SS2-2_Wheel_FL/FR/RL/RR"),
    "rails": ("Rails", "SS2.2", "T4_SS2-2_Rails"),
    "gearmotor": ("Drive Gearmotor", "SS2.2", "DC motor, brake, gearbox. T4_SS2-2_Drive_Gearmotor"),
    "capstan": ("Capstan Drum", "SS2.2", "T4_SS2-2_Capstan_Drum"),
    "rope": ("Rope Loop, Rope Channel", "SS2.2", "T4_SS2-2_Rope_Loop, _Rope_Channel"),
    "pulley": ("Return Pulley, Pulley Bracket", "SS2.2", "T4_SS2-2_Return_Pulley, _Pulley_Bracket"),
    "possensor": ("Platform Position Sensor", "SS2.2", "Simulink: platform position"),
    "SS2.3": ("SS2.3 Airlock and Doors", "SS2", "SS2.3_Airlock_and_Doors"),
    "walls": ("Walls Bay Airlock", "SS2.3", "9.5 m airlock. T4_SS2-3_Walls_Bay_Airlock"),
    "doorED": ("Door Outer (ED)", "SS2.3", "Top-hinged. T4_SS2-3_Door_Outer, _DoorFrame_ED"),
    "actED": ("Outer Door Actuators L/R", "SS2.3", "Lead-screw: cylinder + rod. T4_SS2-3_ActCyl_ED_L/R, _ActRod_ED_L/R"),
    "thrED": ("Outer Door Seals, Threshold, Threshold Heater", "SS2.3",
              "T4_SS2-3_NotchSeals_ED, _Threshold_ED, _ThresholdHeater_ED"),
    "doorID": ("Door Inner (ID)", "SS2.3", "Top-hinged. T4_SS2-3_Door_Inner, _DoorFrame_ID"),
    "actID": ("Inner Door Actuators L/R", "SS2.3", "T4_SS2-3_ActCyl_ID_L/R, _ActRod_ID_L/R"),
    "thrID": ("Inner Door Seals, Threshold, Threshold Heater", "SS2.3",
              "T4_SS2-3_NotchSeals_ID, _Threshold_ID, _ThresholdHeater_ID"),
    "doorsens": ("Door Angle Sensors (ED, ID)", "SS2.3", "Simulink: door angles"),
    "SS2.4": ("SS2.4 Deck Clamp", "SS2", "Proposed, no CAD folder (hierarchy slide)"),
    "latch": ("Clamp Latch and Actuator", "SS2.4", ""),
    "cpower": ("Clamp Power Connector", "SS2.4", ""),
    "cdata": ("Clamp Data Connector (wired MAVLink)", "SS2.4", ""),
    "SS3": ("SS3 Fuel", None, "CAD folder SS3_Fuel"),
    "SS3.1": ("SS3.1 Storage", "SS3", ">= 25 m outside. SS3.1_Storage"),
    "tank": ("Tank 1500 L or 2 x 200 L Drums", "SS3.1", "Tank at Dikson, Sabetta. T4_SS3-1_Tank_1500L, _Tank_Skid, "
                                                      "_Tank_Fittings"),
    "pad": ("Bunded Pad, Fence and Bollards, Warning Sign", "SS3.1",
            "T4_SS3-1_Bunded_Pad, _Fence_Bollards, _Warning_Sign"),
    "pump": ("Pump EX50 and Suction, Heated Pump Cabinet", "SS3.1",
             "T4_SS3-1_Pump_EX50_and_Suction, _Pump_Cabinet_Heated"),
    "SS3.2": ("SS3.2 Transfer Line", "SS3", "SS3.2_Transfer_Line"),
    "pipe": ("Pipe Double-Walled, Pipe Supports", "SS3.2", "T4_SS3-2_Pipe_DoubleWalled, _Pipe_Supports"),
    "valves": ("Wall Entry Valves, Pipe Inside", "SS3.2", "T4_SS3-2_Wall_Entry_Valves, _Pipe_Inside"),
    "tray": ("Cable Tray F5", "SS3.2", "T4_SS3-2_Cable_Tray_F5"),
    "SS3.3": ("SS3.3 Dispenser", "SS3", "Wall dispenser in the hall. SS3.3_Dispenser"),
    "dispenser": ("Dispenser Cabinet and Internals", "SS3.3", "Meter, 10 l/min. T4_SS3-3_Dispenser_Cabinet, "
                                                            "_Dispenser_Internals"),
    "hose": ("Hose EN1360, Nozzle", "SS3.3", "T4_SS3-3_Hose_EN1360, _Nozzle"),
    "reel": ("Bonding Reel", "SS3.3", "F-05. T4_SS3-3_Bonding_Reel"),
    "estop": ("E-Stop", "SS3.3", "H-14. T4_SS3-3_EStop"),
    "SS4": ("SS4 Electrical Power", None, "No CAD parts yet. SS4_Electrical_Power/README; Simulink Power and Logging"),
    "gridconn": ("Grid Connection and Main Switchboard", "SS4", "<= 45 kW (SR-07)"),
    "genset": ("Standby Generator", "SS4", ""),
    "ups": ("UPS", "SS4", ""),
    "charger": ("Lift Battery Charger", "SS4", "Battery room"),
    "stock": ("Lift Battery Stock / Swap Station", "SS4", "E-01"),
    "SS5": ("SS5 System Check", None, "No separate CAD parts. SS5_System_Check/README"),
    "loadcells": ("Load Cells", "SS5", "In the Platform Chassis (P-04)"),
    "SS6": ("SS6 Communications and Records", None, "No CAD parts yet. SS6_Communications_Records/README"),
    "mainlink": ("Main Link Terminal", "SS6", "To control centre and hub (SR-09)"),
    "backuplink": ("Backup Link Terminal", "SS6", "SR-09"),
    "recstore": ("Turnaround Record Store", "SS6", "SR-05"),
    "SC": ("SC Station Control", None, "Simulink Mission Manager (Stateflow)"),
    "plc": ("Station Controller (PLC cabinet)", "SC", "Hosts Mission Manager, GO/NO-GO Logic, BIT Interface"),
    "hmi": ("Operator HMI", "SC", ""),
}
TOPS = [k for k, v in NODES.items() if v[1] is None]
# lifeline node -> behaviour carrying its scenario exchanges, where several are deployed on it
LIFE_BEH = {"plc": "b_mm", "roofunits": "b_fans", "recstore": "b_rec"}
# behaviour components: key: (name, deployed on node, functions, trace)
BEHAVIOURS = {
    "b_heat": ("Bay Heater Control", "roofunits", ["F7.1", "F7.2", "F7.5"], "Climate controller"),
    "b_fans": ("Exhaust Fan Control", "roofunits", ["F3.5"], "H-05"),
    "b_blower": ("De-icing Control", "blower", ["F7.4"], "run_turnaround_full.m (H-04)"),
    "b_thr": ("Threshold Heater Control", "thrED", ["F7.3"], "Both door thresholds"),
    "b_beacon": ("Beacon Control", "beacon", ["F1.3a"], ""),
    "b_rtk": ("RTK Base Processing", "rtkrx", ["F1.3b"], ""),
    "b_touch": ("Touchdown Detection", "chassis", ["F1.4"], ""),
    "b_drive": ("Platform Drive Control", "gearmotor", ["F1.2", "F1.5", "F6.1"], "Simulink Shelter Mechanics"),
    "b_doorID": ("Inner Door Control", "actID", ["F1.1a"], "Simulink Shelter Mechanics"),
    "b_doorED": ("Outer Door Control", "actED", ["F1.1b"], "Simulink Shelter Mechanics"),
    "b_latch": ("Clamp Latch Control", "latch", ["F2.1", "F6.2"], ""),
    "b_conn": ("Clamp Connection", "cdata", ["F2.2"], "Power and data connectors"),
    "b_swap": ("Lift Battery Swap", "stock", ["F3.1", "F8.4"], "E-01"),
    "b_charge": ("Lift Battery Charging", "charger", ["F3.2"], ""),
    "b_store": ("Fuel Storage", "tank", ["F3.3"], ""),
    "b_disp": ("Dispenser Control", "dispenser", ["F3.4"], "10 l/min meter"),
    "b_mass": ("Mass and CG Measurement", "loadcells", ["F5.1"], "P-04"),
    "b_bit": ("Built-in Test Interface", "plc", ["F5.2"], "MAVLink via clamp"),
    "b_check": ("Operator Inspection Checklist", "hmi", ["F5.3"], "HMI"),
    "b_gonogo": ("GO/NO-GO Logic", "plc", ["F5.4", "F6.3"], ""),
    "b_load": ("Load Manager", "gridconn", ["F8.1"], "Keeps peak <= 45 kW; Simulink Power and Logging"),
    "b_gen": ("Generator Control", "genset", ["F8.2"], ""),
    "b_ups": ("UPS Control", "ups", ["F8.3"], ""),
    "b_link": ("Link Switch-over", "mainlink", ["F9.1"], "<= 60 s (SR-09)"),
    "b_rec": ("Record Keeping", "recstore", ["F9.2"], "SR-05"),
    "b_log": ("Flight Log Download", "recstore", ["F9.3"], "SR-05"),
    "b_mm": ("Mission Manager", "plc", ["F10.1", "F10.2"], "Simulink Mission Manager chart: 14 phases, door "
                                                          "interlock"),
}


def top_of(n):
    while NODES[n][1] is not None:
        n = NODES[n][1]
    return n


# PA functions: each LA function, but F1.3 is split in two
PA_SPLIT = {"F1.1": [("F1.1a", "F1.1a Open/close inner door"), ("F1.1b", "F1.1b Open/close outer door")],
            "F1.3": [("F1.3a", "F1.3a Emit IR beacon signal"), ("F1.3b", "F1.3b Send RTK corrections")]}
# PA exchanges that differ from LA (keyed by the SA exchange and LA hop): list of (from PF, to PF, name)
PA_X_OVERRIDE = {
    ("FE2", 0): [("F1.3a", "U1", "IR beacon signal"), ("F1.3b", "U1", "RTK corrections")],
    ("FE21", 0): [("F1.2", "F1.3a", "platform at landing spot (beacon on)")],
    ("FE48", 0): [("SG1", "F1.3b", "GNSS signals (RTK base)")],
    ("FE18a", 0): [("F10.1", "F1.1a", "inner door commands"), ("F10.1", "F1.1b", "outer door commands")],
    ("FE20", 0): [("F1.1b", "F1.2", "airlock open")],
    ("FE43", 0): [("F10.2", "F1.1a", "interlock permit inner door"), ("F10.2", "F1.1b", "interlock permit outer door")],
}
# 5.1 actors: parts shown inside them
ACTOR_PARTS = {
    "uav": [("u_airframe", "Airframe"), ("u_booms", "Booms and Motors"), ("u_props", "Propellers"),
            ("u_fc", "Flight Controller (MAVLink)"), ("u_irdet", "IR Laser-Beacon Detector"), ("u_rover", "RTK Rover"),
            ("u_batt", "Lift Battery"), ("u_tank", "Fuel Tank"), ("u_parcel", "Parcel Bay")],
    "cc": [("cc_plan", "Mission Planning"), ("cc_c2", "C2 Station"), ("cc_arch", "Record Archive")],
}
ACTOR_DESC = {"uav": "35 kg (90 kg future). REF_UAV_Mitsubishi_SE-VTOL; Simulink UAV and Landing Aid.",
              "op": "IDEF0 mechanism."}
# 5.2 physical links: (name, end a, end b). Node keys, actor keys or actor part keys.
PLINKS = [
    ("PL-power-grid", "grid", "gridconn"),
    ("PL-power-bus heaters", "gridconn", "heaters"), ("PL-power-bus roof units", "gridconn", "roofunits"),
    ("PL-power-bus blower", "gridconn", "blower"), ("PL-power-bus drive", "gridconn", "gearmotor"),
    ("PL-power-bus outer door", "gridconn", "actED"), ("PL-power-bus inner door", "gridconn", "actID"),
    ("PL-power-bus pump", "gridconn", "pump"), ("PL-power-bus dispenser", "gridconn", "dispenser"),
    ("PL-power-bus charger", "gridconn", "charger"), ("PL-power-bus UPS", "gridconn", "ups"),
    ("PL-standby-power", "genset", "gridconn"),
    ("PL-power-bus UPS controller", "ups", "plc"), ("PL-power-bus UPS main link", "ups", "mainlink"),
    ("PL-field-bus inner door", "plc", "actID"), ("PL-field-bus outer door", "plc", "actED"),
    ("PL-field-bus drive", "plc", "gearmotor"), ("PL-field-bus door sensors", "plc", "doorsens"),
    ("PL-field-bus position", "plc", "possensor"), ("PL-field-bus load cells", "plc", "loadcells"),
    ("PL-field-bus clamp", "plc", "latch"), ("PL-field-bus roof units", "plc", "roofunits"),
    ("PL-field-bus blower", "plc", "blower"), ("PL-field-bus dispenser", "plc", "dispenser"),
    ("PL-field-bus beacon", "plc", "beacon"), ("PL-field-bus switchboard", "plc", "gridconn"),
    ("PL-rope drum", "capstan", "rope"), ("PL-rope platform", "rope", "chassis"),
    ("PL-rail", "wheels", "rails"),
    ("PL-clamp latch", "latch", "u_airframe"), ("PL-clamp power", "cpower", "u_batt"),
    ("PL-clamp data", "cdata", "u_fc"),
    ("PL-IR", "beacon", "u_irdet"), ("PL-RTK-radio", "rtkradio", "u_rover"),
    ("PL-RTK-cable", "rtkant", "rtkrx"), ("PL-RTK-cable radio", "rtkrx", "rtkradio"),
    ("PL-fuel delivery", "fuel", "tank"), ("PL-fuel tank-pump", "tank", "pump"), ("PL-fuel pump-pipe", "pump", "pipe"),
    ("PL-fuel pipe-valves", "pipe", "valves"), ("PL-fuel valves-dispenser", "valves", "dispenser"),
    ("PL-fuel dispenser-hose", "dispenser", "hose"), ("PL-fuel hose-UAV", "hose", "u_tank"),
    ("PL-bonding", "reel", "u_airframe"),
    ("PL-main-link", "mainlink", "sat"), ("PL-backup-link", "backuplink", "sat"), ("PL-satellite-CC", "sat", "cc_c2"),
    ("PL-LAN HMI", "plc", "hmi"), ("PL-LAN record store", "plc", "recstore"), ("PL-LAN main link", "plc", "mainlink"),
    ("PL-LAN backup link", "plc", "backuplink"),
    ("PL-HMI touch panel", "op", "hmi"),
]
# spatial interfaces as PA constraints between two nodes (5.2)
PA_SPATIAL = [("IR-S-1", "walls", "shell"), ("IR-S-2", "tank", "shell"), ("IR-S-3", "stock", "shell"),
              ("IR-S-4", "rtkant", "roof"), ("IR-S-5", "mainlink", "roof"), ("IR-S-6", "loadcells", "chassis"),
              ("ER-S-1", "chassis", "uav"), ("ER-S-2", "walls", "uav")]

# ============================================================== 6 EXCHANGE SCENARIOS (PA, on SC-1)
# lifelines: short: component key (node, behaviour or actor)
# rows: ("msg", from, to, message, component exchange, LA interfaces it realises)   ("tag", name) names the last msg
#       ("state", lifeline, state index)   ("guard", text) applies to the next message
#       ("dur", label, from tag, to tag)   ("open", operator, [operand guards])  ("next",)  ("close",)
# ES-1 (recover) and ES-2 (service, check, release) split into nine scenarios on SC-1
ES_NOTES = {"ES-1e Into the bay": "call -> UAV in bay ~ 4.3 min"}
ES_SCEN = {
    'ES-1a Call and open the airlock': (
        {'CC': 'cc', 'LNK': 'mainlink', 'MM': 'b_mm', 'ID': 'actID', 'PD': 'gearmotor'},
        [
            ('msg', 'CC', 'LNK', '1 turnaround order', 'ER-I-1 order to station', ['ER-I-1']),
            ('tag', 'm1'),
            ('state', 'MM', 0),
            ('msg', 'LNK', 'MM', '2 turnaround order', 'IR-I-1 order to Mission Manager', ['IR-I-1']),
            ('state', 'MM', 1),
            ('guard', 'outer door closed (DR-INT)'),
            ('msg', 'MM', 'ID', '3 open inner door', 'IR-I-2 inner door commands', ['IR-I-2']),
            ('tag', 'm3'),
            ('msg', 'ID', 'MM', '4 inner door fully open', 'IR-I-3 inner door feedback', ['IR-I-3']),
            ('tag', 'm4'),
            ('dur', '13.3 s', 'm3', 'm4'),
            ('state', 'MM', 2),
            ('msg', 'MM', 'PD', '5 move platform bay -> airlock', 'IR-I-2 platform commands', ['IR-I-2']),
            ('tag', 'm5'),
            ('msg', 'PD', 'MM', '6 platform stopped at airlock (16.7 m)', 'IR-I-3 platform feedback', ['IR-I-3']),
            ('tag', 'm6'),
            ('dur', '37.1 s', 'm5', 'm6'),
            ('state', 'MM', 3),
            ('msg', 'MM', 'ID', '7 close inner door', 'IR-I-2 inner door commands', ['IR-I-2']),
            ('tag', 'm7'),
            ('msg', 'ID', 'MM', '8 inner door fully closed', 'IR-I-3 inner door feedback', ['IR-I-3']),
            ('tag', 'm8'),
            ('dur', '12.5 s', 'm7', 'm8'),
        ]),
    'ES-1b Platform out, ready to land': (
        {'MM': 'b_mm', 'ED': 'actED', 'PD': 'gearmotor', 'LB': 'beacon', 'LNK': 'mainlink', 'CC': 'cc'},
        [
            ('state', 'MM', 4),
            ('guard', 'inner door closed (DR-INT interlock)'),
            ('msg', 'MM', 'ED', '9 open outer door', 'IR-I-2 outer door commands', ['IR-I-2']),
            ('tag', 'm9'),
            ('msg', 'ED', 'MM', '10 outer door fully open', 'IR-I-3 outer door feedback', ['IR-I-3']),
            ('tag', 'm10'),
            ('dur', '13.3 s', 'm9', 'm10'),
            ('state', 'MM', 5),
            ('msg', 'MM', 'PD', '11 extend platform to landing spot', 'IR-I-2 platform commands', ['IR-I-2']),
            ('tag', 'm11'),
            ('msg', 'PD', 'MM', '12 platform at landing spot (27.0 m)', 'IR-I-3 platform feedback', ['IR-I-3']),
            ('tag', 'm12'),
            ('dur', '37.1 s', 'm11', 'm12'),
            ('msg', 'MM', 'LB', '13 beacon on', 'IR-I-2 beacon commands', ['IR-I-2']),
            ('msg', 'MM', 'LNK', '14 station ready for landing', 'IR-I-8 phase status', ['IR-I-8']),
            ('msg', 'LNK', 'CC', '14 station ready for landing', 'ER-I-2 status to control centre', ['ER-I-2']),
        ]),
    'ES-1c Landing': (
        {'RTK': 'rtkrx', 'LB': 'beacon', 'UAV': 'uav', 'LC': 'loadcells', 'MM': 'b_mm', 'LNK': 'mainlink', 'CC': 'cc'},
        [
            ('state', 'MM', 6),
            ('msg', 'RTK', 'UAV', '15 RTK corrections (continuous)', 'ER-I-3 RTK corrections', ['ER-I-3']),
            ('msg', 'LB', 'UAV', '16 IR beacon signal (continuous)', 'ER-I-3 IR beacon signal', ['ER-I-3']),
            ('open', 'ALT', ['approach stable at 4 m decision height', '3 go-arounds or blizzard']),
            ('msg', 'UAV', 'LC', '17a touchdown on deck', 'ER-S-1 touchdown on deck', []),
            ('tag', 'm17a'),
            ('msg', 'LC', 'MM', '18a UAV landed', 'IR-I-4 UAV landed, mass and CG', ['IR-I-4']),
            ('tag', 'm18a'),
            ('dur', '21.4 s', 'm17a', 'm18a'),
            ('next',),
            ('msg', 'UAV', 'CC', '17c divert notice', 'C2 link go-around / divert', []),
            ('msg', 'CC', 'LNK', '18c cancel landing', 'ER-I-1 order to station', ['ER-I-1']),
            ('msg', 'LNK', 'MM', '18c cancel landing', 'IR-I-1 order to Mission Manager', ['IR-I-1']),
            ('close',),
            ('msg', 'MM', 'LB', '19 beacon off', 'IR-I-2 beacon commands', ['IR-I-2']),
        ]),
    'ES-1d Secure and retract': (
        {'MM': 'b_mm', 'DC': 'latch', 'UAV': 'uav', 'PD': 'gearmotor', 'ED': 'actED'},
        [
            ('state', 'MM', 7),
            ('msg', 'MM', 'DC', '20 close clamp', 'IR-I-2 clamp commands', ['IR-I-2']),
            ('tag', 'm20'),
            ('msg', 'DC', 'UAV', '21 latch + clamp power + wired MAVLink', 'ER-S-1 latch, ER-E-2 power, ER-I-4 MAVLink', ['ER-E-2', 'ER-I-4']),
            ('msg', 'DC', 'MM', '22 clamp latched, power and data connected', 'IR-I-3 clamp feedback', ['IR-I-3']),
            ('tag', 'm22'),
            ('dur', '10.0 s', 'm20', 'm22'),
            ('state', 'MM', 8),
            ('msg', 'MM', 'PD', '23 retract platform to airlock', 'IR-I-2 platform commands', ['IR-I-2']),
            ('tag', 'm23'),
            ('msg', 'PD', 'MM', '24 platform stopped at airlock', 'IR-I-3 platform feedback', ['IR-I-3']),
            ('tag', 'm24'),
            ('dur', '37.1 s', 'm23', 'm24'),
            ('state', 'MM', 9),
            ('msg', 'MM', 'ED', '25 close outer door', 'IR-I-2 outer door commands', ['IR-I-2']),
            ('tag', 'm25'),
            ('msg', 'ED', 'MM', '26 outer door fully closed', 'IR-I-3 outer door feedback', ['IR-I-3']),
            ('tag', 'm26'),
            ('dur', '12.5 s', 'm25', 'm26'),
        ]),
    'ES-1e Into the bay': (
        {'MM': 'b_mm', 'ID': 'actID', 'PD': 'gearmotor', 'LNK': 'mainlink', 'CC': 'cc'},
        [
            ('state', 'MM', 10),
            ('guard', 'outer door closed (DR-INT interlock)'),
            ('msg', 'MM', 'ID', '27 open inner door', 'IR-I-2 inner door commands', ['IR-I-2']),
            ('tag', 'm27'),
            ('msg', 'ID', 'MM', '28 inner door fully open', 'IR-I-3 inner door feedback', ['IR-I-3']),
            ('tag', 'm28'),
            ('dur', '13.3 s', 'm27', 'm28'),
            ('state', 'MM', 11),
            ('msg', 'MM', 'PD', '29 move platform airlock -> bay', 'IR-I-2 platform commands', ['IR-I-2']),
            ('tag', 'm29'),
            ('msg', 'PD', 'MM', '30 platform stopped in bay', 'IR-I-3 platform feedback', ['IR-I-3']),
            ('tag', 'm30'),
            ('dur', '37.1 s', 'm29', 'm30'),
            ('state', 'MM', 12),
            ('msg', 'MM', 'ID', '31 close inner door', 'IR-I-2 inner door commands', ['IR-I-2']),
            ('tag', 'm31'),
            ('msg', 'ID', 'MM', '32 inner door fully closed', 'IR-I-3 inner door feedback', ['IR-I-3']),
            ('tag', 'm32'),
            ('dur', '12.5 s', 'm31', 'm32'),
            ('state', 'MM', 13),
            ('msg', 'MM', 'LNK', '33 UAV in bay', 'IR-I-8 phase status', ['IR-I-8']),
            ('msg', 'LNK', 'CC', '33 UAV in bay', 'ER-I-2 status to control centre', ['ER-I-2']),
            ('tag', 'm33'),
        ]),
    'ES-2a De-ice and self-test': (
        {'OP': 'op', 'BLW': 'blower', 'UAV': 'uav', 'MM': 'b_mm', 'CDC': 'cdata', 'REC': 'recstore', 'HMI': 'hmi'},
        [
            ('open', 'OPT', ['UAV iced (~30 %)']),
            ('msg', 'OP', 'BLW', '1 de-ice and dry', 'operator starts blower', ['IR-I-9']),
            ('tag', 'd1'),
            ('msg', 'BLW', 'UAV', '1 warm air: de-ice and dry', 'ER-E-3 heat to UAV', ['ER-E-3']),
            ('tag', 'd2'),
            ('dur', '3 / 6 / 10 min (H-04)', 'd1', 'd2'),
            ('close',),
            ('msg', 'MM', 'CDC', '2 BIT request (MAVLink)', 'IR-I-5 MAVLink pass-through', ['IR-I-5']),
            ('tag', 'b1'),
            ('msg', 'CDC', 'UAV', '2 BIT request (MAVLink)', 'ER-I-4 wired MAVLink', ['ER-I-4']),
            ('msg', 'UAV', 'CDC', '3 BIT result, flight log', 'ER-I-4 wired MAVLink (UAV side)', ['ER-I-4']),
            ('msg', 'CDC', 'MM', '3 BIT result, flight log', 'IR-I-5 MAVLink pass-through (station side)', ['IR-I-5']),
            ('msg', 'MM', 'REC', '4 flight log', 'IR-I-7 flight log for the record', ['IR-I-7']),
            ('msg', 'OP', 'HMI', '5 inspection result', 'ER-I-5 operator input', ['ER-I-5']),
            ('tag', 'b2'),
            ('dur', '4 / 6 / 10 min with inspection', 'b1', 'b2'),
        ]),
    'ES-2b Energy and parcel': (
        {'OP': 'op', 'CHG': 'charger', 'UAV': 'uav', 'DSP': 'dispenser', 'MM': 'b_mm', 'FAN': 'roofunits'},
        [
            ('msg', 'CHG', 'OP', '6 charged lift battery', 'ER-M-2 charged lift battery (to operator)', ['ER-M-2']),
            ('tag', 'e1'),
            ('msg', 'OP', 'UAV', '7 install lift battery', 'ER-M-2 lift battery installed', ['ER-M-2']),
            ('msg', 'OP', 'CHG', '8 removed lift battery', 'ER-M-3 removed lift battery', ['ER-M-3']),
            ('tag', 'e2'),
            ('dur', '2 / 3.5 / 5 min (E-01)', 'e1', 'e2'),
            ('open', 'OPT', ['medical mission']),
            ('msg', 'OP', 'UAV', '9 load parcel (1 / 2 / 4 min)', 'ER-M-4 medicine parcel', ['ER-M-4']),
            ('close',),
            ('msg', 'OP', 'DSP', '10 bond and connect nozzle', 'operator connects bonding reel', []),
            ('tag', 'f1'),
            ('msg', 'DSP', 'UAV', '10 static bonding', 'ER-E-4 static bonding', ['ER-E-4']),
            ('tag', 'f2'),
            ('dur', '1 / 2 / 3 min', 'f1', 'f2'),
            ('guard', 'bonded, E-Stop released (H-14)'),
            ('msg', 'DSP', 'UAV', '11 fuel (5-20 l at 10 l/min)', 'ER-M-1 fuel', ['ER-M-1']),
            ('msg', 'MM', 'FAN', '12 vent (0.5 / 1 / 2 min)', 'IR-I-9 exhaust fan command', ['IR-I-9']),
        ]),
    'ES-2c Check and decide': (
        {'LC': 'loadcells', 'MM': 'b_mm', 'OP': 'op', 'HMI': 'hmi', 'LNK': 'mainlink', 'CC': 'cc'},
        [
            ('msg', 'LC', 'MM', '13 mass and CG (0.5 / 1 / 2 min)', 'IR-I-4 UAV landed, mass and CG', ['IR-I-4']),
            ('msg', 'OP', 'HMI', '14 GO / NO-GO decision', 'ER-I-5 operator input', ['ER-I-5']),
            ('msg', 'HMI', 'MM', '14 GO / NO-GO decision', 'IR-I-6 GO / NO-GO', ['IR-I-6']),
            ('open', 'ALT', ['GO', 'NO-GO (~5 %), SR-03']),
            ('msg', 'MM', 'LNK', '15a readiness GO', 'IR-I-8 phase status', ['IR-I-8']),
            ('msg', 'LNK', 'CC', '15a readiness GO', 'ER-I-2 status to control centre', ['ER-I-2']),
            ('msg', 'CC', 'LNK', '16a launch authorisation (1 / 3 / 8 min for 14-16a)', 'ER-I-1 order to station', ['ER-I-1']),
            ('msg', 'LNK', 'MM', '16a launch authorisation', 'IR-I-1 order to Mission Manager', ['IR-I-1']),
            ('next',),
            ('msg', 'MM', 'LNK', '15b NO-GO, UAV held in bay', 'IR-I-8 phase status', ['IR-I-8']),
            ('msg', 'LNK', 'CC', '15b NO-GO, UAV held in bay', 'ER-I-2 status to control centre', ['ER-I-2']),
            ('close',),
        ]),
    'ES-2d Release and report': (
        {'MM': 'b_mm', 'ID': 'actID', 'PD': 'gearmotor', 'ED': 'actED', 'CLA': 'latch', 'UAV': 'uav', 'CC': 'cc', 'REC': 'recstore', 'LNK': 'mainlink'},
        [
            ('msg', 'MM', 'ID', '17a release: inner door open / close (guards as ES-1)', 'IR-I-2 inner door commands', ['IR-I-2']),
            ('tag', 'r1'),
            ('msg', 'MM', 'PD', '17a release: platform to airlock, platform out', 'IR-I-2 platform commands', ['IR-I-2']),
            ('msg', 'MM', 'ED', '17a release: outer door open', 'IR-I-2 outer door commands', ['IR-I-2']),
            ('tag', 'r2'),
            ('dur', '~ 1.9 min', 'r1', 'r2'),
            ('msg', 'MM', 'CLA', '18a open clamp (releases ER-S-1)', 'IR-I-2 clamp commands', ['IR-I-2']),
            ('msg', 'UAV', 'CC', '19a run-up, take-off (1 / 2 / 4 min)', 'C2 link take-off report', []),
            ('msg', 'REC', 'LNK', '20 turnaround record + flight log (SR-05)', 'SS6 record to link terminal', []),
            ('msg', 'LNK', 'CC', '20 turnaround record + flight log', 'ER-I-2 status to control centre', ['ER-I-2']),
        ]),
}


def _check():
    for k, (a, b, n, ifs, via) in SA_X.items():
        assert a in FUNCS and b in FUNCS, k
        assert len(ifs) == len(via) + 1, k
        path = [a] + via + [b]
        for (x, y), i in zip(zip(path, path[1:]), ifs):
            if i is None:
                continue
            s, t, typ, _ = IFACES[i]
            assert typ != "S", (k, i)
            assert {LA_OWNER[x], LA_OWNER[y]} == {s, t}, (k, i, LA_OWNER[x], LA_OWNER[y], s, t)
    assert len(set(FC1)) == len(FC1)
    for a, b in zip(FC1, FC1[1:]):
        assert any(v[0] == a and v[1] == b for v in SA_X.values()), (a, b)
    for k, (n, node, fs, _) in BEHAVIOURS.items():
        assert node in NODES, k
    allpf = [f for v in BEHAVIOURS.values() for f in v[2]]
    assert len(allpf) == len(set(allpf))
    sysf = [k for k, v in FUNCS.items() if v[0] == "sys"]
    want = [x for f in sysf for x in ([s for s, _ in PA_SPLIT[f]] if f in PA_SPLIT else [f])]
    assert sorted(allpf) == sorted(want), set(want) ^ set(allpf)
    names = [v[0] for v in NODES.values()] + [v[0] for v in BEHAVIOURS.values()]
    assert len(names) == len(set(names))
    for lst, rows in ES_SCEN.values():
        for r in rows:
            if r[0] == "msg":
                assert r[1] in lst and r[2] in lst, r


_check()

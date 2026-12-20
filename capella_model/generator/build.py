"""Fill an empty Capella 7.1 project (from make_skeleton.py) with the T4 Turnaround Station model (OA, SA, LA, PA,
exchange scenarios) and add the diagram shells to the .aird (Capella's refresh draws them, layout.py places them).
Usage: python build.py <path/to/Project.aird>
"""
import os
import sys
import uuid
from collections import namedtuple
from html import escape

from lxml import etree

import diagrams as D
from data import *  # noqa: F401,F403

AIRD = sys.argv[1]
CAPF = AIRD[:-5] + ".capella"
CF = os.path.basename(CAPF)
XSI = "{http://www.w3.org/2001/XMLSchema-instance}type"
C = "org.polarsys.capella.core.data."

tree = etree.parse(CAPF, etree.XMLParser(remove_blank_text=True))
ROOT = tree.getroot()
Obj = namedtuple("Obj", "name xtype uuid")


def T(s):
    return C + s


def uid():
    return str(uuid.uuid4())


def html(t):
    return f"<p>{escape(t)}</p>"


def ref(e):
    return "#" + e.get("id")


def refs(es):
    return " ".join(ref(e) for e in es)


def find(xtype, name=None):
    for e in ROOT.iter():
        if e.get(XSI) == T(xtype) and (name is None or e.get("name") == name):
            return e
    raise KeyError(xtype, name)


def add(parent, tag, xtype, name=None, desc=None, **attrs):
    e = etree.SubElement(parent, tag)
    e.set(XSI, T(xtype))
    e.set("id", uid())
    if name is not None:
        e.set("name", name)
    if desc:
        e.set("description", html(desc))
    for k, v in attrs.items():
        if v is not None:
            e.set(k, v)
    return e


def link(parent, tag, xtype, target, **attrs):
    return add(parent, tag, xtype, targetElement=ref(target), sourceElement=ref(parent), **attrs)


def obj(e):
    return Obj(e.get("name"), e.get(XSI), e.get("id"))


def prop(e, name, value):
    add(e, "ownedPropertyValues", "capellacore:StringPropertyValue", name=name, value=value)


def constraint(owner, name, text, constrained, desc=None):
    c = add(owner, "ownedConstraints", "capellacore:Constraint", name, desc,
            constrainedElements=refs(constrained) if constrained else None)
    spec = add(c, "ownedSpecification", "information.datavalue:OpaqueExpression")
    etree.SubElement(spec, "bodies").text = text
    etree.SubElement(spec, "languages").text = "capella:linkedText"
    return c


PART = {}  # component/entity id -> its Part

# ================================================================ 1 OPERATIONAL ANALYSIS
oa = find("oa:OperationalAnalysis")
oa.set("description", html("Stakeholder Value Network of the T4 UAV Turnaround Station (guide section 1). Requests "
                           "come in through the control centre; the service goes out through the UAV."))
entpkg = find("oa:EntityPkg")
rootact = find("oa:OperationalActivity", "Root Operational Activity")
oacap = find("oa:OperationalCapabilityPkg")
E = {}


def entity(parent, part_parent, part_tag, key, name, desc, actor):
    e = add(parent, "ownedEntities", "oa:Entity", name, desc, **({"actor": "true", "human": "true"} if actor else {}))
    PART[e.get("id")] = add(part_parent, part_tag, "cs:Part", name, abstractType=ref(e))
    E[key] = e
    return e


for g, (gname, gdesc) in GROUPS.items():
    entity(entpkg, entpkg, "ownedParts", g, gname, gdesc, False)
for k, (name, grp, actor, desc) in ENTITIES.items():
    entity(E[grp], E[grp], "ownedFeatures", k, name, desc, actor)
A = {}
for k, (own, name) in ACTIVITIES.items():
    A[k] = add(rootact, "ownedFunctions", "oa:OperationalActivity", name)
    link(E[own], "ownedFunctionalAllocation", "fa:ComponentFunctionalAllocation", A[k])
OX = {}
for vid, a, b, label, typ in FLOWS:
    OX[vid] = add(rootact, "ownedFunctionalExchanges", "fa:FunctionalExchange", f"{vid} {label}",
                  f"Value flow {vid}, type {typ}.", target=ref(A[b]), source=ref(A[a]))
    prop(OX[vid], "Flow type", typ)
OC = {}
for k, (name, who) in OCAPS.items():
    oc = OC[k] = add(oacap, "ownedOperationalCapabilities", "oa:OperationalCapability", f"{k} {name}")
    for e in who:
        add(oc, "ownedEntityOperationalCapabilityInvolvements", "oa:EntityOperationalCapabilityInvolvement",
            involved=ref(E[e]))
    for ak, (own, _) in ACTIVITIES.items():
        if own in who:
            add(oc, "ownedAbstractFunctionAbstractCapabilityInvolvements",
                "interaction:AbstractFunctionAbstractCapabilityInvolvement", involved=ref(A[ak]))
for a, b in OC_INCLUDES:
    add(OC[a], "includes", "interaction:AbstractCapabilityInclude", included=ref(OC[b]))
NEED = {}
for nid, ent, text, leads in NEEDS:
    who = (ENTITIES.get(ent) or GROUPS.get(ent))[0]
    NEED[nid] = constraint(oa, f"{nid} {text}", f"{who}: {text}", [E[ent]],
                           f"Stakeholder need (draft from the SVN, guide 2.3). Leads to {leads}.")
    prop(NEED[nid], "Leads to", leads)

# ================================================================ 2 SYSTEM ANALYSIS
sa = find("ctx:SystemAnalysis")
sa.set("description", html("The T4 Turnaround Station as the system of interest, its actors, mission, capabilities, "
                           "functions, exchanges, requirements (as constraints) and the Mission Manager states."))
scpkg = find("ctx:SystemComponentPkg")
SYS = find("ctx:SystemComponent", "System")
SYS.set("name", SYSTEM_NAME); SYS.set("description", html(SYSTEM_DESC))
syspart = find("cs:Part", "System"); syspart.set("name", SYSTEM_NAME)
PART[SYS.get("id")] = syspart
link(SYS, "ownedComponentRealizations", "cs:ComponentRealization", E["station"])
ACT = {}
for k, (name, human, realised, desc) in SA_ACTORS.items():
    a = ACT[k] = add(scpkg, "ownedSystemComponents", "ctx:SystemComponent", name, desc, actor="true",
                     **({"human": "true"} if human else {}))
    PART[a.get("id")] = add(scpkg, "ownedParts", "cs:Part", name, abstractType=ref(a))
    if realised:
        link(a, "ownedComponentRealizations", "cs:ComponentRealization", E[realised])


def comp(k):
    return SYS if k == "sys" else ACT[k]


rootf = find("ctx:SystemFunction", "Root System Function")
F0F = add(rootf, "ownedFunctions", "ctx:SystemFunction", F0[0], F0[1])
link(F0F, "ownedFunctionRealizations", "fa:FunctionRealization", A["a_turn"])
GF = {g: add(F0F, "ownedFunctions", "ctx:SystemFunction", n, d) for g, (n, d) in FGROUPS.items()}
F = {}
for k, (own, grp, name, desc, caps) in FUNCS.items():
    F[k] = add(GF[grp] if grp else rootf, "ownedFunctions", "ctx:SystemFunction", name, desc or None)
    link(comp(own), "ownedFunctionalAllocation", "fa:ComponentFunctionalAllocation", F[k])
OA_REAL = {"CC1": ["a_order"], "CC2": ["a_auth"], "CC3": ["a_archive"], "CC4": ["a_fly"], "U1": ["a_mission"],
           "U2": ["a_mission"], "F4.1": ["a_service"], "OP2": ["a_service"], "F9.2": ["a_report"],
           "PG1": ["a_power"], "FS1": ["a_fuel"], "MS1": ["a_med"], "SG1": ["a_c2", "a_pos"]}
for k, acts in OA_REAL.items():
    for a in acts:
        link(F[k], "ownedFunctionRealizations", "fa:FunctionRealization", A[a])

PINS, PORTS = {}, {}


def pin(fe, kind, base):
    n = PINS.get((fe.get("id"), base), 0) + 1
    PINS[(fe.get("id"), base)] = n
    nm = base if n == 1 else f"{base} ({n})"
    tag, xt = ("outputs", "fa:FunctionOutputPort") if kind == "out" else ("inputs", "fa:FunctionInputPort")
    return add(fe, tag, xt, nm[:60])


def fexchange(rootfn, fa_, fb_, name):
    op_ = pin(fa_, "out", f"out {name}"[:46]); ip_ = pin(fb_, "in", f"in {name}"[:46])
    return add(rootfn, "ownedFunctionalExchanges", "fa:FunctionalExchange", name, target=ref(ip_), source=ref(op_))


def cport(c, direction):
    """one port per component exchange end, oriented OUT on the source and IN on the target"""
    n = PORTS[c.get("id")] = PORTS.get(c.get("id"), 0) + 1
    return add(c, "ownedFeatures", "fa:ComponentPort", f"CP {n}", orientation=direction)


def cexchange(pkg, ca, cb, name, desc=None):
    return add(pkg, "ownedComponentExchanges", "fa:ComponentExchange", name, desc,
               source=ref(cport(ca, "OUT")), target=ref(cport(cb, "IN")), kind="FLOW")


def allocate(ce, fx):
    link(ce, "ownedComponentExchangeFunctionalExchangeAllocations",
         "fa:ComponentExchangeFunctionalExchangeAllocation", fx)


SX, SCE = {}, {}
for k, (a, b, name, ifs, via) in SA_X.items():
    SX[k] = fexchange(rootf, F[a], F[b], name)
    oa_, ob_ = FUNCS[a][0], FUNCS[b][0]
    if oa_ != ob_:  # one component exchange per boundary exchange, with the same name (guide 2.7)
        SCE[k] = cexchange(scpkg, comp(oa_), comp(ob_), name)
        allocate(SCE[k], SX[k])

sacap = find("ctx:CapabilityPkg")
CAP = {}
for k, (name, desc, ocs, ext) in CAPS.items():
    cap = CAP[k] = add(sacap, "ownedCapabilities", "ctx:Capability", f"{k} {name}", desc)
    owners = ["sys"]
    for fk, (own, _, _, _, caps) in FUNCS.items():
        if k in caps:
            add(cap, "ownedAbstractFunctionAbstractCapabilityInvolvements",
                "interaction:AbstractFunctionAbstractCapabilityInvolvement", involved=ref(F[fk]))
            if own not in owners:
                owners.append(own)
    for o in ocs:
        link(cap, "ownedAbstractCapabilityRealizations", "interaction:AbstractCapabilityRealization", OC[o])
    for o in owners:
        add(cap, "ownedCapabilityInvolvements", "ctx:CapabilityInvolvement", involved=ref(comp(o)))
for k, (name, desc, ocs, ext) in CAPS.items():
    if ext:
        add(CAP[k], "extends", "interaction:AbstractCapabilityExtend", extended=ref(CAP[ext]))
mispkg = find("ctx:MissionPkg")
mission = add(mispkg, "ownedMissions", "ctx:Mission", MISSION[0], MISSION[1])
for a in MISSION[2]:
    add(mission, "ownedMissionInvolvements", "ctx:MissionInvolvement", involved=ref(ACT[a]))
for cap in CAP.values():
    add(mission, "ownedCapabilityExploitations", "ctx:CapabilityExploitation", capability=ref(cap))

# FC-1: one involvement per function, one link per consecutive pair (acyclic, connected)
FC = add(rootf, "ownedFunctionalChains", "fa:FunctionalChain", FC1_NAME, FC1_DESC)
inv = {f: add(FC, "ownedFunctionalChainInvolvements", "fa:FunctionalChainInvolvementFunction", involved=ref(F[f]))
       for f in FC1}
for a, b in zip(FC1, FC1[1:]):
    xk = next(k for k, v in SA_X.items() if v[0] == a and v[1] == b)
    add(FC, "ownedFunctionalChainInvolvements", "fa:FunctionalChainInvolvementLink", involved=ref(SX[xk]),
        source=ref(inv[a]), target=ref(inv[b]))
add(CAP["SC-1"], "ownedFunctionalChainAbstractCapabilityInvolvements",
    "interaction:FunctionalChainAbstractCapabilityInvolvement", involved=ref(FC))


# Mission Manager state machine (3.4), on the system; copies on the LA and PA components realise it
def state_machine(owner, realised=None):
    sm = add(owner, "ownedStateMachines", "capellacommon:StateMachine", SM_NAME,
             "Station controller phases, numbered as in the Simulink Mission Manager (Stateflow) chart.")
    reg = add(sm, "ownedRegions", "capellacommon:Region", "Default Region")
    init = add(reg, "ownedStates", "capellacommon:InitialPseudoState", "Initial")
    st = []
    for i, (name, entry, trig, fn) in enumerate(STATES):
        s = add(reg, "ownedStates", "capellacommon:State", name,
                f"Entry action (command): {entry}. Exit trigger (feedback): {trig}. Function: {fn}.")
        st.append(s)
        if realised is not None:
            link(s, "ownedAbstractStateRealizations", "capellacommon:AbstractStateRealization", realised[i])
    reg.set("involvedStates", refs([init] + st))
    add(reg, "ownedTransitions", "capellacommon:StateTransition", source=ref(init), target=ref(st[0]))
    for i in range(len(st) - 1):
        t = add(reg, "ownedTransitions", "capellacommon:StateTransition", source=ref(st[i]), target=ref(st[i + 1]),
                triggerDescription=STATES[i][2])
        if i + 1 in GUARDS:
            g = constraint(t, f"guard: {GUARDS[i + 1]}", GUARDS[i + 1], [t])
            t.set("guard", ref(g))
    a, b, trig = DIVERT
    add(reg, "ownedTransitions", "capellacommon:StateTransition", source=ref(st[a]), target=ref(st[b]),
        triggerDescription=trig)
    constraint(sm, INTERLOCK, "Inner door and outer door are never open at the same time", [sm], "Linked to DR-INT.")
    return sm, reg, st


SM, SREG, SST = state_machine(SYS)
for s, (name, entry, trig, fn) in zip(SST, STATES):
    s.set("entry", ref(F[fn]))

# requirements as constraints (no Requirements Viewpoint in this Capella)
TR = {"FC-1": FC, "sys": SYS, "MSM": SM, **CAP, **GF, **F}
REQ = {}
for rid, text, test, traced, derived in SRS:
    REQ[rid] = r = constraint(sa, f"{rid} {text[0].upper()}{text[1:]}", f"The system shall {text}.",
                              [TR[t] for t in traced],
                              f"System requirement. The system shall {text}. Pass test: {test}. Derived from "
                              f"{derived}.")
    prop(r, "Verification", test); prop(r, "Derived from", derived); prop(r, "Kind", "System Requirement")
for rid, text, derived, traced in DRS:
    REQ[rid] = r = constraint(sa, f"{rid} {text}", text, [TR[t] for t in traced],
                              f"Design requirement used in run_turnaround_full.m. Derived from {derived}.")
    prop(r, "Derived from", derived); prop(r, "Kind", "Design Requirement")

# ================================================================ 4 LOGICAL ARCHITECTURE
la = find("la:LogicalArchitecture")
la.set("description", html("First round of subsystems (SS1 to SS6 and Station Control) with the functions they "
                           "perform and the interface register IR/ER-<type>-<n> as component exchanges."))
lcpkg = find("la:LogicalComponentPkg")
LSYS = find("la:LogicalComponent", "Logical System")
LSYS.set("name", LA_SYSTEM); LSYS.set("description", html(SYSTEM_DESC))
lpart = find("cs:Part", "Logical System"); lpart.set("name", LA_SYSTEM)
PART[LSYS.get("id")] = lpart
LC = {}
for k, (name, resp, fns, reqs) in COMPS.items():
    c = LC[k] = add(LSYS, "ownedLogicalComponents", "la:LogicalComponent", name, f"{resp} Requirements: {reqs}.")
    PART[c.get("id")] = add(LSYS, "ownedFeatures", "cs:Part", name, abstractType=ref(c))
for k, (name, human, _, desc) in SA_ACTORS.items():
    a = LC[k] = add(lcpkg, "ownedLogicalComponents", "la:LogicalComponent", name, desc, actor="true",
                    **({"human": "true"} if human else {}))
    PART[a.get("id")] = add(lcpkg, "ownedParts", "cs:Part", name, abstractType=ref(a))
    link(a, "ownedComponentRealizations", "cs:ComponentRealization", ACT[k])
lrootf = find("la:LogicalFunction", "Root Logical Function")
LF0 = add(lrootf, "ownedFunctions", "la:LogicalFunction", F0[0], F0[1])
link(LF0, "ownedFunctionRealizations", "fa:FunctionRealization", F0F)
LGF = {}
for g, (n, d) in FGROUPS.items():
    LGF[g] = add(LF0, "ownedFunctions", "la:LogicalFunction", n, d)
    link(LGF[g], "ownedFunctionRealizations", "fa:FunctionRealization", GF[g])
LF = {}
for k, (own, grp, name, desc, caps) in FUNCS.items():
    LF[k] = add(LGF[grp] if grp else lrootf, "ownedFunctions", "la:LogicalFunction", name, desc or None)
    link(LF[k], "ownedFunctionRealizations", "fa:FunctionRealization", F[k])
    link(LC[LA_OWNER[k]], "ownedFunctionalAllocation", "fa:ComponentFunctionalAllocation", LF[k])
# interfaces: I, M, E as component exchanges, S as constraints
LCE, LSP = {}, {}
for k, (s, t, typ, carries) in IFACES.items():
    if typ == "S":
        LSP[k] = constraint(LSYS, if_name(k), carries, [LC[s], LC[t]], f"Spatial interface {k}: {carries}.")
        prop(LSP[k], "Interface type", IF_TYPE[typ])
        continue
    LCE[k] = cexchange(lcpkg, LC[s], LC[t], if_name(k), f"{IF_TYPE[typ]} interface {k}: {carries}.")
    prop(LCE[k], "Interface type", IF_TYPE[typ])
for k, ce in SCE.items():  # SA boundary exchanges are realised by the external interfaces they cross
    for i in SA_X[k][3]:
        if i in LCE and i.startswith("ER"):
            link(LCE[i], "ownedComponentExchangeRealizations", "fa:ComponentExchangeRealization", ce)
LX = {}  # (SA exchange, hop) -> LA exchange
for k, (a, b, name, ifs, via) in SA_X.items():
    path = [a] + via + [b]
    for h, ((x, y), i) in enumerate(zip(zip(path, path[1:]), ifs)):
        fx = LX[(k, h)] = fexchange(lrootf, LF[x], LF[y], name)
        link(fx, "ownedFunctionalExchangeRealizations", "fa:FunctionalExchangeRealization", SX[k])
        if i is not None:
            allocate(LCE[i], fx)
crpkgs = [e for e in ROOT.iter() if e.get(XSI) == T("la:CapabilityRealizationPkg")]
lacap, pacap = crpkgs[0], crpkgs[1]
LCR = {}
for k, (name, desc, ocs, ext) in CAPS.items():
    LCR[k] = add(lacap, "ownedCapabilityRealizations", "la:CapabilityRealization", f"{k} {name}", desc)
    link(LCR[k], "ownedAbstractCapabilityRealizations", "interaction:AbstractCapabilityRealization", CAP[k])
LSM, LREG, LST = state_machine(LC["SC"], SST)

# ================================================================ 5 PHYSICAL ARCHITECTURE
pa = find("pa:PhysicalArchitecture")
pa.set("description", html("Whole decomposition tree: node components from the CAD hierarchy (CAD file names in the "
                           "descriptions), behaviour components deployed on them, physical links and the exchange "
                           "scenarios ES-1a to ES-1e and ES-2a to ES-2d."))
pcpkg = find("pa:PhysicalComponentPkg")
PSYS = find("pa:PhysicalComponent", "Physical System")
PSYS.set("name", SYSTEM_NAME); PSYS.set("description", html(SYSTEM_DESC))
ppart = find("cs:Part", "Physical System"); ppart.set("name", SYSTEM_NAME)
PART[PSYS.get("id")] = ppart
PC = {}  # node / behaviour / actor / actor part key -> component
for k, (name, parent, trace) in NODES.items():
    owner = PSYS if parent is None else PC[parent]
    n = PC[k] = add(owner, "ownedPhysicalComponents", "pa:PhysicalComponent", name, trace or None, nature="NODE")
    PART[n.get("id")] = add(owner, "ownedFeatures", "cs:Part", name, abstractType=ref(n))
    if parent is None:
        link(n, "ownedComponentRealizations", "cs:ComponentRealization", LC[k])
HOST = {k: k for k in NODES}
for k, (name, node, fns, trace) in BEHAVIOURS.items():
    b = PC[k] = add(PSYS, "ownedPhysicalComponents", "pa:PhysicalComponent", name,
                    f"Deployed on {NODES[node][0]}. {trace}".strip(), nature="BEHAVIOR")
    bpart = PART[b.get("id")] = add(PSYS, "ownedFeatures", "cs:Part", name, abstractType=ref(b))
    npart = PART[PC[node].get("id")]
    add(npart, "ownedDeploymentLinks", "pa.deployment:PartDeploymentLink", deployedElement=ref(bpart),
        location=ref(npart))
    link(b, "ownedComponentRealizations", "cs:ComponentRealization", LC[top_of(node)])
    HOST[k] = node
PARENT = {k: v[1] for k, v in NODES.items()}
PARENT.update({k: v[1] for k, v in BEHAVIOURS.items()})
for k, (name, human, _, desc) in SA_ACTORS.items():
    a = PC[k] = add(pcpkg, "ownedPhysicalComponents", "pa:PhysicalComponent", name, ACTOR_DESC.get(k, desc),
                    actor="true", **({"human": "true"} if human else {}))
    PART[a.get("id")] = add(pcpkg, "ownedParts", "cs:Part", name, abstractType=ref(a))
    link(a, "ownedComponentRealizations", "cs:ComponentRealization", LC[k])
    HOST[k] = k
    for pk, pname in ACTOR_PARTS.get(k, []):
        p = PC[pk] = add(a, "ownedPhysicalComponents", "pa:PhysicalComponent", pname, nature="NODE")
        PART[p.get("id")] = add(a, "ownedFeatures", "cs:Part", pname, abstractType=ref(p))
        PARENT[pk] = k
prootf = find("pa:PhysicalFunction", "Root Physical Function")
PF0 = add(prootf, "ownedFunctions", "pa:PhysicalFunction", F0[0], F0[1])
link(PF0, "ownedFunctionRealizations", "fa:FunctionRealization", LF0)
PGF = {}
for g, (n, d) in FGROUPS.items():
    PGF[g] = add(PF0, "ownedFunctions", "pa:PhysicalFunction", n, d)
    link(PGF[g], "ownedFunctionRealizations", "fa:FunctionRealization", LGF[g])
PF, PF_OWNER = {}, {}
for bk, (_, _, fns, _) in BEHAVIOURS.items():
    for f in fns:
        PF_OWNER[f] = bk
for k, (own, grp, name, desc, caps) in FUNCS.items():
    for pk, pname in PA_SPLIT.get(k, [(k, name)]):
        PF[pk] = add(PGF[grp] if grp else prootf, "ownedFunctions", "pa:PhysicalFunction", pname, desc or None)
        link(PF[pk], "ownedFunctionRealizations", "fa:FunctionRealization", LF[k])
        if own != "sys":
            PF_OWNER[pk] = own
        link(PC[PF_OWNER[pk]], "ownedFunctionalAllocation", "fa:ComponentFunctionalAllocation", PF[pk])
PCE = {}  # (LA interface or None, from component, to component) -> component exchange
PX = []
for (k, h), lfx in LX.items():
    a, b, name, ifs, via = SA_X[k]
    path = [a] + via + [b]
    x, y, i = path[h], path[h + 1], ifs[h]
    for px_, py_, pname in PA_X_OVERRIDE.get((k, h), [(x, y, name)]):
        fx = fexchange(prootf, PF[px_], PF[py_], pname)
        link(fx, "ownedFunctionalExchangeRealizations", "fa:FunctionalExchangeRealization", lfx)
        PX.append(fx)
        ca, cb = PF_OWNER[px_], PF_OWNER[py_]
        if ca == cb:
            continue
        key = (i, ca, cb)
        if key not in PCE:
            nm = (f"{i.partition('/')[0]} " if i else "") + f"{PC[ca].get('name')} to {PC[cb].get('name')}"
            PCE[key] = cexchange(pcpkg, PC[ca], PC[cb], nm[:100])
            if i is not None:
                link(PCE[key], "ownedComponentExchangeRealizations", "fa:ComponentExchangeRealization", LCE[i])
        allocate(PCE[key], fx)


def es_comp(c):
    """component that carries a lifeline's exchanges: the actor or behaviour itself, else the behaviour deployed
    on the node (Capella resolves a node lifeline through the behaviours deployed on it)"""
    if c in BEHAVIOURS or c in SA_ACTORS:
        return c
    if c in LIFE_BEH:
        return LIFE_BEH[c]
    return next(k for k, v in BEHAVIOURS.items() if under(v[1], c))


def es_ce(a, b, name, ifs):
    """component exchanges used by the scenarios, between the behaviours / actors behind the lifelines"""
    a, b = es_comp(a), es_comp(b)
    key = ("ES", name, a, b)
    if key not in PCE:
        PCE[key] = cexchange(pcpkg, PC[a], PC[b], name)
        for i in ifs:
            if i in LCE:
                link(PCE[key], "ownedComponentExchangeRealizations", "fa:ComponentExchangeRealization", LCE[i])
    return PCE[key]


# physical links (5.2)
PPORT = {}


def pport(k, other):
    if (k, other) not in PPORT:
        PPORT[(k, other)] = add(PC[k], "ownedFeatures", "cs:PhysicalPort", f"to {PC[other].get('name')}"[:60])
    return PPORT[(k, other)]


PL = {}
for name, a, b in PLINKS:
    PL[name] = (add(PSYS, "ownedPhysicalLinks", "cs:PhysicalLink", name,
                    linkEnds=f"{ref(pport(a, b))} {ref(pport(b, a))}"), a, b)


def under(n, top):
    while n is not None:
        if n == top:
            return True
        n = PARENT.get(n)
    return False


def allocate_to_links():
    """each component exchange goes on the first physical link whose two ends are (inside) its two hosts"""
    for key, ce in PCE.items():
        ha, hb = HOST[key[-2]], HOST[key[-1]]
        for name, (pl, a, b) in PL.items():
            if (under(a, ha) and under(b, hb)) or (under(a, hb) and under(b, ha)):
                link(pl, "ownedComponentExchangeAllocations", "fa:ComponentExchangeAllocation", ce)
                break


for k, a, b in PA_SPATIAL:
    ik = k if k in IFACES else k + "/SS2"
    constraint(PSYS, f"{k} {IFACES[ik][3]}"[:110], IFACES[ik][3], [PC[a], PC[b]],
               f"Spatial interface {k} between {PC[a].get('name')} and {PC[b].get('name')}.")
PCR = {}
for k, (name, desc, ocs, ext) in CAPS.items():
    PCR[k] = add(pacap, "ownedCapabilityRealizations", "la:CapabilityRealization", f"{k} {name}", desc)
    link(PCR[k], "ownedAbstractCapabilityRealizations", "interaction:AbstractCapabilityRealization", LCR[k])
PSM, PREG, PST = state_machine(PC["b_mm"], LST)


# ================================================================ 6 EXCHANGE SCENARIOS
def el(tag, xtype, **attrs):
    e = etree.Element(tag); e.set(XSI, T(xtype)); e.set("id", uid())
    for k_, v in attrs.items():
        e.set(k_, v)
    return e


def scenario(cap, name, lifelines, rows):
    sc = add(cap, "ownedScenarios", "interaction:Scenario", name, kind="DATA_FLOW")
    IR = {s: add(sc, "ownedInstanceRoles", "interaction:InstanceRole", PART[PC[c].get("id")].get("name"),
                 representedInstance=ref(PART[PC[c].get("id")])) for s, c in lifelines.items()}
    allir = refs(IR.values())
    msgs, frags, laps, events, durs = [], [], [], [], []
    tags, stack, guard, last = {}, [], None, None

    def operand(cf):
        o = el("ownedInteractionFragments", "interaction:InteractionOperand", coveredInstanceRoles=allir)
        text = cf["guards"][len(cf["operands"])]
        g = constraint(o, f"[{text}]", text, [])
        o.set("guard", ref(g))
        frags.append(o)
        cf["operands"].append(o)

    for r in rows:
        kind = r[0]
        if kind == "msg":
            _, s, t, label, cename, ifs = r
            ce = es_ce(lifelines[s], lifelines[t], cename, ifs)
            es = el("ownedEvents", "interaction:EventSentOperation", operation=ref(ce))
            er = el("ownedEvents", "interaction:EventReceiptOperation", operation=ref(ce))
            ms = el("ownedInteractionFragments", "interaction:MessageEnd", coveredInstanceRoles=ref(IR[s]),
                    event=ref(es))
            mr = el("ownedInteractionFragments", "interaction:MessageEnd", coveredInstanceRoles=ref(IR[t]),
                    event=ref(er))
            m = el("ownedMessages", "interaction:SequenceMessage", name=label, kind="ASYNCHRONOUS_CALL",
                   sendingEnd=ref(ms), receivingEnd=ref(mr))
            if guard:
                g = constraint(m, f"[{guard}]", guard, [m])
                m.set("exchangeContext", ref(g))
                guard = None
            events += [es, er]; frags += [ms, mr]; msgs.append(m)
            last = (ms, mr)
        elif kind == "tag":
            tags[r[1]] = last
        elif kind == "guard":
            guard = r[1]
        elif kind == "dur":
            _, label, a, b = r
            durs.append(el("ownedConstraintDurations", "interaction:ConstraintDuration", name=label, duration=label,
                           start=ref(tags[a][0]), finish=ref(tags[b][1])))
        elif kind == "state":
            _, who, i = r
            s1 = el("ownedInteractionFragments", "interaction:InteractionState", coveredInstanceRoles=ref(IR[who]))
            s2 = el("ownedInteractionFragments", "interaction:InteractionState", coveredInstanceRoles=ref(IR[who]))
            frags += [s1, s2]
            laps.append(el("ownedTimeLapses", "interaction:StateFragment", start=ref(s1), finish=ref(s2),
                           relatedAbstractState=ref(PST[i])))
        elif kind == "open":
            _, op, guards = r
            start = el("ownedInteractionFragments", "interaction:FragmentEnd", coveredInstanceRoles=allir)
            frags.append(start)
            cf = {"op": op, "start": start, "guards": guards, "operands": []}
            stack.append(cf)
            operand(cf)
        elif kind == "next":
            operand(stack[-1])
        elif kind == "close":
            cf = stack.pop()
            end = el("ownedInteractionFragments", "interaction:FragmentEnd", coveredInstanceRoles=allir)
            frags.append(end)
            laps.append(el("ownedTimeLapses", "interaction:CombinedFragment", operator=cf["op"],
                           start=ref(cf["start"]), finish=ref(end), referencedOperands=refs(cf["operands"])))
    assert not stack
    for e in msgs + frags + laps + events + durs:
        sc.append(e)
    have = {e.get("involved") for e in cap.findall("ownedCapabilityRealizationInvolvements")}
    for c in dict.fromkeys(lifelines.values()):
        if ref(PC[c]) not in have:
            add(cap, "ownedCapabilityRealizationInvolvements", "capellacommon:CapabilityRealizationInvolvement",
                involved=ref(PC[c]))
            have.add(ref(PC[c]))
    return sc


ES = {name: scenario(PCR["SC-1"], name, lifelines, rows) for name, (lifelines, rows) in ES_SCEN.items()}
for name, text in ES_NOTES.items():
    ES[name].set("description", html(text))
allocate_to_links()

tree.write(CAPF, xml_declaration=True, encoding="UTF-8", pretty_print=True)

# ================================================================ DIAGRAMS
dtree, droot = D.load(AIRD)
O = obj


def new(name, layer, rep, target, filters=(), seq=False):
    return D.find_diagram(droot, D.add_diagram(droot, CF, name, layer, rep, target.get(XSI), target.get("id"),
                                               list(filters), seq=seq))


# ---- OA
new("[OEBD] T4 Stakeholders", "oa", "Operational Entity Breakdown", entpkg)
OCB = "Operational Capabilities Blank"
dg = new("[OCB] T4 Operational Capabilities", "oa", OCB, oacap, ["hide.communication.means.filter"])
for oc in OC.values():
    D.add_node(dg, CF, O(oc), D.mapping_href("oa", OCB, "@nodeMappings[name='COC_OperationalCapabilities']"))
OCB_ENTS = list(dict.fromkeys(e for _, who in OCAPS.values() for e in who))
for k in OCB_ENTS:
    D.add_node(dg, CF, O(E[k]), D.mapping_href("oa", OCB, "@containerMappings[name='COC_OperationalEntities']"),
               container=True)
OAB = "Operational Entity Blank"
dg = new("[OAB] T4 SVN", "oa", OAB, entpkg, ["hide.communication.means.filter"])
EM = D.mapping_href("oa", OAB, "@containerMappings[name='OAB_Entity1']")
AM = D.mapping_href("oa", OAB, "@containerMappings[name='OAB_Entity1']/@subNodeMappings[name='OAB_Activity']")
for k in dict.fromkeys(own for own, _ in ACTIVITIES.values()):
    box = D.add_node(dg, CF, O(E[k]), EM, container=True)
    for ak, (own, _) in ACTIVITIES.items():
        if own == k:
            D.add_node(box, CF, O(A[ak]), AM)

# ---- SA
MCB = "Missions Capabilities Blank"
dg = new("[MCB] T4 Mission and Capabilities", "sa", MCB, sacap)
D.add_node(dg, CF, O(mission), D.mapping_href("sa", MCB, "@nodeMappings[name='MissionNode4']"))
for cap in CAP.values():
    D.add_node(dg, CF, O(cap), D.mapping_href("sa", MCB, "@nodeMappings[name='CapabilityNode4']"))
for a in ACT.values():
    D.add_node(dg, CF, O(a), D.mapping_href("sa", MCB, "@nodeMappings[name='ActorNode4']"))
new("[SFBD] T4 System Functions", "sa", "System Function Breakdown", F0F)
SDFB = "System Data Flow Blank"
SDFBF = ["hide.overlappedfunctional.chains.label.filter", "hide.overlappedfunctional.chains.icon.filter"]
SDM = D.mapping_href("sa", SDFB, "@containerMappings[name='SDFB_Function']")
dg = new(f"[SDFB] {FC1_NAME}", "sa", SDFB, rootf, SDFBF)
for f in FC1:
    D.add_node(dg, CF, O(F[f]), SDM, container=True)
D.add_node(dg, CF, O(FC), D.mapping_href("sa", SDFB, "@nodeMappings[name='SDFB_FunctionalChainEnd']"))
SAB = "System Architecture Blank"
SABF = ["hide.simplified.group.of.component.exchanges.filter",
        "hide.simplified.oriented.grouped.component.exchanges.filter", "hide.functional.exchanges.filter"]
FMAP = D.mapping_href("sa", SAB, "@containerMappings[name='System Actors']/@subNodeMappings[name='CA System Function']")
dg = new("[SAB] T4 System and Actors", "sa", SAB, SYS, SABF)
for c, mp in [(SYS, "System System")] + [(ACT[a], "System Actors") for a in SA_ACTORS]:
    box = D.add_node(dg, CF, O(PART[c.get("id")]), D.mapping_href("sa", SAB, f"@containerMappings[name='{mp}']"),
                     container=True)
    for fk, (own, *_) in FUNCS.items():
        if comp(own) is c:
            D.add_node(box, CF, O(F[fk]), FMAP)
MSM = "Mode State Machine"
dg = new("[MSM] Mission Manager Phases", "common", MSM, SREG)
for s in SST:
    D.add_node(dg, CF, O(s), D.mapping_href("common", MSM, "@containerMappings[name='MSM_ModeState_Container']"),
               container=True)
init = next(e for e in SREG if e.get(XSI) == T("capellacommon:InitialPseudoState"))
D.add_node(dg, CF, O(init), D.mapping_href("common", MSM, "@nodeMappings[name='MSM_ModeState']"))

# ---- LA
new("[LCBD] T4 Logical Components", "la", "Logical Component Breakdown", lcpkg)
LAB = "Logical Architecture Blank"
LABF = ["hide.simplified.group.of.component.exchanges.filter",
        "hide.simplified.oriented.grouped.component.exchanges.filter", "hide.functional.exchanges.filter"]
LCM = D.mapping_href("la", LAB, "@containerMappings[name='LAB Logical Component']")
LFM = D.mapping_href("la", LAB, "@containerMappings[name='LAB Logical Component']/@subNodeMappings"
                                "[name='LAB Logical Function']")


def lab(name, with_funcs):
    dg = new(name, "la", LAB, LSYS, LABF)
    box = D.add_node(dg, CF, O(PART[LSYS.get("id")]), LCM, container=True)
    for k in list(COMPS) + list(SA_ACTORS):
        node = D.add_node(dg if k in SA_ACTORS else box, CF, O(PART[LC[k].get("id")]), LCM, container=True)
        if with_funcs:
            for fk in FUNCS:
                if LA_OWNER[fk] == k:
                    D.add_node(node, CF, O(LF[fk]), LFM)


lab("[LAB] T4 LA Subsystems and Interfaces", False)
lab("[LAB] T4 LA Functions Allocated to Subsystems", True)

# ---- PA
new("[PCBD] T4 Physical Breakdown", "pa", "Physical Component Breakdown", pcpkg)
PAB = "Physical Architecture Blank"
PCM = D.mapping_href("pa", PAB, "@containerMappings[name='PAB_PC']")
PDM = D.mapping_href("pa", PAB, "@containerMappings[name='PAB_Deployment']")
PFM = D.mapping_href("pa", PAB, "@nodeMappings[name='PAB_PhysicalFunction']")
PABF = ["hide.functional.exchanges.filter", "hide.simplified.group.of.component.exchanges.filter",
        "hide.simplified.oriented.grouped.component.exchanges.filter"]


def chain_to(n):
    out = []
    while n is not None:
        out.append(n)
        n = PARENT.get(n)
    return out[::-1]


def pab(name, wanted, behaviours):
    """wanted: node / actor / actor part keys to show (with their ancestors); behaviours: also show the deployed
    behaviours with their functions inside their host nodes, and the actors' functions"""
    dg = new(name, "pa", PAB, PSYS, PABF)
    sysbox = D.add_node(dg, CF, O(PART[PSYS.get("id")]), PCM, container=True)
    show = {}
    for w in wanted:
        for k in chain_to(w):
            if k in show:
                continue
            par = PARENT.get(k)
            holder = (sysbox if k in NODES else dg) if par is None else show[par]
            show[k] = D.add_node(holder, CF, O(PART[PC[k].get("id")]), PCM, container=True)
    if behaviours:
        for bk, (_, node, fns, _) in BEHAVIOURS.items():
            bb = D.add_node(show[node], CF, O(PART[PC[bk].get("id")]), PDM, container=True)
            for f in fns:
                D.add_node(bb, CF, O(PF[f]), PFM)
        for ak in SA_ACTORS:
            for pk, own in PF_OWNER.items():
                if own == ak:
                    D.add_node(show[ak], CF, O(PF[pk]), PFM)
    return dg


pab("[PAB] T4 Deployment: Behaviours on Nodes", [v[1] for v in BEHAVIOURS.values()] + list(SA_ACTORS), True)
pab("[PAB] T4 Physical Links", list(dict.fromkeys(x for _, a, b in PLINKS for x in (a, b))), False)
for name, sc in ES.items():
    new(f"[ES] {name}", "common", "Component Exchanges Scenario", sc, ["show.ce.exchange.context.filter"], seq=True)
D.save(dtree, AIRD)

print("OA: entities", len(E), "activities", len(A), "flows", len(OX), "capabilities", len(OC), "needs", len(NEED))
print("SA: actors", len(ACT), "functions", len(F), "exchanges", len(SX), "component exchanges", len(SCE),
      "capabilities", len(CAP), "requirements", len(REQ), "states", len(SST))
print("LA: components", len(COMPS), "exchanges", len(LX), "interface CEs", len(LCE), "spatial", len(LSP))
print("PA: nodes", len(NODES), "behaviours", len(BEHAVIOURS), "functions", len(PF), "exchanges", len(PX),
      "component exchanges", len(PCE), "physical links", len(PL))
print("ES: messages", sum(len(sc.findall("ownedMessages")) for sc in ES.values()))

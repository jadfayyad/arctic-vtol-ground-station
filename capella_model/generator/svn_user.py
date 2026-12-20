"""Recreate the user's hand-edited [OAB] T4 SVN layout (rectilinear routing) in an already laid-out .aird.
Usage: python svn_user.py <path/to/COPY/Project.aird> [--only-svn]
Run it on a copy of the project, never on the Desktop project: run.bat would overwrite it anyway.
--only-svn removes every other diagram from that copy so the export makes just the SVN image.
"""
import sys

from lxml import etree

from data import ACTIVITIES, ENTITIES, FLOWS, GROUPS

AIRD = sys.argv[1]
XMI = "{http://www.omg.org/XMI}"
tree = etree.parse(AIRD)
root = tree.getroot()
OFF = (5, 6)  # where a container's compartment starts, inside the container box
AW, AH = 240, 48


def H(*a, y=32):
    return {x: (25 + i * 265, y, AW, AH) for i, x in enumerate(a)}


def V(*a):
    return {x: (25, 32 + i * 64, AW, AH) for i, x in enumerate(a)}


# entity: (x, y, {activity / "operator": (x, y, w, h) in its compartment}), read off the user's screenshot
SVN = {
    "mrcc": (40, 40, V("a_fwd")),
    "ships": (390, 40, H("a_medreq", "a_recv", "a_pay", "a_goods")),
    "cc": (40, 270, {"a_plan": (25, 72, AW, AH), "a_paystn": (25, 140, AW, AH), "a_fly": (25, 254, AW, AH),
                     "a_archive": (25, 318, AW, AH), "a_order": (25, 414, AW, AH), "a_auth": (25, 506, AW, AH)}),
    "awis": (760, 300, H("a_wxreq", "a_wxuse")),       # middle row, beside the satellites
    "comsat": (1360, 300, V("a_c2")), "gnss": (1670, 300, V("a_pos")),
    "uav": (590, 490, H("a_deliver", "a_mission", "a_collect")),
    "station": (480, 642, {"a_report": (25, 13, AW, AH), "a_comply": (820, 32, AW, AH),
                           "operator": (25, 96, AW, 122), "a_rent": (820, 96, AW, AH), "a_turn": (25, 222, 1035, AH)}),
    "g_auth": (1790, 580, V("a_cert", "a_check")),
    "g_host": (1790, 780, {"a_fees": (25, 32, AW, AH), "a_site": (25, 118, AW, AH)}),
    "maint": (470, 1028, V("a_resupply")), "fuelen": (790, 1028, H("a_fuel", "a_power")),
    "hosp": (1380, 1028, V("a_med")),
}


def diagram(name):
    for d in root.iter("ownedRepresentationDescriptors"):
        if d.get("name") == name:
            uid = d.get("repPath")[1:]
            return next(e for e in root if e.get("uid") == uid)
    raise KeyError(name)


def gmf(dg):
    return next(a for a in dg.findall("ownedAnnotationEntries") if a.get("source") == "GMF_DIAGRAMS").find("data")


def set_box(node, x, y, w, h):
    b = node.find("layoutConstraint")
    for k, v in (("x", x), ("y", y), ("width", w), ("height", h)):
        b.set(k, str(int(round(v))))


def compartment(node):
    return next((c for c in node.findall("children") if c.get("type", "").startswith("700")), None)


dg = diagram("[OAB] T4 SVN")
g = gmf(dg)
names = {e.get("uid"): e.get("name") for e in dg.iter("ownedDiagramElements", "ownedBorderedNodes")}
key_of_name = {v[1]: k for k, v in ACTIVITIES.items()}
B = {}   # activity key -> absolute box
gid = {}  # activity key -> GMF node id

for top in g.findall("children"):
    n = names.get(top.get("element"))
    k = next((k for k in SVN if (ENTITIES.get(k) or GROUPS.get(k))[0] == n), None)
    if k is None:
        continue
    x, y, slots = SVN[k]
    w = max(rx + rw for rx, ry, rw, rh in slots.values()) + 25 + OFF[0]
    h = max(ry + rh for rx, ry, rw, rh in slots.values()) + 38
    set_box(top, x, y, w, h)
    for c in compartment(top).findall("children"):
        cn = names.get(c.get("element"))
        if cn == ENTITIES["operator"][0]:
            rx, ry, rw, rh = slots["operator"]
            set_box(c, rx, ry, rw, rh)
            for f in compartment(c).findall("children"):  # the operator's activity
                a = key_of_name.get(names.get(f.get("element")))
                if a:
                    set_box(f, 12, 32, rw - 36, 56)
                    B[a] = (x + OFF[0] + rx + OFF[0] + 12, y + OFF[1] + ry + OFF[1] + 32, rw - 36, 56)
                    gid[a] = f.get(XMI + "id")
            continue
        a = key_of_name.get(cn)
        if a in slots:
            rx, ry, rw, rh = slots[a]
            set_box(c, rx, ry, rw, rh)
            B[a] = (x + OFF[0] + rx, y + OFF[1] + ry, rw, rh)
            gid[a] = c.get(XMI + "id")


def X(a, f):
    return B[a][0] + f * B[a][2]


def Y(a, f):
    return B[a][1] + f * B[a][3]


def top(a, x): return (x, B[a][1])
def bot(a, x): return (x, B[a][1] + B[a][3])
def lft(a, y): return (B[a][0], y)
def rgt(a, y): return (B[a][0] + B[a][2], y)


turn_top, turn_bot = B["a_turn"][1], B["a_turn"][1] + AH
mid_gap = (B["a_wxreq"][0] + AW + B["a_wxuse"][0]) / 2  # between the two Arctic Weather activities
xp1, xp2 = X("a_plan", 0.19), X("a_plan", 0.41)
yo = Y("a_order", 0.85)
y_site = (max(B["a_site"][1], turn_top) + min(B["a_site"][1] + AH, turn_bot)) / 2
y_cmp = (max(B["a_comply"][1], B["a_check"][1]) + min(B["a_comply"][1], B["a_check"][1]) + AH) / 2
x_rent = X("a_rent", 0.5)

# flow -> (points from source to target, label (dx, dy) from the middle of the line)
ROUTES = {
    "V1": [bot("a_goods", X("a_goods", .5)), (X("a_goods", .5), 222), (X("a_plan", .55), 222), top("a_plan", X("a_plan", .55))],
    "V2": [lft("a_medreq", Y("a_fwd", .5)), rgt("a_fwd", Y("a_fwd", .5))],
    "V3": [bot("a_fwd", xp1), top("a_plan", xp1)],
    "V4": [lft("a_wxreq", Y("a_plan", .5)), rgt("a_plan", Y("a_plan", .5))],
    "V5": [bot("a_pay", X("a_pay", .5)), (X("a_pay", .5), 200), (xp2, 200), top("a_plan", xp2)],
    "V6": [rgt("a_order", yo), (825, yo), top("a_turn", 825)],
    "V7": [top("a_report", X("a_report", .15)), (X("a_report", .15), Y("a_archive", .2)), rgt("a_archive", Y("a_archive", .2))],
    "V8a": [top("a_fuel", X("a_fuel", .5)), bot("a_turn", X("a_fuel", .5))],
    "V8b": [top("a_power", X("a_power", .5)), bot("a_turn", X("a_power", .5))],
    "V9": [top("a_med", X("a_med", .3)), bot("a_turn", X("a_med", .3))],
    "V10": [top("a_resupply", X("a_resupply", .5)), bot("a_turn", X("a_resupply", .5))],
    "V11": [lft("a_site", y_site), rgt("a_turn", y_site)],
    "V12": [bot("a_rent", x_rent), (x_rent, Y("a_fees", .5)), lft("a_fees", Y("a_fees", .5))],
    "V13": [lft("a_cert", Y("a_cert", .25)), (x_rent, Y("a_cert", .25)), top("a_comply", x_rent)],
    "V14": [rgt("a_comply", y_cmp), lft("a_check", y_cmp)],
    "V15a": [top("a_c2", X("a_c2", .35)), (X("a_c2", .35), 268), (mid_gap + 6, 268), top("a_mission", mid_gap + 6)],
    "V15b": [top("a_pos", X("a_pos", .5)), (X("a_pos", .5), 248), (mid_gap - 6, 248), top("a_mission", mid_gap - 6)],
    "V16": [top("a_deliver", 700), bot("a_recv", 700)],
    "V17": [top("a_collect", 1270), bot("a_wxuse", 1270)],
    "V18": [top("a_turn", 924), bot("a_mission", 924)],
    "V19": [bot("a_mission", 1074), top("a_turn", 1074)],
    "V20": [bot("a_auth", X("a_auth", .5)), (X("a_auth", .5), Y("a_turn", .8)), lft("a_turn", Y("a_turn", .8))],
    "V21": [top("a_fly", X("a_fly", .58)), (X("a_fly", .58), 477), (924, 477), top("a_mission", 924)],
}
# flow -> (x, y) offset of its name from the middle of the line. GMF turns the offset with the line:
# rightward (x, y) = screen (x, y); leftward = (-x, -y); upward = (y, -x); downward = (-y, x)
LABEL = {"V1": (-160, -12), "V3": (-62, -109), "V2": (0, -34), "V5": (0, 14), "V13": (0, 14), "V21": (-90, -12),
         "V16": (0, -84), "V17": (0, 93), "V18": (100, -158), "V19": (0, -99),
         "V10": (0, 80), "V8a": (0, 42), "V8b": (0, 61), "V9": (0, 86)}

flow_of = {f"{fid} {txt}": fid for fid, s, t, txt, kind in FLOWS}
end_of = {fid: (s, t) for fid, s, t, txt, kind in FLOWS}
done = set()
for e in g.iter("edges"):
    fid = flow_of.get(names.get(e.get("element")))
    if fid not in ROUTES:
        continue
    s, t = end_of[fid]
    assert (e.get("source"), e.get("target")) == (gid[s], gid[t]), fid
    pts = ROUTES[fid]
    (sx, sy), (tx, ty) = pts[0], pts[-1]
    for tag in ("sourceAnchor", "targetAnchor"):
        for a in e.findall(tag):
            e.remove(a)
    e.find("bendpoints").set("points", "$".join(
        f"[{round(px - sx)}, {round(py - sy)}, {round(px - tx)}, {round(py - ty)}]" for px, py in pts))
    for k, tag, (px, py) in ((s, "sourceAnchor", pts[0]), (t, "targetAnchor", pts[-1])):
        x, y, w, h = B[k]
        a = etree.SubElement(e, tag)
        a.set(XMI + "type", "notation:IdentityAnchor"); a.set(XMI + "id", f"{e.get(XMI + 'id')}_{tag}")
        a.set("id", f"({(px - x) / w:.4f},{(py - y) / h:.4f})")
    for st in e.findall("styles"):
        if st.get(XMI + "type") == "notation:ConnectorStyle":
            st.set("routing", "Rectilinear")
    de = next(d for d in dg.iter("ownedDiagramElements") if d.get("uid") == e.get("element"))
    de.find("ownedStyle").set("routingStyle", "manhattan")
    for c in e.findall("children"):
        lc = c.find("layoutConstraint")
        if c.get("type") == "6001" and lc is not None:
            dx, dy = LABEL.get(fid, (0, -12))
            lc.set("x", str(dx)); lc.set("y", str(dy))
    done.add(fid)
missing = set(ROUTES) - done
assert not missing, missing

if "--only-svn" in sys.argv:  # the copy keeps only this diagram, so the export is quick
    for d in list(root.iter("ownedRepresentationDescriptors")):
        if d.get("name") != "[OAB] T4 SVN":
            uid = d.get("repPath")[1:]
            rep = next((r for r in root if r.get("uid") == uid), None)
            if rep is not None:
                root.remove(rep)
            d.getparent().remove(d)

tree.write(AIRD, xml_declaration=True, encoding="UTF-8")
print("svn layout done", len(done), "flows")

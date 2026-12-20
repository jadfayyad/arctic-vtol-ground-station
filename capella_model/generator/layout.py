"""Lay out the T4 Turnaround Station diagrams after a Capella refresh (run before export).
Usage: python layout.py <path/to/Project.aird>
Boxes are placed per diagram, connectors are straight between facing sides, breakdown trees are routed
orthogonally, and every diagram is stored unsynchronized so Capella keeps it as laid out when opened.
"""
import sys
from collections import defaultdict

from lxml import etree

from data import *  # noqa: F401,F403

AIRD = sys.argv[1]
XMI = "{http://www.omg.org/XMI}"
tree = etree.parse(AIRD)
root = tree.getroot()
HEAD = 30


def diagram(name):
    for d in root.iter("ownedRepresentationDescriptors"):
        if d.get("name") == name:
            uid = d.get("repPath")[1:]
            return next(e for e in root if e.get("uid") == uid)
    raise KeyError(name)


def gmf(dg):
    for ann in dg.findall("ownedAnnotationEntries"):
        if ann.get("source") == "GMF_DIAGRAMS":
            return ann.find("data")
    raise RuntimeError("no GMF data: diagram not refreshed")


def names_of(dg):
    return {e.get("uid"): e.get("name") for e in dg.iter("ownedDiagramElements", "ownedBorderedNodes")}


def set_box(node, x, y, w=None, h=None):
    b = node.find("layoutConstraint")
    if b is None:
        return
    b.set("x", str(int(x))); b.set("y", str(int(y)))
    if w is not None:
        b.set("width", str(int(w))); b.set("height", str(int(h)))


def place(dg, centers):
    """centers: name -> (cx, cy, w, h) for top-level nodes. Returns GMF id -> absolute box."""
    names = names_of(dg)
    boxes = {}
    for node in gmf(dg).findall("children"):
        n = names.get(node.get("element"))
        if n not in centers:
            continue
        cx, cy, w, h = centers[n]
        set_box(node, cx - w / 2, cy - h / 2, w, h)
        boxes[node.get(XMI + "id")] = (cx - w / 2, cy - h / 2, w, h)
    return boxes


def label_above(dg, which, below=()):
    """move the name of each top-level node named in `which` to sit centred above it (or below, for `below`)"""
    names = names_of(dg)
    for node in gmf(dg).findall("children"):
        n = names.get(node.get("element"))
        b = node.find("layoutConstraint")
        if n in which and b is not None:
            for lab in node.findall("children"):
                if lab.get("type") == "5002" and lab.find("layoutConstraint") is not None:
                    lc = lab.find("layoutConstraint")
                    lc.set("x", str(int(int(b.get("width", "44")) / 2 - 3.1 * len(n))))
                    lc.set("y", str(int(b.get("height", "44")) + 4) if n in below else "-20")


def compartment(node):
    return next((c for c in node.findall("children") if c.get("type", "").startswith("700")), None)


def fill_container(dg, top, slots, ax, ay, fw, fh):
    """slots: child name -> (x, y) relative to the container's compartment; returns absolute boxes"""
    names = names_of(dg)
    out = {}
    comp = compartment(top)
    for fnode in ([] if comp is None else comp.findall("children")):
        n = names.get(fnode.get("element"))
        if n in slots:
            fx, fy = slots[n]
            set_box(fnode, fx, fy, fw, fh)
            out[fnode.get(XMI + "id")] = (ax + fx, ay + HEAD + fy, fw, fh)
    return out


def drop_edges(dg, keep):
    """remove connectors for which keep(DEdge) is False (display only, the model is unchanged)"""
    drop = set()
    for e in list(dg.iter("ownedDiagramElements")):
        if e.get(XMI + "type") == "diagram:DEdge" and not keep(e):
            drop.add(e.get("uid")); e.getparent().remove(e)
    for e in list(gmf(dg).iter("edges")):
        if e.get("element") in drop:
            e.getparent().remove(e)


def hide_end_labels(dg):
    for e in gmf(dg).iter("edges"):
        for c in e.findall("children"):
            if c.get("type") in ("6002", "6003"):
                c.set("visible", "false")


def label_mid(e, dy=-12):
    for c in e.findall("children"):
        lc = c.find("layoutConstraint")
        if lc is not None:
            lc.attrib.pop("x", None)
            lc.set("y", str(dy) if c.get("type") == "6001" else "0")


def bend(e, pts):
    """pts: absolute points from the edge's source to its target"""
    for tag in ("sourceAnchor", "targetAnchor"):
        for a in e.findall(tag):
            e.remove(a)
    (sx, sy), (tx, ty) = pts[0], pts[-1]
    s = "$".join(f"[{int(px - sx)}, {int(py - sy)}, {int(px - tx)}, {int(py - ty)}]" for px, py in pts)
    bp = e.find("bendpoints")
    if bp is not None:
        bp.set("points", s)


def anchor(e, tag, rx, ry):
    a = etree.SubElement(e, tag)
    a.set(XMI + "type", "notation:IdentityAnchor"); a.set(XMI + "id", f"{e.get(XMI + 'id')}_{tag}")
    a.set("id", f"({rx:.3f},{ry:.3f})")


def straighten(dg, boxes, gap=26, align=False):
    """edges between boxes without ports: straight centre to centre, label in the middle; several edges between
    the same two boxes are drawn side by side"""
    cen = {k: (x + w / 2, y + h / 2) for k, (x, y, w, h) in boxes.items()}
    groups = defaultdict(list)
    for e in gmf(dg).iter("edges"):
        s, t = e.get("source"), e.get("target")
        if s in cen and t in cen:
            groups[frozenset((s, t))].append(e)
    for lst in groups.values():
        n = len(lst)
        for i, e in enumerate(lst):
            s, t = e.get("source"), e.get("target")
            (sx, sy), (tx, ty) = cen[s], cen[t]
            d = (i - (n - 1) / 2) * gap
            ln = max(((tx - sx) ** 2 + (ty - sy) ** 2) ** 0.5, 1)
            ox, oy = -(ty - sy) / ln * d, (tx - sx) / ln * d
            if sorted((s, t)) != [s, t]:
                ox, oy = -ox, -oy
            if align:  # boxes side by side or one above the other: a straight vertical / horizontal line
                (ax, ay, aw, ah), (bx_, by_, bw, bh) = boxes[s], boxes[t]
                lo, hi = max(ax, bx_), min(ax + aw, bx_ + bw)
                if hi - lo >= 10:
                    sx = tx = (lo + hi) / 2 + (i - (n - 1) / 2) * gap
                    ox = oy = 0
                else:
                    lo, hi = max(ay, by_), min(ay + ah, by_ + bh)
                    if hi - lo >= 10:
                        sy = ty = (lo + hi) / 2 + (i - (n - 1) / 2) * min(gap, (hi - lo) / max(n, 1))
                        ox = oy = 0
            bend(e, [(sx + ox, sy + oy), (tx + ox, ty + oy)])
            if n > 1 or align:
                for k, tag, (px, py) in ((s, "sourceAnchor", (sx + ox, sy + oy)), (t, "targetAnchor", (tx + ox, ty + oy))):
                    x, y, w, h = boxes[k]
                    anchor(e, tag, (px - x) / w, (py - y) / h)
            label_mid(e)
            if n > 1:
                for c in e.findall("children"):
                    lc = c.find("layoutConstraint")
                    if lc is not None and c.get("type") == "6001":  # GMF offsets follow the edge direction:
                        sgn = 1 if sorted((s, t)) == [s, t] else -1   # undo it so the labels really separate
                        lc.set("x", str(int(sgn * (i - (n - 1) / 2) * 140)))


def tree_edges(dg, boxes, style="bus"):
    """breakdown links, routed from the parent (higher box) to the child.
    bus: down from the parent to a bus line, across, down into the child's top.
    spine: down a vertical line under the parent's centre, then right into the child's left side."""
    for e in gmf(dg).iter("edges"):
        s, t = e.get("source"), e.get("target")
        if s not in boxes or t not in boxes:
            continue
        p, c = (s, t) if boxes[s][1] < boxes[t][1] else (t, s)
        px, py, pw, ph = boxes[p]
        cx, cy, cw, ch = boxes[c]
        pcx, ccx, ccy = px + pw / 2, cx + cw / 2, cy + ch / 2
        if style == "spine":
            pts = [(pcx, py + ph / 2), (pcx, ccy), (ccx, ccy)]
        else:
            bus = py + ph + (cy - py - ph) / 2
            pts = [(pcx, py + ph / 2), (pcx, bus), (ccx, bus), (ccx, ccy)]
        bend(e, pts if p == s else pts[::-1])
        for lab in e.findall("children"):
            lab.set("visible", "false")
        if style == "spine":  # Capella's tree router would ignore the spine: route it rectilinear instead
            for st in e.findall("styles"):
                if st.get("routing"):
                    st.set("routing", "Rectilinear")
            de = next((d for d in dg.iter("ownedDiagramElements") if d.get("uid") == e.get("element")), None)
            if de is not None and de.find("ownedStyle") is not None:
                de.find("ownedStyle").set("routingStyle", "manhattan")


def port_edges(dg, boxes, high=False, detour=None):
    """edges whose ends are ports/pins: move each end to the side of its owner that faces the other owner, spread
    the ends along that side, draw straight. boxes: GMF id -> absolute box of any owner (component, function)."""
    g = gmf(dg)
    parent = {}

    def walk(n):
        for c in n.findall("children"):
            parent[c.get(XMI + "id")] = n
            walk(c)
    walk(g)
    node_of = {n.get(XMI + "id"): n for n in g.iter("children")}

    def owner(pid):
        n = parent.get(pid)
        while n is not None and n.get(XMI + "id") not in boxes:
            n = parent.get(n.get(XMI + "id"))
        return None if n is None else n.get(XMI + "id")

    ends_on = defaultdict(list)
    plan = []
    for e in g.findall("edges"):
        s_, t_ = e.get("source"), e.get("target")
        os_, ot_ = owner(s_), owner(t_)
        if os_ is None or ot_ is None or os_ == ot_:
            continue
        for me, mo, oo, which in ((s_, os_, ot_, "s"), (t_, ot_, os_, "t")):
            x, y, w, h = boxes[mo]
            ox, oy, ow, oh = boxes[oo]
            dx, dy = ox + ow / 2 - x - w / 2, oy + oh / 2 - y - h / 2
            side = ("R" if dx > 0 else "L") if abs(dx) * h >= abs(dy) * w else ("B" if dy > 0 else "T")
            ends_on[(mo, side)].append((e, which, (ox + ow / 2, oy + oh / 2), me))
        plan.append((e, os_, ot_))
    pos = {}
    for (mo, side), lst in ends_on.items():
        x, y, w, h = boxes[mo]
        lst.sort(key=lambda r: r[2][1] if side in "LR" else r[2][0])
        n = len(lst)
        for i, (e, which, _, me) in enumerate(lst):
            f = (i + 1) / (n + 1)
            if high and side in "LR" and h <= 80:
                f = 0.62 + 0.2 * f  # keep pins clear of the function name
            if side in "LR":
                px, py = (x + w if side == "R" else x), y + h * f
            else:
                px, py = x + w * f, (y + h if side == "B" else y)
            pos[(id(e), which)] = (px, py)
            nd = node_of.get(me)
            if nd is not None:
                set_box(nd, px - x - 5, py - y - 5, 10, 10)
    pair = defaultdict(list)
    for e, os_, ot_ in plan:
        pair[frozenset((os_, ot_))].append(e)
    for e, os_, ot_ in plan:
        pts = [pos[(id(e), "s")], pos[(id(e), "t")]]
        if detour is not None:
            pts = detour(os_, ot_, *pts) or pts
        bend(e, pts)
        label_mid(e)
        grp = pair[frozenset((os_, ot_))]
        if len(grp) > 1:  # labels of edges between the same two boxes: staggered along the edges
            i = grp.index(e)
            for c in e.findall("children"):
                lc = c.find("layoutConstraint")
                if lc is not None and c.get("type") == "6001":
                    lc.set("x", str(int((i - (len(grp) - 1) / 2) * 40)))



def indent_edges(dg, boxes, bus_children=()):
    """breakdown links from the higher box (parent) to the child: a spine down from the parent's bottom centre and a
    stub into the child's left side (children sit right of the parent's centre); children listed in bus_children get a bus from the parent's bottom instead"""
    for e in gmf(dg).iter("edges"):
        s, t = e.get("source"), e.get("target")
        if s not in boxes or t not in boxes:
            continue
        p, c = (s, t) if boxes[s][1] < boxes[t][1] else (t, s)
        px, py, pw, ph = boxes[p]
        cx, cy, cw, ch = boxes[c]
        if c in bus_children:
            bus = py + ph + (cy - py - ph) / 2
            pts = [(px + pw / 2, py + ph / 2), (px + pw / 2, bus), (cx + cw / 2, bus), (cx + cw / 2, cy + ch / 2)]
        else:
            pts = [(px + pw / 2, py + ph / 2), (px + pw / 2, cy + ch / 2), (cx + cw / 2, cy + ch / 2)]
        bend(e, pts if p == s else pts[::-1])
        for lab in e.findall("children"):
            lab.set("visible", "false")
        for st in e.findall("styles"):
            if st.get("routing"):
                st.set("routing", "Rectilinear")
        de = next((d for d in dg.iter("ownedDiagramElements") if d.get("uid") == e.get("element")), None)
        if de is not None and de.find("ownedStyle") is not None:
            de.find("ownedStyle").set("routingStyle", "manhattan")


def by_name(dg):
    """name -> GMF node (top level and nested)"""
    names = names_of(dg)
    return {names.get(n.get("element")): n for n in gmf(dg).iter("children") if n.find("layoutConstraint") is not None
            and names.get(n.get("element"))}


def place_named(dg, boxes_by_name):
    """name -> (x, y, w, h) top-left boxes for top-level nodes; returns GMF id -> box"""
    return place(dg, {n: (x + w / 2, y + h / 2, w, h) for n, (x, y, w, h) in boxes_by_name.items()})


FUNC_W, FUNC_H, PAD, GAP = 230, 40, 14, 16


def pack(node, ncols_of, abs_xy, boxes):
    """size a GMF container from its children (bottom-up) and place them in rows; records absolute boxes"""
    comp = compartment(node)
    kids = [] if comp is None else [k for k in comp.findall("children") if k.find("layoutConstraint") is not None]
    if comp is None:
        return FUNC_W, FUNC_H
    n = len(kids)
    if n == 0:
        return 240, 60
    ncol = ncols_of(node, n)
    sizes = []
    for k in kids:
        sizes.append(pack(k, ncols_of, None, {}))  # sizes only, first pass
    rows = [list(range(i, min(i + ncol, n))) for i in range(0, n, ncol)]
    colw = [max(sizes[i][0] for r in rows for j, i in enumerate(r) if j == c) for c in range(ncol)]
    y = PAD
    pos = {}
    for r in rows:
        x = PAD
        for j, i in enumerate(r):
            pos[i] = (x, y)
            x += colw[j] + GAP
        y += max(sizes[i][1] for i in r) + GAP
    w = max(PAD + sum(colw[:len(r)]) + GAP * (len(r) - 1) + PAD for r in rows)
    h = HEAD + y - GAP + PAD
    if abs_xy is not None:
        ax, ay = abs_xy
        for i, k in enumerate(kids):
            kx, ky = pos[i]
            kw, kh = sizes[i]
            set_box(k, kx, ky, kw, kh)
            kabs = (ax + kx, ay + HEAD + ky)
            boxes[k.get(XMI + "id")] = (*kabs, kw, kh)
            pack(k, ncols_of, kabs, boxes)
    return max(w, 240), h


def pack_top(dg, top, x, y, ncols_of, boxes):
    w, h = pack(top, ncols_of, (x, y), boxes)
    set_box(top, x, y, w, h)
    boxes[top.get(XMI + "id")] = (x, y, w, h)
    return w, h


# ================================================================== OA
FC_OF = {}
dg = diagram("[OEBD] T4 Stakeholders")
B, colx = {}, 40
for g, (gname, _) in GROUPS.items():
    B[gname] = (colx, 60, 200, 50)
    y, right = 150, colx + 200
    members = [k for k, v in ENTITIES.items() if v[1] == g]
    for k in members:
        B[ENTITIES[k][0]] = (colx + 120, y, 240, 44)
        right = max(right, colx + 360)
        y += 62
        for k2 in [k2 for k2, v in ENTITIES.items() if v[1] == k]:
            B[ENTITIES[k2][0]] = (colx + 260, y, 70, 61) if ENTITIES[k2][2] else (colx + 260, y, 220, 44)
            right = max(right, colx + 260 + B[ENTITIES[k2][0]][2])
            y += 80
    colx = right + 50
bx = place_named(dg, B)
indent_edges(dg, bx)

dg = diagram("[OCB] T4 Operational Capabilities")
ORDER = ["OC-1", "OC-3", "OC-2", "OC-4", "OC-5"]
OCY = {k: 90 + i * 170 for i, k in enumerate(ORDER)}
B = {f"{k} {OCAPS[k][0]}": (760, OCY[k], 60, 42) for k in ORDER}
ents = list(dict.fromkeys(e for _, who in OCAPS.values() for e in who))
want = {e: sum(OCY[k] for k, (_, who) in OCAPS.items() if e in who) /
        sum(1 for _, who in OCAPS.values() if e in who) for e in ents}
left = ["ships", "mrcc", "hosp", "cc", "operator", "g_auth", "g_host"]
for side, xs in ((left, 120), ([e for e in ents if e not in left], 1240)):
    y_prev = -999
    for e in sorted(side, key=lambda e: want[e]):
        y = max(want[e], y_prev + 75)
        name = (ENTITIES.get(e) or GROUPS.get(e))[0]
        B[name] = (xs, y, 300, 50)
        y_prev = y
straighten(dg, place_named(dg, B))
label_above(dg, [f"{k} {OCAPS[k][0]}" for k in ORDER])

# OAB (SVN): hub and spoke around the station. Control Centre left, UAV straight above (V18 / V19 vertical) with
# the satellites above it, customers on top (MRCC, Ships above the Control Centre, Weather on the UAV side),
# suppliers below (arrows straight up into "Turn UAV around"), Host Site and Authorities right.
# Positions were checked offline: no flow crosses a box.
dg = diagram("[OAB] T4 SVN")
AW, AH = 240, 48


def V(*a):
    return {x: (25, 12 + i * 64, AW, AH) for i, x in enumerate(a)}


def H(*a):
    return {x: (25 + i * 265, 12, AW, AH) for i, x in enumerate(a)}


SVN = {  # entity: (x, y, {activity or "operator": (x, y, w, h) in the entity's compartment})
    "mrcc": (40, 40, V("a_fwd")),
    "ships": (390, 40, H("a_medreq", "a_recv", "a_pay", "a_goods")),
    "awis": (1560, 40, H("a_wxreq", "a_wxuse")),
    "comsat": (770, 280, V("a_c2")), "gnss": (1080, 280, V("a_pos")),
    "uav": (432, 480, H("a_deliver", "a_mission", "a_collect")),  # V18 / V19 pass left of the station title
    "cc": (40, 234, {"a_plan": (25, 76, AW, AH), "a_paystn": (25, 200, AW, AH), "a_fly": (25, 392, AW, AH),
                     "a_archive": (25, 456, AW, AH), "a_order": (25, 578, AW, AH), "a_auth": (25, 642, AW, AH)}),
    "station": (480, 642, {"a_report": (25, 12, AW, AH), "a_comply": (820, 12, AW, AH), "operator": (25, 76, AW, 110),
                           "a_rent": (820, 76, AW, AH), "a_turn": (25, 202, 1035, AH)}),
    "g_auth": (1715, 578, V("a_cert", "a_check")),
    "g_host": (1715, 776, {"a_fees": (25, 12, AW, AH), "a_site": (25, 98, AW, AH)}),
    "maint": (470, 1078, V("a_resupply")), "fuelen": (790, 1078, H("a_fuel", "a_power")),
    "hosp": (1375, 1078, V("a_med")),
}
TITLE = 20  # activities sit below the entity name, not on it
names = names_of(dg)
boxes = {}
for top in gmf(dg).findall("children"):
    n = names.get(top.get("element"))
    k = next((k for k in SVN if (ENTITIES.get(k) or GROUPS.get(k))[0] == n), None)
    if k is None:
        continue
    x, y, slots = SVN[k]
    slots = {a: (rx, ry + TITLE, rw, rh + (TITLE - 8 if a == "operator" else 0)) for a, (rx, ry, rw, rh) in slots.items()}
    w = max(rx + rw for rx, ry, rw, rh in slots.values()) + 25
    h = HEAD + max(ry + rh for rx, ry, rw, rh in slots.values()) + 14
    set_box(top, x, y, w, h)
    label = {(ACTIVITIES[a][1] if a in ACTIVITIES else ENTITIES[a][0]): v for a, v in slots.items()}
    for c in compartment(top).findall("children"):
        cn = names.get(c.get("element"))
        if cn not in label:
            continue
        rx, ry, rw, rh = label[cn]
        set_box(c, rx, ry, rw, rh)
        if cn == ENTITIES["operator"][0]:  # the operator inside the station, with its activity
            acts = [ACTIVITIES[a][1] for a, (own, _) in ACTIVITIES.items() if own == "operator"]
            boxes.update(fill_container(dg, c, {a: (10, 8 + TITLE + i * 64) for i, a in enumerate(acts)},
                                        x + rx, y + HEAD + ry, rw - 36, 56))
        else:
            boxes[c.get(XMI + "id")] = (x + rx, y + HEAD + ry, rw, rh)
straighten(dg, boxes, align=True)
for e in gmf(dg).iter("edges"):  # labels that would sit on a neighbour
    en = names.get(e.get("element")) or ""
    for c in e.findall("children"):
        lc = c.find("layoutConstraint")
        if lc is None or c.get("type") != "6001":
            continue
        if en.startswith("V14"):  # V13 and V14 run close together: V14's name below its line
            lc.set("y", "16")
        elif en.startswith("V7 "):  # clear of "Archive turnaround records"
            lc.set("x", "-110")
        elif en.startswith("V3 "):  # above the Control Centre title
            lc.set("x", "-50")
        elif en.startswith("V18"):  # right of its line, clear of the Station Operator box
            lc.set("y", "170")

# ================================================================== SA
dg = diagram("[MCB] T4 Mission and Capabilities")
CORDER = ["SC-2", "SC-1", "SC-3", "SC-4", "SC-5"]
B = {MISSION[0]: (150, 420, 44, 44)}
for i, k in enumerate(CORDER):
    B[f"{k} {CAPS[k][0]}"] = (640, 100 + i * 190, 44, 44)
AORD = ["cc", "uav", "op", "med", "sat", "grid", "fuel", "env"]
for i, a in enumerate(AORD):
    B[SA_ACTORS[a][0]] = (1180, 60 + i * 118, 46, 84) if SA_ACTORS[a][1] else (1180, 60 + i * 118, 110, 70)
straighten(dg, place(dg, B))
label_above(dg, [MISSION[0]] + [f"{k} {CAPS[k][0]}" for k in CORDER])

dg = diagram("[SFBD] T4 System Functions")
B = {F0[0]: (40 + 415 * 4.5 - 150, 40, 300, 50)}
bus = set()
colx = 40
for g, (gname, _) in FGROUPS.items():
    B[gname] = (colx, 160, 210, 50)
    for i, k in enumerate(k for k, v in FUNCS.items() if v[1] == g):
        B[FUNCS[k][2]] = (colx + 125, 240 + i * 66, 250, 50)
    colx += 415
bx = place_named(dg, B)
nm = names_of(dg)
gid = {n.get(XMI + "id") for n in gmf(dg).findall("children") if nm.get(n.get("element")) in
       {v[0] for v in FGROUPS.values()}}
indent_edges(dg, bx, bus_children=gid)

dg = diagram(f"[SDFB] {FC1_NAME}")
hide_end_labels(dg)
keep = {SA_X[k][2] for k in SA_X if (SA_X[k][0], SA_X[k][1]) in set(zip(FC1, FC1[1:]))}
ALL_X = {v[2] for v in SA_X.values()}
drop_edges(dg, lambda e: e.get("name") not in ALL_X or e.get("name") in keep)
B = {}
for i, f in enumerate(FC1):
    r, c = divmod(i, 5)
    if r % 2 == 1:
        c = 4 - c
    B[FUNCS[f][2]] = (360 + c * 420, 60 + r * 210, 270, 70)
B[FC1_NAME] = (60, 60, 30, 30)
port_edges(dg, {k: v for k, v in place_named(dg, B).items() if v[2] > 100}, high=True)

dg = diagram("[SAB] T4 System and Actors")
names = names_of(dg)
FW, FH, FP = 250, 46, 84
sysf = [k for k, v in FUNCS.items() if v[0] == "sys"]
NC = 5
SXB, SYB = 720, 120
SWB = 30 + NC * (FW + 30)
SHB = HEAD + 40 + ((len(sysf) + NC - 1) // NC) * FP
NCE = defaultdict(int)  # boundary component exchanges per actor
for a_, b_, *_ in SA_X.values():
    oa_, ob_ = FUNCS[a_][0], FUNCS[b_][0]
    if oa_ != ob_:
        NCE[oa_ if oa_ != "sys" else ob_] += 1
CONT = {SYSTEM_NAME: (SXB, SYB, SWB, SHB)}
SLOTS = {SYSTEM_NAME: {FUNCS[k][2]: (30 + (i % NC) * (FW + 30), 20 + (i // NC) * FP) for i, k in enumerate(sysf)}}


def actor_box(a, x, y):
    fl = [k for k, v in FUNCS.items() if v[0] == a]
    h = max(HEAD + 30 + len(fl) * 62, 46 * NCE[a] + 40)
    CONT[SA_ACTORS[a][0]] = (x, y, 300, h)
    step = (h - HEAD - 30) / max(len(fl), 1)
    SLOTS[SA_ACTORS[a][0]] = {FUNCS[k][2]: (25, 15 + i * step) for i, k in enumerate(fl)}
    return h


yl = SYB - 80
for a in ("cc", "op", "med", "grid"):
    yl += actor_box(a, 40, yl) + 70
XR = SXB + SWB + 300
yr = 40
for a in ("sat", "uav", "fuel"):
    yr += actor_box(a, XR, yr) + 70
actor_box("env", SXB + SWB / 2 - 150, max(SYB + SHB, yl, yr) + 160)
boxes = {}
for top in gmf(dg).findall("children"):
    n = names.get(top.get("element"))
    if n in CONT:
        x, y, w, h = CONT[n]
        set_box(top, x, y, w, h)
        boxes[top.get(XMI + "id")] = (x, y, w, h)
        boxes.update(fill_container(dg, top, SLOTS[n], x, y, FW, FH))
LEFT_X, RIGHT_X = 40, XR


def sab_detour(a, b, ps, pt):
    """actor to actor across the system: around the system box, over the top or under the bottom"""
    xa, xb = boxes[a][0], boxes[b][0]
    if {xa, xb} != {LEFT_X, RIGHT_X} or boxes[a][2] != 300 or boxes[b][2] != 300:
        return None
    ys = (ps[1] + pt[1]) / 2
    yb = SYB - 40 if ys < SYB + SHB / 2 else SYB + SHB + 50
    xl, xr = LEFT_X + 300 + 50, RIGHT_X - 60
    (x1, x2) = (xl, xr) if ps[0] < pt[0] else (xr, xl)
    return [ps, (x1, ps[1]), (x1, yb), (x2, yb), (x2, pt[1]), pt]


port_edges(dg, boxes, detour=sab_detour)

dg = diagram("[MSM] Mission Manager Phases")
SW_, SH_, SPX, SPY = 270, 120, 580, 300
B = {"Initial": (40, 125, 30, 30)}
for i, (name, *_) in enumerate(STATES):
    r, c = divmod(i, 5)
    if r == 1:
        c = 4 - c
    B[name] = (140 + c * SPX, 80 + r * SPY, SW_, SH_)
bx = place_named(dg, B)
straighten(dg, bx)
nm = names_of(dg)
sid = {nm.get(n.get("element")): n.get(XMI + "id") for n in gmf(dg).findall("children")}
a_, b_, _ = DIVERT
na, nb = sid[STATES[a_][0]], sid[STATES[b_][0]]
for e in gmf(dg).iter("edges"):
    if e.get("source") == na and e.get("target") == nb:
        (ax, ay, aw, ah), (bx_, by_, bw, bh) = bx[na], bx[nb]
        low = ay + ah + 70
        bend(e, [(ax + aw / 2, ay + ah / 2), (ax + aw / 2, low), (bx_ + bw / 2, low), (bx_ + bw / 2, by_ + bh / 2)])
        for c in e.findall("children"):
            lc = c.find("layoutConstraint")
            if lc is not None:
                lc.set("x", "0"); lc.set("y", "14")

# ================================================================== LA
dg = diagram("[LCBD] T4 Logical Components")
B = {LA_SYSTEM: (900, 40, 300, 56)}
for i, k in enumerate(COMPS):
    B[COMPS[k][0]] = (40 + i * 300, 200, 270, 56)
for i, k in enumerate(SA_ACTORS):
    B[SA_ACTORS[k][0]] = (40 + i * 260, 360, 46, 84) if SA_ACTORS[k][1] else (40 + i * 260, 360, 220, 56)
tree_edges(dg, place_named(dg, B))

CELL = {"SS1": (0, 1), "SS6": (1, 0), "SC": (1, 1), "SS2": (2, 1), "SS4": (0, 2), "SS5": (1, 2), "SS3": (2, 2)}
ACELL = {"cc": (1, -1), "sat": (2, -1), "env": (0, -1), "med": (-1, 1), "uav": (3, 1), "grid": (-1, 2),
         "op": (1, 3), "fuel": (2, 3)}
CN = {COMPS[k][0]: k for k in COMPS}
CN.update({SA_ACTORS[k][0]: k for k in SA_ACTORS})


def lab_layout(dname, cw, ch_of, colx, rowy, sysbox, actor_xy, fn=False):
    dg = diagram(dname)
    drop_edges(dg, (lambda e: False) if fn else (lambda e: "ByDelegation" not in e.find("actualMapping").get("href")))
    names = names_of(dg)
    boxes = {}
    SX_, SY_, SW_, SH_ = sysbox

    def funcs(node, ax, ay, k):
        if fn:
            fl = [FUNCS[f][2] for f in FUNCS if LA_OWNER[f] == k]
            boxes.update(fill_container(dg, node, {f: (20, 12 + i * 56) for i, f in enumerate(fl)}, ax, ay,
                                        cw - 40, 44))

    for tnode in gmf(dg).findall("children"):
        n = names.get(tnode.get("element"))
        if n == LA_SYSTEM:
            set_box(tnode, SX_, SY_, SW_, SH_)
            for sub in compartment(tnode).findall("children"):
                k = CN.get(names.get(sub.get("element")))
                if k in CELL:
                    c, r = CELL[k]
                    x, y = colx[c], rowy[r]
                    set_box(sub, x, y, cw, ch_of(k))
                    boxes[sub.get(XMI + "id")] = (SX_ + x, SY_ + HEAD + y, cw, ch_of(k))
                    funcs(sub, SX_ + x, SY_ + HEAD + y, k)
        elif CN.get(n) in ACELL:
            k = CN[n]
            x, y = actor_xy(k)
            set_box(tnode, x, y, cw, ch_of(k))
            boxes[tnode.get(XMI + "id")] = (x, y, cw, ch_of(k))
            funcs(tnode, x, y, k)
    if not fn:
        port_edges(dg, boxes)


COLX, ROWY = [60, 760, 1460], [60, 560, 1060]
SYSB = (520, 340, 1460 + 300 + 60, HEAD + 1060 + 120 + 60)


def la_actor_xy(k):
    c, r = ACELL[k]
    if r == -1:
        return SYSB[0] + COLX[c], 60
    if r == 3:
        return SYSB[0] + COLX[c], SYSB[1] + SYSB[3] + 160
    return (40 if c == -1 else SYSB[0] + SYSB[2] + 220), SYSB[1] + HEAD + ROWY[r]


lab_layout("[LAB] T4 LA Subsystems and Interfaces", 300, lambda k: 120, COLX, ROWY, SYSB, la_actor_xy)
nfun = defaultdict(int)
for f in FUNCS:
    nfun[LA_OWNER[f]] += 1


def hfun(k):
    return HEAD + 30 + nfun[k] * 56


RH = [max(hfun(k) for k, (c, r) in CELL.items() if r == row) for row in range(3)]
RY = [40, 40 + RH[0] + 80, 40 + RH[0] + RH[1] + 160]
CX = [40, 460, 880]
SYSF = (420, 40, 880 + 340 + 40, HEAD + RY[2] + RH[2] + 40)


def la_actor_xy_f(k):
    c, r = ACELL[k]
    left = [a for a in ACELL if a in ("cc", "op", "med", "grid")]
    right = [a for a in ACELL if a not in left]
    col = left if k in left else right
    i = col.index(k)
    y = 40 + sum(hfun(a) + 50 for a in col[:i])
    return (40 if k in left else SYSF[0] + SYSF[2] + 60), y


lab_layout("[LAB] T4 LA Functions Allocated to Subsystems", 340, hfun, CX, RY, SYSF, la_actor_xy_f, fn=True)

# ================================================================== PA
dg = diagram("[PCBD] T4 Physical Breakdown")
BW_, IND = 250, 145  # box width; children start right of the parent's centre
B = {SYSTEM_NAME: (40, 40, 220, 50)}
y = 140
for k, (bname, *_) in BEHAVIOURS.items():
    B[bname] = (170, y, BW_, 44)
    y += 58
bottom = y
x = 480
tops_names = []


def subtree(k, x, y):
    B[NODES[k][0]] = (x, y, BW_, 44)
    y += 58
    for k2 in [k2 for k2, v in NODES.items() if v[1] == k]:
        y = subtree(k2, x + IND, y)
    return y


def depth(k):
    kids = [k2 for k2, v in NODES.items() if v[1] == k]
    return 1 + max((depth(k2) for k2 in kids), default=0)


for t in TOPS:
    B[NODES[t][0]] = (x, 140, BW_, 50)
    tops_names.append(NODES[t][0])
    yy = 220
    for k2 in [k2 for k2, v in NODES.items() if v[1] == t]:
        yy = subtree(k2, x + IND, yy)
    bottom = max(bottom, yy)
    x += IND * (depth(t) - 1) + BW_ + 60
xa, ya = 40, bottom + 80
for a in SA_ACTORS:
    B[SA_ACTORS[a][0]] = (xa, ya, 220, 50)
    yy = ya + 80
    for pk, pname in ACTOR_PARTS.get(a, []):
        B[pname] = (xa + 130, yy, 230, 44)
        yy += 58
    xa += 400 if a in ACTOR_PARTS else 260
bx = place_named(dg, B)
nm = names_of(dg)
topid = {n.get(XMI + "id") for n in gmf(dg).findall("children") if nm.get(n.get("element")) in tops_names}
indent_edges(dg, bx, bus_children=topid)

SYS_COLS = {SYSTEM_NAME: 4, NODES["SS2"][0]: 2}


def ncols_dep(node, n, names=None):
    nm_ = ALLNAMES.get(node.get("element"))
    if nm_ in SYS_COLS:
        return SYS_COLS[nm_]
    if nm_ in BEH_NAMES:
        return 1
    return 1 if n <= 2 else 2


# physical links: Station Control (field-bus and LAN hub) in the middle, the subsystems around it, each actor
# next to the subsystem it is linked to
RING = [["SS1", "SS4", "SS3"], ["SS6", "SC", "SS2"], [None, "SS5", None]]
RING_ACT = {"grid": ("L", 0), "sat": ("L", 1), "cc": ("L", 2), "fuel": ("R", 0), "uav": ("R", 1), "op": ("B", 0),
            "med": ("B", 1), "env": ("B", 2)}
RGAP = 130


def ring_links(dg, tops, sysn, names, boxes):
    SX0, SY0 = 520, 40
    kids = {names.get(c.get("element")): c for c in compartment(sysn).findall("children")}
    ring = [[k if k and NODES[k][0] in kids else None for k in r] for r in RING]
    size = {k: pack(kids[NODES[k][0]], ncols_dep, None, {}) for row in ring for k in row if k}
    colw = [max([size[r[c]][0] for r in ring if r[c]] or [0]) for c in range(3)]
    rowh = [max([size[k][1] for k in r if k] or [0]) for r in ring]
    for ri, r in enumerate(ring):
        for ci, k in enumerate(r):
            if not k:
                continue
            w, h = size[k]
            rx = PAD + sum(colw[:ci]) + RGAP * ci + (colw[ci] - w) / 2
            ry = PAD + sum(rowh[:ri]) + RGAP * ri
            node = kids[NODES[k][0]]
            set_box(node, rx, ry, w, h)
            ab = (SX0 + rx, SY0 + HEAD + ry)
            boxes[node.get(XMI + "id")] = (*ab, w, h)
            pack(node, ncols_dep, ab, boxes)
    SWL = PAD * 2 + sum(colw) + RGAP * 2
    SHL = HEAD + PAD * 2 + sum(rowh) + RGAP * 2
    set_box(sysn, SX0, SY0, SWL, SHL)
    boxes[sysn.get(XMI + "id")] = (SX0, SY0, SWL, SHL)
    yl = yr = SY0
    xb = SX0
    for t in tops:
        k = next((a for a, v in SA_ACTORS.items() if v[0] == names.get(t.get("element"))), None)
        if k is None:
            continue
        w, h = pack(t, lambda node, n_: 1, None, {})
        side, _ = RING_ACT[k]
        if side == "L":
            pack_top(dg, t, SX0 - 200 - w, yl, lambda node, n_: 1, boxes); yl += h + 160
        elif side == "R":
            pack_top(dg, t, SX0 + SWL + 200, yr, lambda node, n_: 1, boxes); yr += h + 160
        else:
            pack_top(dg, t, xb, SY0 + SHL + 120, lambda node, n_: 1, boxes); xb += w + 120
    port_edges(dg, boxes)


BEH_NAMES = {v[0] for v in BEHAVIOURS.values()}
for dname in ("[PAB] T4 Deployment: Behaviours on Nodes", "[PAB] T4 Physical Links"):
    dg = diagram(dname)
    links = "Links" in dname
    drop_edges(dg, (lambda e: "PAB_PhysicalLink" in e.find("actualMapping").get("href")) if links
               else (lambda e: False))
    ALLNAMES = names_of(dg)
    boxes = {}
    tops = gmf(dg).findall("children")
    sysn = next(t for t in tops if ALLNAMES.get(t.get("element")) == SYSTEM_NAME)
    if links:
        ring_links(dg, tops, sysn, ALLNAMES, boxes)
        continue
    sw, sh = pack_top(dg, sysn, 420, 40, ncols_dep, boxes)
    yl, yr = 40, 40
    for t in tops:
        n = ALLNAMES.get(t.get("element"))
        k = next((a for a, v in SA_ACTORS.items() if v[0] == n), None)
        if k is None:
            continue
        w, h = pack(t, lambda node, n_: 1, None, {})
        if k in ("cc", "op", "grid", "med"):
            pack_top(dg, t, 40, yl, lambda node, n_: 1, boxes)
            yl += h + 60
        else:
            pack_top(dg, t, 420 + sw + 200, yr, lambda node, n_: 1, boxes)
            yr += h + 60
    if links:
        port_edges(dg, boxes)

# ================================================================== scenarios: wider lifelines
for d in list(root.iter("ownedRepresentationDescriptors")):
    if not d.get("name").startswith("[ES]"):
        continue
    for i, ll in enumerate(gmf(diagram(d.get("name"))).findall("children")):
        b = ll.find("layoutConstraint")
        if b is None or b.get("width") is None or b.get("x") is None:
            continue
        for body in ll.findall("children"):
            for st in body.findall("children"):
                lc = st.find("layoutConstraint")
                if lc is not None and lc.get("width") == "100":
                    lc.set("width", "230"); lc.set("x", str(5 - 115))

# notes on scenario diagrams (ES_NOTES): a GMF note shape at the top right
for name, text in ES_NOTES.items():
    g = gmf(diagram(f"[ES] {name}"))
    right = max((int(c.find("layoutConstraint").get("x", 0)) + int(c.find("layoutConstraint").get("width", 0))
                 for c in g.findall("children") if c.find("layoutConstraint") is not None), default=600)
    note = etree.SubElement(g, "children")
    note.set(XMI + "type", "notation:Shape"); note.set(XMI + "id", "_note" + name.split()[0].replace("-", ""))
    note.set("type", "Note"); note.set("fontName", "Segoe UI"); note.set("description", text)
    note.set("fillColor", "13369343"); note.set("lineColor", "6737151")
    c = etree.SubElement(note, "children"); c.set(XMI + "type", "notation:BasicDecorationNode")
    c.set(XMI + "id", note.get(XMI + "id") + "d"); c.set("type", "Description")
    b = etree.SubElement(note, "layoutConstraint"); b.set(XMI + "type", "notation:Bounds")
    b.set(XMI + "id", note.get(XMI + "id") + "b")
    b.set("x", str(right + 40)); b.set("y", "10"); b.set("width", "300"); b.set("height", "44")

# unsynchronized: Capella keeps the diagrams as laid out here and does not re-add hidden lines on opening
for d in root:
    if d.tag.endswith("DSemanticDiagram"):
        d.set("synchronized", "false")

tree.write(AIRD, xml_declaration=True, encoding="UTF-8")
print("layout done")

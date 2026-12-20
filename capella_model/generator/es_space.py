"""Spread the messages of scenario diagrams vertically so labels, guards and duration labels do not overlap.
Usage: python es_space.py <path/to/Project.aird> ["ES name" ...]   (default: every [ES] diagram)
Works on the GMF layout Capella stores after a refresh: each message keeps its order, only the gaps grow.
"""
import sys

from lxml import etree

XMI = "{http://www.omg.org/XMI}"
GAP = 44        # between two messages
TOP = 46        # from a fragment / operand top (its guard) to the first message in it
END = 22        # from the last message to the bottom of its fragment
AFTER = 34      # from a fragment bottom to the next message
HEADER = 48     # from the lifeline headers to the first message


def gmf(dg):
    return next(a for a in dg.findall("ownedAnnotationEntries") if a.get("source") == "GMF_DIAGRAMS").find("data")


def bounds(n):
    b = n.find("layoutConstraint")
    return b, {k: int(b.get(k, 0)) for k in ("x", "y", "width", "height")}


def space(dg):
    g = gmf(dg)
    heads, lifelines, obs, frags = [], {}, [], []
    for top in g.findall("children"):
        b, r = bounds(top)
        kids = [c for c in top.findall("children") if c.get("type") == "3001"]
        if top.get("type") == "2001" and kids:           # lifeline header with its lifeline
            heads.append(r)
            lb, lr = bounds(kids[0])
            lifelines[kids[0].get(XMI + "id")] = (top, kids[0], r["y"] + lr["y"], lr["height"])
        elif top.get("type") == "2001":                  # observation point (end of a duration)
            obs.append((top, b, r))
        elif top.get("type") == "2002":                  # combined fragment
            ops = []
            for c in top.iter("children"):
                if c.get("type") == "3008":
                    ob, orr = bounds(c)
                    ops.append((c, ob, orr))
            frags.append((top, b, r, ops))
    if not lifelines:
        return False
    top0, ll0, ly, lh = next(iter(lifelines.values()))
    centre = ly + lh / 2
    msgs = []
    for e in g.findall("edges"):
        if e.get("type") == "4001" and e.get("source") in lifelines:
            p = e.find("bendpoints").get("points").split("$")[0].strip("[]").split(",")
            msgs.append((e, centre + int(p[1])))
    if not msgs:
        return False

    # events in vertical order: (old y, kind, ref)
    ev = [(y, "msg", e) for e, y in msgs]
    for top, b, r, ops in frags:
        ev.append((r["y"], "ftop", top))
        for c, ob, orr in ops:
            ev.append((r["y"] + orr["y"], "otop", c))
        ev.append((r["y"] + r["height"], "fend", top))
    order = {"ftop": 0, "otop": 1, "msg": 2, "fend": 3}
    ev.sort(key=lambda t: (t[0], order[t[1]]))
    need = {("msg", "msg"): GAP, ("ftop", "otop"): 30, ("otop", "msg"): TOP, ("ftop", "msg"): TOP,
            ("msg", "fend"): END, ("fend", "msg"): AFTER, ("fend", "ftop"): 16, ("msg", "ftop"): 24,
            ("otop", "otop"): 30, ("fend", "fend"): 10, ("msg", "otop"): 20}
    head_bottom = max(h["y"] + h["height"] for h in heads)
    new, prev_y, prev_k = {}, head_bottom, "head"
    for y, k, ref in ev:
        want = HEADER if prev_k == "head" else need.get((prev_k, k), 20)
        ny = max(prev_y + want, y if prev_k == "head" else prev_y + (y - old_prev))
        new[id(ref), k] = ny
        prev_y, prev_k, old_prev = ny, k, y
    newy = {id(e): new[id(e), "msg"] for e, _ in msgs}
    return g, lifelines, obs, frags, msgs, newy, new, centre, ly, lh


# message labels a duration bracket would cut through: shift them along their line (px, + = to the right)
NUDGE = {"ES-2a De-ice and self-test": {"ER-I-4 wired MAVLink (UAV side)": 40, "ER-I-4 wired MAVLink {": 10},
         "ES-2b Energy and parcel": {"ER-M-2 lift battery installed": 50, "ER-M-3 removed lift battery": 120}}


def nudge(dg, g, name):
    names = {e.get("uid"): e.get("name") or "" for e in dg.iter("ownedDiagramElements")}
    for e in g.findall("edges"):
        en = names.get(e.get("element"), "")
        dx = next((v for k, v in NUDGE.get(name, {}).items() if en.startswith(k)), None)
        if dx is None:
            continue
        src = e.get("source"); tgt = e.get("target")
        xs = {n.get(XMI + "id"): int(n.find("layoutConstraint").get("x", 0))
              for n in g.findall("children") if n.find("layoutConstraint") is not None}
        par = {c.get(XMI + "id"): n.get(XMI + "id") for n in g.findall("children") for c in n.findall("children")}
        rightward = xs.get(par.get(src), 0) < xs.get(par.get(tgt), 0)  # GMF offsets follow the line direction
        for c in e.findall("children"):
            if c.get("type") == "6001":
                c.find("layoutConstraint").set("x", str(dx if rightward else -dx))


def apply(dg, name="", durations_clear=True):
    res = space(dg)
    if not res:
        return
    g, lifelines, obs, frags, msgs, newy, new, centre, ly, lh = res
    old_of = {id(e): y for e, y in msgs}
    # duration labels sit at the middle of their bracket: keep that middle off any message line
    if durations_clear:
        for _ in range(20):
            moved = False
            ends = durations(g, obs, msgs)
            for a, b in ends:
                ya, yb = newy[id(a)], newy[id(b)]
                mid = (ya + yb) / 2
                for e, _ in msgs:
                    ye = newy[id(e)]
                    d = mid - ye
                    if not (-30 < d < 14 and ya < ye < yb):
                        continue
                    # label on or just above a message line: move that message (and all below) down, or
                    # move everything below it down, whichever is the smaller step
                    incl = d < -8
                    shift = 2 * (d + 30) + 2 if incl else 2 * (14 - d) + 2
                    for e2, _ in msgs:
                        if newy[id(e2)] > ye or (incl and e2 is e):
                            newy[id(e2)] += shift
                    for key in list(new):
                        if key[1] != "msg" and new[key] > ye:
                            new[key] += shift
                    moved = True
                    break
                if moved:
                    break
            if not moved:
                break
    last = max(list(newy.values()) + [v for (k, kind), v in new.items() if kind == "fend"])
    nh = max(lh, int(last - ly + 60))
    ncentre = ly + nh / 2
    for top, ll, y0, h in lifelines.values():
        ll.find("layoutConstraint").set("height", str(nh))
        for c in ll.findall("children"):                 # end-of-lifeline marker
            if c.get("type") == "3001":
                c.find("layoutConstraint").set("y", str(nh))
    for e, y in msgs:
        dy = int(round(newy[id(e)] - ncentre))
        e.find("bendpoints").set("points", f"[0, {dy}, 0, {dy}]$[0, {dy}, 0, {dy}]")
    # observation points follow the message they sit on
    for top, b, r in obs:
        cy = r["y"] + r["height"] / 2
        e, y = min(msgs, key=lambda t: abs(t[1] - cy))
        b.set("y", str(int(round(r["y"] + newy[id(e)] - y))))
    for top, b, r, ops in frags:
        ny, ne = new[id(top), "ftop"], new[id(top), "fend"]
        b.set("y", str(int(ny))); b.set("height", str(int(ne - ny)))
        for c, ob, orr in ops:
            oy = new[id(c), "otop"] - ny
            ob.set("y", str(int(oy))); ob.set("height", str(int(ne - ny - oy)))
    nudge(dg, g, name)


def durations(g, obs, msgs):
    """(start message, finish message) of each duration bracket, through its observation points"""
    near = {}
    for top, b, r in obs:
        cy = r["y"] + r["height"] / 2
        near[top.get(XMI + "id")] = min(msgs, key=lambda t: abs(t[1] - cy))[0]
    out = []
    for e in g.findall("edges"):
        if e.get("type") == "4002" and e.get("source") in near and e.get("target") in near:
            out.append((near[e.get("source")], near[e.get("target")]))
    return out


def main(aird, only):
    tree = etree.parse(aird)
    root = tree.getroot()
    for d in root.iter("ownedRepresentationDescriptors"):
        n = d.get("name")
        if n.startswith("[ES]") and (not only or n[5:] in only):
            uid = d.get("repPath")[1:]
            apply(next(e for e in root if e.get("uid") == uid), n[5:])
            print("spaced", n)
    tree.write(aird, xml_declaration=True, encoding="UTF-8")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2:])

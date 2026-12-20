"""Add empty Sirius diagram shells to a Capella .aird (filled by Capella refresh)."""
import uuid
from lxml import etree

NSMAP = {
    "xmi": "http://www.omg.org/XMI",
    "xsi": "http://www.w3.org/2001/XMLSchema-instance",
    "description": "http://www.eclipse.org/sirius/description/1.1.0",
    "description_2": "http://www.eclipse.org/sirius/diagram/description/1.1.0",
    "diagram": "http://www.eclipse.org/sirius/diagram/1.1.0",
    "viewpoint": "http://www.eclipse.org/sirius/1.1.0",
    "filter": "http://www.eclipse.org/sirius/diagram/description/filter/1.1.0",
    "sequence": "http://www.eclipse.org/sirius/diagram/sequence/2.0.0",
    "description_3": "http://www.eclipse.org/sirius/diagram/sequence/description/2.0.0",
}
for _k in ["capellacommon:common", "capellacore:core", "cs:cs", "ctx:ctx", "epbs:epbs",
           "fa:fa", "information:information", "interaction:interaction", "la:la",
           "oa:oa", "pa:pa"]:
    _p, _u = _k.split(":")
    NSMAP["org.polarsys.capella.core.data." + _p] = (
        "http://www.polarsys.org/capella/core/%s/7.0.0" % _u)
XMI = "{%s}" % NSMAP["xmi"]
VP = "platform:/plugin/org.polarsys.capella.core.sirius.analysis/description/"
ODESIGN = {
    "oa": ("oa.odesign", "Operational%20Analysis"),
    "sa": ("context.odesign", "System%20Analysis"),
    "la": ("logical.odesign", "Logical%20Architecture"),
    "pa": ("physical.odesign", "Physical%20Architecture"),
    "common": ("common.odesign", "Common"),
}


def su():
    return "_" + uuid.uuid4().hex[:22]


def load(aird):
    parser = etree.XMLParser(remove_blank_text=False)
    tree = etree.parse(aird, parser)
    root = tree.getroot()
    if etree.QName(root).localname != "XMI" or "sequence" not in (root.nsmap or {}):
        # rebuild root with the namespaces we need
        new = etree.Element(XMI + "XMI", nsmap=NSMAP)
        new.set(XMI + "version", "2.0")
        for c in list(root):
            new.append(c)
        tree._setroot(new)
        root = new
    return tree, root


def add_diagram(root, capella_file, name, layer, rep, target_xtype, target_uuid, filters=(), seq=False):
    odesign, vpname = ODESIGN[layer]
    rep_enc = rep.replace(" ", "%20")
    rep_href = f"{VP}{odesign}#//@ownedViewpoints[name='{vpname}']/@ownedRepresentations[name='{rep_enc}']"
    analysis = root.find("{%s}DAnalysis" % NSMAP["viewpoint"])
    view = None
    for v in analysis.findall("ownedViews"):
        vp = v.find("viewpoint")
        if vp is not None and vp.get("href").startswith(VP + odesign):
            view = v
    assert view is not None, odesign
    duid = su()
    target_href = f"{capella_file}#{target_uuid}"
    desc = etree.SubElement(view, "ownedRepresentationDescriptors")
    desc.set(XMI + "type", "viewpoint:DRepresentationDescriptor")
    desc.set("uid", su())
    desc.set("name", name)
    desc.set("repPath", "#" + duid)
    d = etree.SubElement(desc, "description")
    d.set(XMI + "type", "description_3:SequenceDiagramDescription" if seq else "description_2:DiagramDescription")
    d.set("href", rep_href)
    t = etree.SubElement(desc, "target")
    t.set(XMI + "type", target_xtype)
    t.set("href", target_href)

    dg = etree.SubElement(root, "{%s}SequenceDDiagram" % NSMAP["sequence"] if seq
                          else "{%s}DSemanticDiagram" % NSMAP["diagram"])
    dg.set("uid", duid)
    d = etree.SubElement(dg, "description")
    d.set(XMI + "type", "description_3:SequenceDiagramDescription" if seq else "description_2:DiagramDescription")
    d.set("href", rep_href)
    for f in filters:
        af = etree.SubElement(dg, "activatedFilters")
        af.set(XMI + "type", "filter:CompositeFilterDescription")
        af.set("href", rep_href + f"/@filters[name='{f}']")
    fv = etree.SubElement(dg, "filterVariableHistory")
    fv.set(XMI + "type", "diagram:FilterVariableHistory")
    fv.set("uid", su())
    al = etree.SubElement(dg, "activatedLayers")
    al.set(XMI + "type", "description_2:Layer")
    al.set("href", rep_href + "/@defaultLayer")
    t = etree.SubElement(dg, "target")
    t.set(XMI + "type", target_xtype)
    t.set("href", target_href)
    return duid


def save(tree, aird):
    tree.write(aird, xml_declaration=True, encoding="UTF-8")


def mapping_href(layer, rep, path):
    """path like "@containerMappings[name='OAB_Entity1']/@subNodeMappings[name='OAB_Activity']"."""
    odesign, vpname = ODESIGN[layer]
    rep_enc = rep.replace(" ", "%20")
    return (f"{VP}{odesign}#//@ownedViewpoints[name='{vpname}']/@ownedRepresentations"
            f"[name='{rep_enc}']/@defaultLayer/" + path.replace(" ", "%20"))


def find_diagram(root, duid):
    for e in root:
        if e.get("uid") == duid:
            return e


def add_node(parent_el, capella_file, obj, mapping, container=False):
    """Add a DNode / DNodeContainer before the diagram's <description> child."""
    el = etree.Element("ownedDiagramElements")
    el.set(XMI + "type", "diagram:DNodeContainer" if container else "diagram:DNode")
    el.set("uid", su())
    el.set("name", obj.name)
    if not container:
        el.set("width", "10"); el.set("height", "4"); el.set("resizeKind", "NSEW")
    for tag in ("target", "semanticElements"):
        t = etree.SubElement(el, tag)
        t.set(XMI + "type", obj.xtype)
        t.set("href", f"{capella_file}#{obj.uuid}")
    am = etree.SubElement(el, "actualMapping")
    am.set(XMI + "type", "description_2:ContainerMapping" if container else "description_2:NodeMapping")
    am.set("href", mapping)
    # diagram elements must come before <description>; container children
    # go into ownedDiagramElements of the container
    anchor = parent_el.find("description") if parent_el.tag.endswith("Diagram") else None
    if anchor is not None:
        anchor.addprevious(el)
    else:
        first_non = parent_el.find("actualMapping")
        if first_non is not None and parent_el.tag == "ownedDiagramElements":
            # children of a container go after target/semanticElements, before style/mapping
            first_non.addprevious(el)
        else:
            parent_el.append(el)
    return el

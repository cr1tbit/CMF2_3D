"""
TechDraw verification sheets for the CMF Phone 2 Pro model.

Two A3 pages that mirror the official drawings:
    Page_Dimensions  - left/back/right/front + top/bottom edge views (DEVICE - DIMENSIONS)
    Page_Screws      - back view with screw placement callouts       (SCREW PLACEMENTS)

Every dimension is a real TechDraw dimension attached to projected model
vertices, so the value shown is MEASURED from the 3D geometry, not copied from
the build parameters. Each page also carries a table: drawing value vs model.

Run standalone (re-creates the pages inside the existing FCStd):
    freecadcmd techdraw_sheets.py      # pages + console report
    freecad    techdraw_sheets.py      # also exports PDFs
"""
import os
import FreeCAD as App
from FreeCAD import Vector as V


def log(*a):
    """print to the real terminal (GUI mode redirects print to the report view)"""
    import sys
    sys.__stdout__.write(" ".join(str(x) for x in a) + "\n")
    sys.__stdout__.flush()

HERE = os.path.dirname(os.path.abspath(__file__))
TEMPLATE = "/usr/share/freecad/Mod/TechDraw/Templates/ISO/A3_Landscape_blank.svg"

import math
import sys
sys.path.insert(0, HERE)
import params as P  # noqa: E402

W, H, T = P.W, P.H, P.T
XH, YH = W / 2, H / 2

# key 3D points of the model (only used to *find* the projected vertices;
# the dimension value comes from whatever vertex TechDraw actually has there)
SCREW = {k.split("_")[1].lower(): V(x, y, P.FRAME_TOP) for k, (x, y, _) in P.SCREWS.items()}
PILL_LENS_Y = P.PILL_LENS[0]
CAM_Y = P.CAMS["Cam_Main"][1]

# Special point specs (resolved against the model at sheet build time):
#   "MID:<object>"   -> cosmetic vertex at the middle of that solid's bounding box
#   "CIRCLE:<r>@x,y" -> projected circle/arc edge of radius r near (x, y) (for Diameter)

# view definitions: name -> (Direction, XDirection, page X, page Y)
VIEWS_P1 = {
    "Left":   (V(-1, 0, 0), V(0, 0, 1), 45, 150),
    "Back":   (V(0, 0, 1), V(1, 0, 0), 130, 150),
    "TopEdge": (V(0, 1, 0), V(1, 0, 0), 130, 255),
    "BottomEdge": (V(0, -1, 0), V(1, 0, 0), 130, 47),
    "Right":  (V(1, 0, 0), V(0, 0, -1), 210, 150),
    "Front":  (V(0, 0, -1), V(-1, 0, 0), 300, 150),
}
VIEWS_P2 = {
    "Back2":  (V(0, 0, 1), V(1, 0, 0), 190, 148),
}

# dimensions: (drawing label, drawing value, view, type, 3D point A, 3D point B, text offset (x, y) from view centre)
DIMS_P1 = [
    ("Width", 78.0, "Front", "DistanceX", V(XH, YH - 10, 3), V(-XH, YH - 10, 3), (0, -8)),
    ("Height", 164.17, "Front", "DistanceY", V(XH - 10, YH, 3), V(XH - 10, -YH, 3), (52, 0)),
    ("Thickness", 7.8, "Right", "DistanceX", V(XH, -YH + 20, 0), V(XH, -YH + 20, 7.8), (0, -20)),
    ("Ring protrusion", 2.517, "Left", "DistanceX", V(-XH, CAM_Y, T), V(-XH, CAM_Y, T + P.CAM_RING_H), (12, 95)),
    ("Pill protrusion", 2.28, "Right", "DistanceX", V(XH, PILL_LENS_Y, T), V(XH, PILL_LENS_Y, T + P.PILL_H), (-14, 95)),
    ("Panel thickness (0.8)", 0.8, "Left", "DistanceX", V(-XH, -YH + 10, 7.0), V(-XH, -YH + 10, 7.8), (6, -95)),
    ("Screw to edge", 4.0, "Back", "DistanceX", SCREW["right"], V(XH, YH - 10, 7.0), (40, 60)),
    ("Screw notch", 6.4, "Back", "DistanceY", SCREW["right"] + V(0, 3.2, 0.8), SCREW["right"] + V(0, -3.2, 0.8), (48, 34)),
    ("Dial diameter", P.DIAL_D, "Back", "Diameter", "CIRCLE:%f@%f,%f" % (P.DIAL_R, P.DIAL_CX, P.DIAL_CY), None, (2, -58)),
    ("Volume btn from bottom", None, "Right", "DistanceY", "MID:Btn_Volume", V(XH, -YH, 3.9), (14, -34)),
    ("Power btn from bottom", None, "Left", "DistanceY", "MID:Btn_Power", V(-XH, -YH, 3.9), (-13, -34)),
    ("Ess. Key from bottom", None, "Left", "DistanceY", "MID:Btn_EssentialKey", V(-XH, -YH, 3.9), (-24, -44)),
]
DIMS_P2 = [
    ("Top screw X", 23.656, "Back2", "DistanceX", SCREW["left"], SCREW["top"], (-22, 92)),
    ("Top to mid screws", 43.58, "Back2", "DistanceY", SCREW["top"], SCREW["left"], (-50, 56)),
    ("Mid screws X", 69.23, "Back2", "DistanceX", SCREW["left"], SCREW["right"], (0, 22)),
    ("Mid to bottom screw", 98.43, "Back2", "DistanceY", SCREW["left"], SCREW["bottom"], (-50, -15)),
    ("Diagonal", 120.24, "Back2", "Distance", SCREW["bottom"], SCREW["right"], (10, -20)),
    ("Panel inset", 0.65, "Back2", "DistanceX", V(XH - 0.65, -30, 7.8), V(XH, -30, 7.0), (52, -90)),
]

TOL = 0.02   # mm, match tolerance along the measured axis


def _clear(doc):
    for o in list(doc.Objects):
        if o.TypeId.startswith("TechDraw::"):
            try:
                doc.removeObject(o.Name)
            except Exception:
                pass


def _sources(doc):
    return [o for o in doc.Objects if o.TypeId == "Part::Feature"]


def _make_page(doc, name, label):
    page = doc.addObject("TechDraw::DrawPage", name)
    page.Label = label
    tpl = doc.addObject("TechDraw::DrawSVGTemplate", name + "_Template")
    tpl.Template = TEMPLATE
    page.Template = tpl
    return page


def _make_views(doc, page, specs, dim_specs=()):
    views = {}
    for name, (d, xd, px, py) in specs.items():
        v = doc.addObject("TechDraw::DrawViewPart", name)
        page.addView(v)
        v.Source = _sources(doc)
        v.Direction, v.XDirection = d, xd
        v.ScaleType = "Custom"
        v.Scale = 1.0
        v.X, v.Y = px, py
        v.HardHidden = False
        v.SmoothVisible = False
        v.Caption = ""
        views[name] = v
    doc.recompute()
    _wait_for(views.values())
    # cosmetic vertices for "MID:" dimension targets. Added once the view has geometry,
    # without forcing a recompute (that deadlocks with the GUI's threaded HLR).
    # (makeCosmeticVertex3d() mirrors Y in FreeCAD 1.1, so place them in 2D view coords.)
    for spec in dim_specs:
        if spec[2] in views and isinstance(spec[4], str) and spec[4].startswith("MID:"):
            v = views[spec[2]]
            v.makeCosmeticVertex(v.projectPoint(_mid(doc, spec[4])) - _offset(v, None))
    return views


def _wait_for(views, timeout=60.0):
    """In GUI mode TechDraw runs HLR in a worker thread; pump events until done."""
    if not App.GuiUp:
        return
    import time
    from PySide import QtCore
    t0 = time.time()
    while time.time() - t0 < timeout:
        QtCore.QCoreApplication.processEvents()
        if all(v.getVisibleEdges() for v in views):
            break
        time.sleep(0.1)
    else:
        log("hlr TIMEOUT", [(v.Name, len(v.getVisibleEdges() or [])) for v in views])


def _view_vertices(v):
    return [v.getVertexByIndex(i).Point for i in range(len(v.getVisibleVertexes()))]


def _offset(v, verts):
    """Find the 2D offset between projectPoint() and TechDraw's centred vertex coords."""
    import Part
    bb = Part.makeCompound([o.Shape for o in v.Source]).BoundBox
    c = v.projectPoint(bb.Center)
    # refine: snap a known silhouette extreme (min x) of projected 3D bbox corners
    return V(c.x, c.y, 0)


def _find_vertex(v, verts, off, p3, axis):
    t = v.projectPoint(p3) - off
    best, bi = None, None
    for i, q in enumerate(verts):
        if axis in ("x", "xy") and abs(q.x - t.x) > TOL:
            continue
        if axis in ("y", "xy") and abs(q.y - t.y) > TOL:
            continue
        d = (q - t).Length
        if best is None or d < best:
            best, bi = d, i
    return bi, t


def _mid(doc, spec):
    return doc.getObject(spec[4:]).Shape.optimalBoundingBox().Center


def _find_circle(v, off, spec):
    r, xy = spec[7:].split("@")
    r = float(r)
    t = v.projectPoint(V(*[float(c) for c in xy.split(",")], 0)) - off
    for i in range(len(v.getVisibleEdges())):
        e = v.getEdgeByIndex(i)
        c = getattr(e, "Curve", None)
        if hasattr(c, "Radius") and abs(c.Radius - r) < 0.01 and (V(c.Center.x, c.Center.y, 0) - V(t.x, t.y, 0)).Length < 0.05:
            return i
    return None


def _make_dims(doc, page, views, specs, prefix):
    cache = {}
    results = []
    for k, (label, ref, vname, typ, pa, pb, (tx, ty)) in enumerate(specs):
        v = views[vname]
        if isinstance(pa, str) and pa.startswith("MID:"):
            pa = _mid(doc, pa)
        if vname not in cache:
            verts = _view_vertices(v)
            cache[vname] = (verts, _offset(v, verts))
        verts, off = cache[vname]
        if typ == "Diameter":
            ie = _find_circle(v, off, pa)
            if ie is None:
                log("!! %-24s could not find circle edge" % label)
                results.append((label, ref, None))
                continue
            d = doc.addObject("TechDraw::DrawViewDimension", "%s_Dim%02d" % (prefix, k))
            d.Type = typ
            d.MeasureType = "Projected"
            d.References2D = [(v, ["Edge%d" % ie])]
            d.FormatSpec = "\u2300%.3f"
            page.addView(d)
            d.X, d.Y = tx, ty
            results.append((label, ref, d))
            continue
        axis = {"DistanceX": "x", "DistanceY": "y", "Distance": "xy"}[typ]
        ia, ta = _find_vertex(v, verts, off, pa, axis)
        ib, tb = _find_vertex(v, verts, off, pb, axis)
        if ia is None or ib is None:
            log("!! %-24s could not find vertex (A=%s B=%s) targets %s %s" % (label, ia, ib, ta, tb))
            results.append((label, ref, None))
            continue
        d = doc.addObject("TechDraw::DrawViewDimension", "%s_Dim%02d" % (prefix, k))
        d.Type = typ
        d.MeasureType = "Projected"
        d.References2D = [(v, ["Vertex%d" % ia, "Vertex%d" % ib])]
        d.FormatSpec = "%.3f"
        page.addView(d)
        d.X, d.Y = tx, ty
        results.append((label, ref, d))
    doc.recompute()
    out = []
    for label, ref, d in results:
        val = d.getRawValue() if d is not None else None
        out.append((label, ref, val))
    return out


def _table(doc, page, rows, name, px, py):
    lines = ["%-22s %8s   %8s %8s" % ("CHECK", "drawing", "model", "delta")]
    for label, ref, val in rows:
        if ref is None:
            lines.append("%-22s %8s   %8s" % (label, "-", "n/a" if val is None else "%.3f" % val))
        elif val is None:
            lines.append("%-22s %8.3f   %8s" % (label, ref, "n/a"))
        else:
            flag = "" if abs(val - ref) < 0.01 else "  <<"
            lines.append("%-22s %8.3f   %8.3f %+8.3f%s" % (label, ref, val, val - ref, flag))
    lines = [l.replace(" ", " ") for l in lines]   # SVG collapses plain spaces
    a = doc.addObject("TechDraw::DrawViewAnnotation", name)
    page.addView(a)
    a.Text = lines
    a.TextStyle = "Normal"
    a.Font = "DejaVu Sans Mono"
    a.TextSize = 2.8
    a.X, a.Y = px, py
    return lines


def _title(doc, page, name, text, px, py):
    a = doc.addObject("TechDraw::DrawViewAnnotation", name)
    page.addView(a)
    a.Text = [text]
    a.TextSize = 6.0
    a.X, a.Y = px, py


def export_view_dxf(view, path):
    """Export a TechDraw view's visible geometry as a 1:1 mm DXF, centred on the
    phone footprint (DXF origin = model origin) instead of the view's page position."""
    import tempfile
    import TechDraw
    if abs(view.Scale - 1.0) > 1e-9:
        raise ValueError("view must be at scale 1 for a 1:1 DXF")
    tmp = tempfile.NamedTemporaryFile(suffix=".dxf", delete=False).name
    TechDraw.writeDXFView(view, tmp)
    lines = open(tmp).read().splitlines()
    os.remove(tmp)
    dx, dy = view.X.Value if hasattr(view.X, "Value") else view.X, view.Y.Value if hasattr(view.Y, "Value") else view.Y
    in_entities = False
    out = []
    for i in range(0, len(lines) - 1, 2):
        code, val = lines[i], lines[i + 1]
        c = code.strip()
        if c == "2" and val.strip() == "ENTITIES":
            in_entities = True
        elif c == "0" and val.strip() == "ENDSEC":
            in_entities = False
        if in_entities and c in ("10", "11", "12", "13"):
            val = "%.6f" % (float(val) - dx)
        elif in_entities and c in ("20", "21", "22", "23"):
            val = "%.6f" % (float(val) - dy)
        out += [code, val]
    with open(path, "w") as f:
        f.write("\n".join(out) + "\n")
    log("dxf:", path)


def make_sheets(doc, out_dir=os.path.join(HERE, "output")):
    os.makedirs(out_dir, exist_ok=True)
    log("sheets: start")
    _clear(doc)
    p1 = _make_page(doc, "Page_Dimensions", "Device - Dimensions")
    v1 = _make_views(doc, p1, VIEWS_P1, DIMS_P1)
    r1 = _make_dims(doc, p1, v1, DIMS_P1, "P1")
    t1 = _table(doc, p1, r1, "P1_Check", 345, 32)
    _title(doc, p1, "P1_Title", "CMF PHONE 2 PRO - DEVICE DIMENSIONS (model check)", 300, 280)

    p2 = _make_page(doc, "Page_Screws", "Screw placements")
    v2 = _make_views(doc, p2, VIEWS_P2, DIMS_P2)
    r2 = _make_dims(doc, p2, v2, DIMS_P2, "P2")
    t2 = _table(doc, p2, r2, "P2_Check", 345, 40)
    _title(doc, p2, "P2_Title", "CMF PHONE 2 PRO - SCREW PLACEMENTS (model check)", 300, 280)
    doc.recompute()
    _wait_for(list(v1.values()) + list(v2.values()))
    export_view_dxf(v2["Back2"], os.path.join(out_dir, "CMF_Phone_2_Pro_back.dxf"))

    log("\n".join(t1 + [""] + t2).replace(" ", " "))

    if App.GuiUp:
        try:
            import TechDrawGui
            for p in (p1, p2):
                log("sheets: exporting", p.Name)
                TechDrawGui.exportPageAsPdf(p, os.path.join(out_dir, p.Name + ".pdf"))
                TechDrawGui.exportPageAsSvg(p, os.path.join(out_dir, p.Name + ".svg"))
        except Exception as ex:
            log("PDF/SVG export failed:", ex)
    return p1, p2


if not getattr(App, "_CMF_NO_AUTORUN", False):   # FreeCAD doesn't set __name__ == "__main__"
    path = os.path.join(HERE, "CMF_Phone_2_Pro.FCStd")
    doc = App.openDocument(path)
    make_sheets(doc)
    doc.save()
    log("saved", path)

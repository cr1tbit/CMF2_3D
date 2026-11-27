"""
CMF Phone 2 Pro - 1st pass 3D model, built from the official dimension drawings.

Run:
    ./build.sh                                 # everything, windowless (recommended)
    freecadcmd build_cmf_phone2pro.py          # geometry + sheets + FCStd + STEP + DXF (no colors/PDF/PNG)

Outputs: CMF_Phone_2_Pro.FCStd here, previews in img/, STEP/DXF/PDF/SVG in output/.

Coordinate system (mm):
    origin = centre of the phone footprint, front glass face at Z=0
    +X = right when looking at the BACK, +Y = top, +Z = out of the back
    -> Viewing from +Z (top view) matches the "back" drawing 1:1.

Dimension sources:
    [D] dimensioned in drawing      [M] measured from drawing pixels (~5.91 px/mm)
    [G] guess / assumption, to be refined
"""
import os
import FreeCAD as App
import Part
from FreeCAD import Vector as V


def log(*a):
    """print to the real terminal (GUI mode redirects print to the report view)"""
    import sys
    sys.__stdout__.write(" ".join(str(x) for x in a) + "\n")
    sys.__stdout__.flush()

OUT_DIR = os.path.dirname(os.path.abspath(__file__))   # project dir (FCStd lives here)
IMG_DIR = os.path.join(OUT_DIR, "img")                 # preview renders
EXPORT_DIR = os.path.join(OUT_DIR, "output")           # STEP, DXF, sheet PDFs/SVGs

# ----------------------------------------------------------------- parameters
import sys
sys.path.insert(0, OUT_DIR)
from params import *  # noqa: E402,F401,F403

# ----------------------------------------------------------------- helpers
def rrect(w, h, r, z0, t, cx=0.0, cy=0.0):
    """Plan-view rounded rectangle prism."""
    b = Part.makeBox(w, h, t, V(cx - w / 2, cy - h / 2, z0))
    if r > 0:
        b = b.makeFillet(r, [e for e in b.Edges if _is_z_edge(e)])
    return b


def _is_z_edge(e):
    p0, p1 = e.Vertexes[0].Point, e.Vertexes[-1].Point
    return abs(p0.x - p1.x) < 1e-6 and abs(p0.y - p1.y) < 1e-6


def stadium(cx, cy, w, l, z0, t, along="y"):
    """Pill shape: width w, overall length l, along Y (or X)."""
    r = w / 2
    s = l - w
    if along == "y":
        box = Part.makeBox(w, s, t, V(cx - r, cy - s / 2, z0))
        c1 = Part.makeCylinder(r, t, V(cx, cy - s / 2, z0))
        c2 = Part.makeCylinder(r, t, V(cx, cy + s / 2, z0))
    else:
        box = Part.makeBox(s, w, t, V(cx - s / 2, cy - r, z0))
        c1 = Part.makeCylinder(r, t, V(cx - s / 2, cy, z0))
        c2 = Part.makeCylinder(r, t, V(cx + s / 2, cy, z0))
    return box.fuse([c1, c2]).removeSplitter()


def side_stadium(x, w, h, z, depth, face_y):
    """Pill hole in the top/bottom edge face (normal +/-Y), w along X, h along Z."""
    d = V(0, 1 if face_y < 0 else -1, 0)
    y0 = face_y - d.y * 1.0
    r = h / 2
    s = w - h
    box = Part.makeBox(s, depth + 1, h, V(x - s / 2, min(y0, y0 + d.y * (depth + 1)), z - r))
    c1 = Part.makeCylinder(r, depth + 1, V(x - s / 2, y0, z), d)
    c2 = Part.makeCylinder(r, depth + 1, V(x + s / 2, y0, z), d)
    return box.fuse([c1, c2])


def edge_hole(x, z, d, depth, face_y):
    dirv = V(0, 1 if face_y < 0 else -1, 0)
    return Part.makeCylinder(d / 2, depth + 1, V(x, face_y - dirv.y * 1.0, z), dirv)


def fillet_top(shape, r, z):
    edges = [e for e in shape.Edges if abs(e.BoundBox.ZMin - z) < 1e-4 and abs(e.BoundBox.ZMax - z) < 1e-4]
    try:
        return shape.makeFillet(r, edges)
    except Exception as ex:
        log("fillet skipped:", ex)
        return shape


# ----------------------------------------------------------------- geometry
def build():
    parts = {}

    # --- frame (mid-chassis) between glass and back panel
    frame = rrect(W, H, R_CORNER, GLASS_T, FRAME_TOP - GLASS_T)
    perim = [e for e in frame.Edges if not _is_z_edge(e)]
    frame = frame.makeFillet(EDGE_FILLET, perim)
    cuts = [side_stadium(USBC[0], USBC[1], USBC[2], PORT_Z, 7.0, -H / 2)]
    cuts += [edge_hole(x, PORT_Z, SPK_D, 3.0, -H / 2) for x in SPK_X]
    cuts += [edge_hole(MIC_BOTTOM_X, PORT_Z, MIC_D, 3.0, -H / 2),
             edge_hole(MIC_TOP_X, 3.4, MIC_D, 3.0, +H / 2),
             edge_hole(SIM_PIN_X, PORT_Z, 0.9, 2.0, -H / 2)]
    # SIM tray: shallow outline groove
    sim_out = side_stadium(SIM[0], SIM[1], SIM[2], PORT_Z, 0.3, -H / 2)
    sim_in = side_stadium(SIM[0], SIM[1] - 0.3, SIM[2] - 0.3, PORT_Z, 0.3, -H / 2)
    cuts.append(sim_out.cut(sim_in))
    # top earpiece slit at glass/frame seam [G]
    cuts.append(Part.makeBox(16.0, 1.2, 0.35, V(-8.0, H / 2 - 1.0, GLASS_T)))
    frame = frame.cut(Part.makeCompound(cuts))
    parts["Frame"] = frame

    # --- front glass, split into bezel + active display
    glass = rrect(W - 2 * GLASS_INSET, H - 2 * GLASS_INSET, R_CORNER - GLASS_INSET, 0, GLASS_T)
    front_edges = [e for e in glass.Edges if not _is_z_edge(e) and e.BoundBox.ZMax < 1e-4]
    glass = glass.makeFillet(0.4, front_edges)
    disp_prism = rrect(W - 2 * DISPLAY_INSET, H - 2 * DISPLAY_INSET, DISPLAY_R, -1, GLASS_T + 2)
    selfie = Part.makeCylinder(SELFIE[2] / 2, GLASS_T, V(SELFIE[0], SELFIE[1], 0))
    parts["Glass_Bezel"] = glass.cut(disp_prism)
    parts["Display"] = glass.common(disp_prism).cut(selfie)
    parts["Selfie_Cam"] = selfie

    # --- back panel (screw-on cover)
    panel = rrect(W - 2 * PANEL_INSET, H - 2 * PANEL_INSET, R_CORNER - PANEL_INSET, FRAME_TOP, PANEL_T)
    notches = []
    for name, (x, y, opening) in SCREWS.items():
        r = SCREW_NOTCH_D / 2
        notches.append(Part.makeCylinder(r, 5, V(x, y, FRAME_TOP - 1)))
        if opening == "top":
            notches.append(Part.makeBox(2 * r, 10, 5, V(x - r, y, FRAME_TOP - 1)))
        elif opening == "left":
            notches.append(Part.makeBox(10, 2 * r, 5, V(x - 10, y - r, FRAME_TOP - 1)))
        else:
            notches.append(Part.makeBox(10, 2 * r, 5, V(x, y - r, FRAME_TOP - 1)))
    notches.append(Part.makeCylinder(DIAL_R + DIAL_GAP, 5, V(DIAL_CX, DIAL_CY, FRAME_TOP - 1)))
    panel = panel.cut(Part.makeCompound(notches))
    panel = fillet_top(panel, 0.3, T)
    parts["Back_Panel"] = panel

    # --- screws
    for name, (x, y, _) in SCREWS.items():
        h = SCREW_HEAD_TOP - FRAME_TOP
        s = Part.makeCylinder(SCREW_HEAD_D / 2, h, V(x, y, FRAME_TOP))
        s = s.cut(Part.makeCylinder(1.0, 1, V(x, y, SCREW_HEAD_TOP - 0.25)))   # centre recess
        s = s.cut(Part.makeBox(SCREW_HEAD_D + 1, 0.5, 1, V(x - SCREW_HEAD_D / 2 - 0.5, y - 0.25, SCREW_HEAD_TOP - 0.25)))
        parts[name] = s

    # --- camera rings + lenses
    for name, (x, y) in CAMS.items():
        top = T + CAM_RING_H
        ring = Part.makeCylinder(CAM_RING_D / 2, CAM_RING_H + 0.1, V(x, y, T - 0.1))
        ring = fillet_top(ring, 0.4, top)
        ring = ring.cut(Part.makeCylinder(CAM_LENS_D / 2, 2, V(x, y, top - 1.0)))
        parts[name + "_Ring"] = ring
        parts[name + "_Lens"] = Part.makeCylinder(CAM_LENS_D / 2, 0.4, V(x, y, top - 1.0))
        # notch the panel underneath (ring sits in a pocket)
    panel_cut = [Part.makeCylinder(CAM_RING_D / 2, 1, V(x, y, T - 0.1)) for x, y in CAMS.values()]

    # pill: flat plate (PILL_PLATE_H proud) + raised lens ring (PILL_H proud); flash flush with plate
    top = T + PILL_H
    ly, ring_d, lens_d = PILL_LENS
    plate_top = T + PILL_PLATE_H
    ring = Part.makeCylinder(ring_d / 2, PILL_H + 0.1, V(PILL_X, ly, T - 0.1))
    ring = fillet_top(ring, 0.4, top)
    ring = ring.cut(Part.makeCylinder(lens_d / 2, 2, V(PILL_X, ly, top - 0.8)))
    parts["Cam_Pill_Ring"] = ring
    parts["Cam_Pill_Lens"] = Part.makeCylinder(lens_d / 2, 0.4, V(PILL_X, ly, top - 0.8))
    flash = Part.makeCylinder(FLASH[1] / 2, PILL_PLATE_H + 0.1, V(PILL_X, FLASH[0], T - 0.1))
    plate = stadium(PILL_X, PILL_Y, PILL_W, PILL_L, T - 0.1, PILL_PLATE_H + 0.1)
    plate = plate.cut(Part.makeCylinder(ring_d / 2, 1, V(PILL_X, ly, T - 0.5))).cut(flash)
    parts["Cam_Pill"] = plate
    parts["Flash"] = flash
    panel_cut.append(stadium(PILL_X, PILL_Y, PILL_W, PILL_L, T - 0.1, 1))
    parts["Back_Panel"] = parts["Back_Panel"].cut(Part.makeCompound(panel_cut))

    # --- accessory dial
    dial = Part.makeCylinder(DIAL_R, DIAL_TOP - FRAME_TOP, V(DIAL_CX, DIAL_CY, FRAME_TOP))
    parts["Accessory_Dial"] = dial

    # --- side buttons
    for name, side, y, length in BUTTONS:
        # stadium profile in the side face (Y-Z), extruded along X, 0.2 embedded in the frame
        x0 = side * W / 2 - (0.2 if side > 0 else BTN_PROUD)
        r, s, dx = BTN_H / 2, length - BTN_H, BTN_PROUD + 0.2
        b = Part.makeBox(dx, s, BTN_H, V(x0, y - s / 2, BTN_Z - r))
        b = b.fuse([Part.makeCylinder(r, dx, V(x0, y + k * s / 2, BTN_Z), V(1, 0, 0)) for k in (-1, 1)]).removeSplitter()
        x_out = side * (W / 2 + BTN_PROUD)
        outer = [e for e in b.Edges if abs(e.BoundBox.XMin - x_out) < 1e-4 and abs(e.BoundBox.XMax - x_out) < 1e-4]
        try:
            b = b.makeFillet(BTN_EDGE_R, outer)
        except Exception as ex:
            log("button fillet skipped:", ex)
        parts[name] = b

    return parts


COLORS = {
    "Frame": (0.30, 0.31, 0.33), "Back_Panel": (0.22, 0.23, 0.25),
    "Glass_Bezel": (0.04, 0.04, 0.05), "Display": (0.08, 0.10, 0.14), "Selfie_Cam": (0.0, 0.0, 0.0),
    "Cam_Main_Ring": (0.16, 0.16, 0.17), "Cam_Second_Ring": (0.16, 0.16, 0.17), "Cam_Pill": (0.16, 0.16, 0.17), "Cam_Pill_Ring": (0.16, 0.16, 0.17),
    "Cam_Main_Lens": (0.02, 0.02, 0.03), "Cam_Second_Lens": (0.02, 0.02, 0.03), "Cam_Pill_Lens": (0.02, 0.02, 0.03),
    "Flash": (0.95, 0.92, 0.80), "Accessory_Dial": (0.85, 0.42, 0.12),
    "Btn_Volume": (0.30, 0.31, 0.33), "Btn_Power": (0.30, 0.31, 0.33), "Btn_EssentialKey": (0.85, 0.42, 0.12),
}


def main():
    name = "CMF_Phone_2_Pro"
    if name in App.listDocuments():
        App.closeDocument(name)
    doc = App.newDocument(name)
    parts = build()
    objs = []
    for pname, shape in parts.items():
        if not shape.isValid():
            log("WARNING invalid shape:", pname)
        o = doc.addObject("Part::Feature", pname)
        o.Shape = shape
        objs.append(o)
    grp = doc.addObject("App::Part", "CMF_Phone_2_Pro")
    grp.addObjects(objs)
    doc.recompute()

    bb = Part.makeCompound([o.Shape for o in objs]).optimalBoundingBox()
    log("Overall bbox: X %.2f  Y %.2f  Z %.2f (Z %.2f..%.2f)" % (bb.XLength, bb.YLength, bb.ZLength, bb.ZMin, bb.ZMax))

    os.makedirs(IMG_DIR, exist_ok=True)
    os.makedirs(EXPORT_DIR, exist_ok=True)
    if App.GuiUp:
        import FreeCADGui as Gui
        for o in objs:
            o.ViewObject.ShapeAppearance = [App.Material(DiffuseColor=COLORS.get(o.Name, (0.5, 0.5, 0.5)))]
        log("gui: rendering previews")
        Gui.ActiveDocument.ActiveView.setAnimationEnabled(False)
        v = Gui.ActiveDocument.ActiveView
        for view, fn in [("viewIsometric", "iso_front"), ("viewTop", "back"), ("viewBottom", "front"),
                         ("viewRear", "top_edge"), ("viewFront", "bottom_edge")]:
            getattr(v, view)()
            v.fitAll()
            v.saveImage(os.path.join(IMG_DIR, "preview_%s.png" % fn), 1600, 1200, "White")
        v.viewAxonometric()
        Gui.SendMsgToActiveView("ViewFit")
        v.setCameraOrientation(App.Rotation(V(1, 1, 0.4), 50).Q)
        v.fitAll()
        v.saveImage(os.path.join(IMG_DIR, "preview_iso_back.png"), 1600, 1200, "White")

    # TechDraw verification sheets (measured from the geometry above)
    import sys
    sys.path.insert(0, OUT_DIR)
    App._CMF_NO_AUTORUN = True
    import techdraw_sheets
    try:
        techdraw_sheets.make_sheets(doc, EXPORT_DIR)
    except Exception:
        import traceback
        log(traceback.format_exc())
        raise

    doc.saveAs(os.path.join(OUT_DIR, name + ".FCStd"))
    Part.export(objs, os.path.join(EXPORT_DIR, name + ".step"))
    log("saved", OUT_DIR)


main()

# Batch mode (see build.sh): quit the GUI once done instead of leaving it open.
if App.GuiUp and os.environ.get("CMF_BATCH"):
    import sys
    sys.stdout.flush()
    os._exit(0)

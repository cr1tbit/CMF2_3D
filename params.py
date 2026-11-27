"""Shared parameters for the CMF Phone 2 Pro model (mm). Used by the build script and the TechDraw sheets.

[D] dimensioned in drawing  [M] measured from drawing pixels  [G] guess / assumption
"""
W, H, T = 78.0, 164.17, 7.8          # [D] footprint + overall body thickness
R_CORNER = 10.0                      # [M] plan-view corner radius
EDGE_FILLET = 0.6                    # [G] front/back perimeter edge rounding
GLASS_T = 0.7                        # [G] front glass thickness
GLASS_INSET = 0.25                   # [G] glass inset from frame edge
DISPLAY_INSET = 3.0                  # [M] active area inset from outline
DISPLAY_R = 7.5                      # [M]
PANEL_T = 0.8                        # [D?] back panel thickness (0.8/0.9 side callouts)
PANEL_INSET = 0.65                   # [D] panel edge to frame edge
FRAME_TOP = T - PANEL_T              # frame back face (panel sits on it)

# screws    [D] 43.58 / 98.43 vertical. The drawing's horizontal dims are inconsistent
# (69.23 + 2*4 != 78), resolved [user]: side screws 4 mm from the edges (-> 70 apart),
# top screw = drawing position (23.656 from a 69.23-spaced left screw) moved 0.4 towards the main cameras.
SCREW_EDGE = 4.0
SCREW_X = W / 2 - SCREW_EDGE
_TOP_X_DRAWING = -69.23 / 2 + 23.656
SCREW_TOP_Y = H / 2 - 4.0
SCREWS = {
    "Screw_Top":   (_TOP_X_DRAWING - 0.4, SCREW_TOP_Y, "top"),
    "Screw_Left":  (-SCREW_X, SCREW_TOP_Y - 43.58, "left"),
    "Screw_Right": (+SCREW_X, SCREW_TOP_Y - 43.58, "right"),
    "Screw_Bottom": (-SCREW_X, SCREW_TOP_Y - 43.58 - 98.43, "left"),
}
SCREW_NOTCH_D = 6.4                  # [D]
SCREW_HEAD_D = 4.0                   # [M]
SCREW_HEAD_TOP = FRAME_TOP + 0.6     # [G] recessed 0.2 below panel

# cameras                             [M] positions/diameters, [D] protrusions
CAM_RING_D, CAM_LENS_D = 17.6, 12.0
CAM_RING_H = 2.517
CAMS = {"Cam_Main": (-28.4, 71.6), "Cam_Second": (-28.4, 50.2)}
PILL_X = _TOP_X_DRAWING - 0.5        # drawing position moved 0.5 towards the main cameras [user]
PILL_Y, PILL_W, PILL_L = 60.9, 10.6, 21.6
PILL_H = 2.28                        # [D] height of the lens ring only
PILL_PLATE_H = 0.1                   # flat pill plate (flush irl; 0.1 so it shows in 3D)
PILL_LENS = (66.5, PILL_W, 9.4)      # (y, outer ring d = pill width, inner lens d) [M]
FLASH = (55.4, 5.2)                  # (y, d) flat, part of the plate [M]

# accessory dial (bottom-right of back) - concentric with the frame corner [M]
DIAL_CX, DIAL_CY = W / 2 - R_CORNER, -H / 2 + R_CORNER
DIAL_D = 19.3                        # [user]
DIAL_R = DIAL_D / 2
DIAL_GAP = 0.5                       # [G] panel clearance around dial
DIAL_TOP = T + 0.2                   # [G] plain disc (single outer circle) [user]

# buttons: (name, side, y-centre, length)   [M]; stadium profile (fully round ends)
BTN_Z, BTN_H, BTN_PROUD = 3.8, 2.4, 0.6
BTN_EDGE_R = 0.25                    # [G] rounding of the button's outer face edges
BUTTONS = [("Btn_Volume", +1, 15.6, 22.0),
           ("Btn_Power", -1, 15.2 - 0.75, 11.3),      # moved 0.75 down [user]
           ("Btn_EssentialKey", -1, -6.4, 8.5)]

# ports (bottom edge, y=-H/2)                [M]
PORT_Z = 3.85
USBC = (0.0, 8.34, 2.56)             # x, w, h
SPK_X = [-25.4, -22.95, -20.5, -18.05, -15.6]
SPK_D = 1.3
MIC_BOTTOM_X, MIC_TOP_X, MIC_D = 9.1, -7.1, 0.9
SIM = (20.0, 17.4, 2.0)              # x, w, h
SIM_PIN_X = 27.0
SELFIE = (0.0, H / 2 - 7.5, 3.4)     # x, y, d  [G]


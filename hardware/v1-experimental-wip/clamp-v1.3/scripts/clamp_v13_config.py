#!/usr/bin/env python3
"""
MI50 Rev 4.5 Precision Dual-Mode FPC Clamp (MI50-R45-CLAMP-V1.3 — True 0.4 mm FDM Edition)
Single Source of Truth: Real-Photo Calibrated Master Dimensions & Zero-Support FDM Helpers.

All V1.2 FDM printability & mechanics defects fixed:
  - 45-deg self-supporting gable steel channels (+0.40 mm Z sag clearance) on 01 & 03
  - 0.20 mm single-layer sacrificial bridges over all bottom hex nut recesses (zero mid-air circles)
  - 02A/02B widened to 5.30 mm (1.10 mm pocket side walls, 0.95 mm conical 45-deg dimple walls, open-end U-channel)
  - 04B-E 1.00 mm M3 bore walls + teardrop horizontal bores + 1.00 mm datum tabs
  - 04 CenterCore exact 45.0-deg side bevels + open-top U-tower + slide-in 45-deg dovetail cap (04F) -> 0 cantilevers
  - 08A true vertex 90-deg V-pivot (L_piv=12.05 mm, L_out=14.00 mm, L_in=56.00 mm -> 4:1, true SF=2.47x!),
    1.725 mm carriage nut walls, 2.00 mm frame-to-lever air gap, tip-to-tip X zero-witness pointer
  - 08B/C 1.425 mm nut roof wall, 1.20 mm open C-slot (zero nozzle fusion!), teardrop bores
  - 09A open-top (+Z) nut pocket with 1.225 mm side walls (up from 0.025 mm!) + teardrop lead-screw bore
  - 09B 1.80 mm silicone-wedge FPC slots (zero fusion, uses 2.0 mm BOM silicone!), >=1.05 mm walls, +0.85 mm stroke clearance
"""

import math
from pathlib import Path
import cadquery as cq
import trimesh
from OCP.BRepCheck import BRepCheck_Analyzer

OUT_ROOT = Path(__file__).resolve().parent.parent
STEP_DIR = OUT_ROOT / "step"
STL_DIR = OUT_ROOT / "stl_print_ready"
STEP_DIR.mkdir(parents=True, exist_ok=True)
STL_DIR.mkdir(parents=True, exist_ok=True)

# ==============================================================================
# MASTER PARAMETRIC DIMENSIONS (mm) — Real-Photo & Rev.6 / Rev 4.5 Calibrated
# ==============================================================================
P_CARD_PITCH = 24.00          # Target watercooled card-to-card pitch (20.32 for 1-slot)
T_CARD = 1.60                 # MI50 PCB thickness (Amphenol Rev.6: 1.60 +- 0.16 mm)
T_FPC = 0.20                  # Rev 4.5 4-layer FPC thickness
T_SIL_COMP = 1.60             # Working compressed silicone thickness (from 2.00 mm Shore 65A-70A)

# Derived Z layers (Card 0 @ Z=0, Card 1 @ Z=P_CARD_PITCH)
Z_C0 = 0.00
Z_C1 = P_CARD_PITCH
Z_SIL_C0_OUT = -(T_CARD / 2.0 + T_FPC + T_SIL_COMP)       # -2.60
Z_SIL_C0_IN  = +(T_CARD / 2.0 + T_FPC + T_SIL_COMP)       # +2.60
Z_SIL_C1_IN  = Z_C1 - (T_CARD / 2.0 + T_FPC + T_SIL_COMP) # +21.40
Z_SIL_C1_OUT = Z_C1 + (T_CARD / 2.0 + T_FPC + T_SIL_COMP) # +26.60

SHOE_FACE_T = 3.00
JAW_THICK_Z = 14.40           # V1.3: +0.80 mm vs V1.2 to accommodate 10.40 mm + 45-deg gable steel channel
Z_JAW0_IN  = Z_SIL_C0_OUT - SHOE_FACE_T                   # -5.60
Z_JAW0_OUT = Z_JAW0_IN - JAW_THICK_Z                      # -20.00
Z_JAW1_IN  = Z_SIL_C1_OUT + SHOE_FACE_T                   # +29.60
Z_JAW1_OUT = Z_JAW1_IN + JAW_THICK_Z                      # +44.00

# Y datum (symmetric axis of Outer Jaw & Floating Shoes = Y_MID)
Y_MID = -2.600                # Midpoint of MI50 gold fingers [-4.00, -1.15]
Y_RIDGE_HI = -1.550           # Upper twin SI pressure ridge
Y_RIDGE_LO = -3.650           # Lower twin SI pressure ridge
Y_FPC_BOT = -4.500            # Unified Outer & Inner FPC y=0 @ -4.50

# Calibrated keep-outs (measured from reference card photograph):
MT31_X, MT31_Y = 46.20, -6.00

# X layout (Datum A = 0.000)
X_BOLT_L = -54.50             # Inside real Long cutout X[-58.3, -50.9], floor Y=-6.8
X_BOLT_R = +33.50             # Inside real Short cutout X[+28.4, +39.8], floor Y=-6.8
TUNE_XS_LONG = [-42.00, -25.50, -9.00]
TUNE_XS_SHORT = [8.50, 21.50]
TUNE_XS_ALL = TUNE_XS_LONG + TUNE_XS_SHORT

# V1.3 08A Flexure X-Stage mounting bolts on symmetry axis Y_MID = -2.60!
# Left mount centered midway between -42.00 and -25.50 -> directly under new 56 mm lever!
X_FLEX_MNT_L = -33.75
X_FLEX_MNT_R = +40.00

# Dual Key-Pin Holes (Coaxial Card+FPC @ -2.60; Card-Only Datum Lock @ -5.25!)
Y_PIN_COAX = Y_MID            # -2.600 mm
Y_PIN_CARD_ONLY = -5.250      # Clears FPC (-4.50) & real card notch (-6.00)
Y_PIN_CARD_MIRROR = 2.0 * Y_MID - Y_PIN_CARD_ONLY  # +0.050 mm (180-deg symmetric 01_Jaw!)

# Jaw Envelope: Y[-11.00, +5.80] clears VRM thermal pad (-11.50) by +0.50 & L514 by +1.60!
JAW_X_MIN = -58.20
JAW_X_MAX = +43.40
JAW_Y_MIN = -11.00
JAW_Y_MAX = +5.80

# Inner M-Valley Arch parameters (Y_bot = -4.50 -> y_fpc = 21.00 exact start of bend zone)
R_MVALLEY = 3.70              # 18.5x t_fpc (IPC-2223 static 4L flex min 12x)
Y_BS_IN = 16.50
L_PLUNGE_IN = (80.0 - 2.0 * (Y_BS_IN - Y_FPC_BOT) - 3.0 * math.pi * R_MVALLEY) / 2.0  # 1.564 mm

# 42-deg PA/PB Cradle geometry
PA_ANG_DEG = 42.0
PA_ANG = math.radians(PA_ANG_DEG)
PA_CA, PA_SA = math.cos(PA_ANG), math.sin(PA_ANG)
PA_X0 = -51.60 - 4.23 * PA_SA - 2.60 * PA_CA  # -56.363 mm
PA_Z0 = -0.90 - 4.23 * (1.0 - PA_CA) - 2.60 * PA_SA  # -3.726 mm

# V1.3 Outer 4:1 True V-Pivot Flexure (08A) & Inner 5:1 Oblique Cam Wedge (09A/09B/04F)
FLEX_B_Z = 8.00               # V1.3: 8.00 mm gives 1.125 mm roof above act_bridge M3 nut!
FLEX_T_BLADE = 0.85           # Exact 2 perimeters on 0.40 mm nozzle @ 0.425 mm Arachne
FLEX_PREBIAS_X = 0.40         # As-printed relaxed offset (+0.40 -> 3.2 turns to 0.00 nominal; +-0.40 stroke!)
FLEX_Z0_C0 = Z_JAW0_OUT - 0.05 - FLEX_B_Z     # -28.05
FLEX_Z1_C0 = Z_JAW0_OUT - 0.05                # -20.05
FLEX_Z0_C1 = Z_JAW1_OUT + 0.05                # +44.05
FLEX_Z1_C1 = Z_JAW1_OUT + 0.05 + FLEX_B_Z     # +52.05

WEDGE_SLOPE = 0.20            # 1:5 exact (11.31 deg)
WEDGE_SCREW_X = 41.90         # V1.3 shifted right: 1.225 mm solid walls around nut + 0.85 mm stroke clearance!
WEDGE_SCREW_Z = P_CARD_PITCH / 2.0            # +12.00

# Hardware & FDM 0.4 mm nozzle tolerances
M3_BORE = 3.40
M3_NUT_AF = 5.75
KEYPIN_BORE = 1.45
SAC_BRIDGE_T = 0.20           # Single-layer sacrificial bridge membrane over bottom hex pockets
PETG_DENSITY_G_CM3 = 1.27


# ==============================================================================
# CAD PRIMITIVE & EXPORT HELPERS
# ==============================================================================
def box_bounds(x0, x1, y0, y1, z0, z1) -> cq.Workplane:
    return (
        cq.Workplane("XY")
        .box(x1 - x0, y1 - y0, z1 - z0, centered=(False, False, False))
        .translate((x0, y0, z0))
    )


def rounded_prism_z(x0, x1, y0, y1, z0, z1, r=1.0) -> cq.Workplane:
    cx, cy = (x0 + x1) / 2.0, (y0 + y1) / 2.0
    w, h = x1 - x0, y1 - y0
    return (
        cq.Workplane("XY")
        .workplane(offset=z0)
        .center(cx, cy)
        .rect(w, h)
        .extrude(z1 - z0)
        .edges("|Z")
        .fillet(r)
    )


def hex_prism_z(cx, cy, af, z0, z1) -> cq.Workplane:
    R = af / math.sqrt(3.0)
    pts = [(cx + R * math.cos(math.radians(60 * k)), cy + R * math.sin(math.radians(60 * k))) for k in range(6)]
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def cyl_z(cx, cy, dia, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").workplane(offset=z0).center(cx, cy).circle(dia / 2.0).extrude(z1 - z0)


def cyl_y(cx, cz, dia, y0, y1) -> cq.Workplane:
    pln = cq.Plane(origin=(0.0, y0, 0.0), xDir=(1.0, 0.0, 0.0), normal=(0.0, 1.0, 0.0))
    return cq.Workplane(pln).center(cx, -cz).circle(dia / 2.0).extrude(y1 - y0)


def teardrop_prism_z(cx, cy, dia, z0, z1, crown_dir: str = "+y") -> cq.Workplane:
    """Horizontal FDM bore along Z with 45-deg teardrop crown along +y, -y, +x, or -x."""
    r = dia / 2.0
    rot_map = {"+y": 0.0, "-y": 180.0, "-x": 90.0, "+x": -90.0}
    rot = math.radians(rot_map[crown_dir])
    cr, sr = math.cos(rot), math.sin(rot)
    pts = []
    n = 20
    for i in range(n + 1):
        ang = math.radians(135.0 + 270.0 * i / n)
        lx, ly = r * math.cos(ang), r * math.sin(ang)
        pts.append((cx + lx * cr - ly * sr, cy + lx * sr + ly * cr))
    tx, ty = 0.0, r * math.sqrt(2.0)
    pts.append((cx + tx * cr - ty * sr, cy + tx * sr + ty * cr))
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts).close().extrude(z1 - z0)


def teardrop_prism_y(cx, cz, dia, y0, y1, crown_plus_z: bool = True) -> cq.Workplane:
    """Horizontal FDM bore along Y with 45-deg teardrop crown along +Z (or -Z) for zero droop when printed flat on Z."""
    r = dia / 2.0
    pln = cq.Plane(origin=(0.0, y0, 0.0), xDir=(1.0, 0.0, 0.0), normal=(0.0, 1.0, 0.0))
    # Local plane: u = +x, v = -z -> +Z corresponds to -v!
    sgn = -1.0 if crown_plus_z else 1.0
    pts = []
    n = 20
    for i in range(n + 1):
        # Circle arc spanning 270 deg opposite to crown direction (+v if sgn=-1 -> 135..405 is around -v? Let's write directly in (x, z)!)
        ang = math.radians(135.0 + 270.0 * i / n)
        dx = r * math.cos(ang)
        dz = r * math.sin(ang) * (1.0 if crown_plus_z else -1.0)
        pts.append((cx + dx, -(cz + dz)))
    pts.append((cx, -(cz + (r * math.sqrt(2.0) if crown_plus_z else -r * math.sqrt(2.0)))))
    return cq.Workplane(pln).polyline(pts).close().extrude(y1 - y0)


def extrude_xz_y(pts_xz, y0, y1) -> cq.Workplane:
    pln = cq.Plane(origin=(0.0, y0, 0.0), xDir=(1.0, 0.0, 0.0), normal=(0.0, 1.0, 0.0))
    uvs = [(x, -z) for (x, z) in pts_xz]
    return cq.Workplane(pln).polyline(uvs).close().extrude(y1 - y0)


def extrude_xy_z(pts_xy, z0, z1) -> cq.Workplane:
    return cq.Workplane("XY").workplane(offset=z0).polyline(pts_xy).close().extrude(z1 - z0)


def extrude_yz_x(pts_yz, x0, x1) -> cq.Workplane:
    return cq.Workplane("YZ").workplane(offset=x0).polyline(pts_yz).close().extrude(x1 - x0)


def pa_pt_xz(s: float, t: float):
    return (PA_X0 - s * PA_CA - t * PA_SA, PA_Z0 - s * PA_SA + t * PA_CA)


def drop_to_bed(wp: cq.Workplane) -> cq.Workplane:
    bb = wp.val().BoundingBox()
    return wp.translate((-(bb.xmin + bb.xmax) / 2.0, -(bb.ymin + bb.ymax) / 2.0, -bb.zmin))


def verify_and_export(wp_assy: cq.Workplane, wp_print: cq.Workplane, name: str, print_qty: int, note: str) -> dict:
    solids = wp_assy.solids().vals()
    assert len(solids) == 1, f"{name}: expected 1 solid, got {len(solids)}"
    brep_ok = bool(BRepCheck_Analyzer(solids[0].wrapped).IsValid())
    assert brep_ok, f"{name}: BRepCheck_Analyzer failed!"

    step_path = STEP_DIR / f"{name}.step"
    stl_path = STL_DIR / f"{name}.stl"
    cq.exporters.export(wp_assy, str(step_path))
    wp_bed = drop_to_bed(wp_print)
    cq.exporters.export(wp_bed, str(stl_path), tolerance=0.015, angularTolerance=0.08)

    tm = trimesh.load_mesh(str(stl_path), force="mesh")
    assert tm.is_watertight, f"{name}: STL is NOT watertight!"
    assert tm.volume > 0, f"{name}: STL volume <= 0!"

    bb_a = solids[0].BoundingBox()
    bb_p = wp_bed.val().BoundingBox()
    vol_mm3 = float(solids[0].Volume())
    mass_g = vol_mm3 / 1000.0 * PETG_DENSITY_G_CM3

    return {
        "name": name,
        "print_qty_dual_mode": print_qty,
        "solid_count": len(solids),
        "brep_valid": brep_ok,
        "stl_watertight": bool(tm.is_watertight),
        "stl_faces": int(len(tm.faces)),
        "volume_mm3": round(vol_mm3, 2),
        "est_petg_mass_g_each": round(mass_g, 2),
        "assy_bbox_mm": {
            "x": [round(bb_a.xmin, 3), round(bb_a.xmax, 3)],
            "y": [round(bb_a.ymin, 3), round(bb_a.ymax, 3)],
            "z": [round(bb_a.zmin, 3), round(bb_a.zmax, 3)],
        },
        "print_bed_size_mm": [round(bb_p.xlen, 2), round(bb_p.ylen, 2), round(bb_p.zlen, 2)],
        "step": str(step_path),
        "stl": str(stl_path),
        "note": note,
    }

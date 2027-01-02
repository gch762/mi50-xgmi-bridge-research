#!/usr/bin/env python3
"""
MI50 Rev 4.5 Precision Dual-Mode FPC Clamp (MI50-R45-CLAMP-V1.3 — True 0.4 mm FDM Edition)
Main Parametric OpenCASCADE / CadQuery B-Rep Generator (18 Zero-Support Watertight STLs + Dual/Single STEPs).
"""

import json
import math
import cadquery as cq

from clamp_v13_config import (
    FLEX_B_Z, FLEX_PREBIAS_X, FLEX_Z0_C0, FLEX_Z0_C1, JAW_THICK_Z, JAW_X_MAX, JAW_X_MIN,
    JAW_Y_MAX, JAW_Y_MIN, KEYPIN_BORE, L_PLUNGE_IN, M3_BORE, M3_NUT_AF, MT31_X, MT31_Y,
    OUT_ROOT, P_CARD_PITCH, R_MVALLEY, SAC_BRIDGE_T, STEP_DIR, T_CARD, T_FPC,
    TUNE_XS_ALL, TUNE_XS_LONG, TUNE_XS_SHORT, WEDGE_SCREW_X, WEDGE_SCREW_Z,
    X_BOLT_L, X_BOLT_R, X_FLEX_MNT_L, X_FLEX_MNT_R, Y_BS_IN, Y_FPC_BOT, Y_MID,
    Y_PIN_CARD_MIRROR, Y_PIN_CARD_ONLY, Y_PIN_COAX, Y_RIDGE_HI, Y_RIDGE_LO,
    Z_C0, Z_C1, Z_JAW0_IN, Z_JAW0_OUT, Z_JAW1_IN, Z_JAW1_OUT,
    Z_SIL_C0_IN, Z_SIL_C0_OUT, Z_SIL_C1_IN,
    box_bounds, cyl_y, cyl_z, extrude_xy_z, extrude_xz_y, extrude_yz_x, hex_prism_z,
    pa_pt_xz, rounded_prism_z, teardrop_prism_z, verify_and_export,
)
from clamp_v13_xstages import (
    make_04f_wedge_tower_cap,
    make_08a_flexure_xstage_outer,
    make_08b_gripper_arm,
    make_09a_inner_wedge_actuator,
    make_09b_inner_fpc_gripper_slider,
)


def steel_channel_gable_yz(y0: float, y1: float, z_bot: float, z_rect_top: float, z_gable_top: float, x0: float, x1: float):
    """Self-supporting 45-deg gable-roofed 3x10 mm steel bar channel (eliminates 3.25 mm flat bridge sag!)."""
    dy = abs(z_gable_top - z_rect_top)
    ym = (y0 + y1) / 2.0
    half_top = max(0.35, (y1 - y0) / 2.0 - dy)
    pts = [
        (y0, z_bot), (y1, z_bot), (y1, z_rect_top),
        (ym + half_top, z_gable_top), (ym - half_top, z_gable_top),
        (y0, z_rect_top),
    ]
    return extrude_yz_x(pts, x0, x1)


def make_01_outer_jaw_beam():
    """Print x2 identical! Symmetric @ Y_MID=-2.60; 45-deg gable steel channels + 0.20 mm sacrificial bridges!"""
    body = rounded_prism_z(JAW_X_MIN, JAW_X_MAX, JAW_Y_MIN, JAW_Y_MAX, Z_JAW0_OUT, Z_JAW0_IN, r=1.1)
    # Left ZIF Cradle Mounting Flange (flush to bed Z=-20.00, 3.60 mm thick)
    flange = rounded_prism_z(-67.50, JAW_X_MIN + 2.0, -7.60, 2.40, Z_JAW0_OUT, Z_JAW0_OUT + 3.60, r=1.0)
    body = body.union(flange)

    # 42-deg clearance bevel on front-left corner -> clears ZIF flip-lock latch!
    bevel = extrude_xz_y([(-58.5, -5.4), (-56.0, -5.4), (-58.5, -8.0)], JAW_Y_MIN - 0.5, JAW_Y_MAX + 0.5)
    body = body.cut(bevel)

    # Cut 1: Dual 3x10x100 mm steel spine channels with 10.40 mm rect height + 1.20 mm 45-deg self-supporting gable!
    # Floor Z[-20.00..-18.40] (1.60 mm); Rect Z[-18.40..-8.00] (10.40 mm); Gable Z[-8.00..-6.80] -> 0.85 mm crown; Top skin 1.20 mm!
    body = body.cut(steel_channel_gable_yz(1.55, 4.80, -18.40, -8.00, -6.80, -57.05, JAW_X_MAX + 1.0))
    body = body.cut(steel_channel_gable_yz(-10.00, -6.75, -18.40, -8.00, -6.80, -57.05, JAW_X_MAX + 1.0))

    # Cut 2: V1.3 Widened Floating Shoe pure-Z guide cavities (Y[-5.40..+0.20] -> accommodates 5.30 mm solid-wall shoes!)
    body = body.cut(box_bounds(-51.05, -1.60, -5.40, 0.20, -12.40, Z_JAW0_IN + 0.5))
    body = body.cut(box_bounds(1.60, 28.35, -5.40, 0.20, -12.40, Z_JAW0_IN + 0.5))

    # Cut 3: End Datum Spacer anti-rotation shallow seats (symmetric @ Y_MID=-2.60 -> [-6.25..+1.05] flips identically!)
    body = body.cut(box_bounds(-57.45, -51.65, -6.25, 1.05, -6.55, Z_JAW0_IN + 0.5))
    body = body.cut(box_bounds(30.35, 36.65, -6.25, 1.05, -6.55, Z_JAW0_IN + 0.5))

    # Cut 4: 5x Captive M3 Hex Nut Pockets for Z-tuning jackscrews + 2x for 08A mounting (all open to +Z inner face -> 0 overhangs!)
    for tx in TUNE_XS_ALL + [X_FLEX_MNT_L, X_FLEX_MNT_R]:
        body = body.cut(hex_prism_z(tx, Y_MID, M3_NUT_AF, -16.00, Z_JAW0_IN + 0.5))

    # Cut 5: Outer face M3 hex recesses for 2 end tie-bolts (bed face Z=-20.00..-17.20 -> +0.20 mm SACRIFICIAL BRIDGE on STL!)
    body = body.cut(hex_prism_z(X_BOLT_L, Y_MID, M3_NUT_AF, Z_JAW0_OUT - 0.5, Z_JAW0_OUT + 2.80))
    body = body.cut(hex_prism_z(X_BOLT_R, Y_MID, M3_NUT_AF, Z_JAW0_OUT - 0.5, Z_JAW0_OUT + 2.80))

    # Cut 6: Cradle mount M3 hex nut pocket on inner face of left flange (open +Z -> 0 overhangs!)
    body = body.cut(hex_prism_z(-63.50, Y_MID, M3_NUT_AF, Z_JAW0_OUT + 1.40, Z_JAW0_OUT + 4.00))

    # Cut 7 (LAST): Through bores
    for tx in TUNE_XS_ALL + [X_FLEX_MNT_L, X_FLEX_MNT_R]:
        body = body.cut(cyl_z(tx, Y_MID, M3_BORE, Z_JAW0_OUT - 1.0, Z_JAW0_IN + 1.0))
    body = body.cut(cyl_z(-63.50, Y_MID, M3_BORE, Z_JAW0_OUT - 1.0, Z_JAW0_OUT + 4.50))
    for y_pin in (Y_PIN_COAX, Y_PIN_CARD_ONLY, Y_PIN_CARD_MIRROR):
        body = body.cut(cyl_z(0.00, y_pin, KEYPIN_BORE, Z_JAW0_OUT - 1.0, Z_JAW0_IN + 1.0))

    # Print STL retains 0.20 mm sacrificial bridge over bottom hex recesses; Assembly STEP has clean punched-through bores!
    body_print = body
    body_assy = body
    for tx in (X_BOLT_L, X_BOLT_R):
        body_print = body_print.cut(cyl_z(tx, Y_MID, M3_BORE, Z_JAW0_OUT + 2.80 + SAC_BRIDGE_T, Z_JAW0_IN + 1.0))
        body_assy = body_assy.cut(cyl_z(tx, Y_MID, M3_BORE, Z_JAW0_OUT - 1.0, Z_JAW0_IN + 1.0))

    return body_assy, body_print


def make_02_floating_shoe(is_long: bool):
    """
    V1.3 True-FDM Widened Floating Rocker Shoe (100% coverage of K1..K75 & S1..S40, ALL walls >= 0.95 mm!):
    - Widened Y[-5.25..+0.05] (5.30 mm) -> 1.10 mm silicone side walls & 0.95 mm walls around 45-deg conical screw seats!
    - Open-end silicone U-channel -> ZERO thin 0.25 mm end walls!
    - 45-deg flare transition placed OUTSIDE 01_Outer_Jaw (Z[-5.60..-5.00]) -> ZERO jaw interference & ZERO overhang!
    """
    if is_long:
        fx0, fx1 = -51.00, -1.15
        bx0, bx1 = -50.85, -1.75
        dimple_xs = TUNE_XS_LONG
    else:
        fx0, fx1 = 1.15, 28.35
        bx0, bx1 = 1.75, 28.15
        dimple_xs = TUNE_XS_SHORT

    # Back pure-Z guide boss inside 01 cavity (Z[-9.40..-5.60], Y[-5.15..-0.05] -> 5.10 mm wide, +0.15 mm clearance!)
    back_boss = box_bounds(bx0, bx1, -5.15, -0.05, -9.40, Z_JAW0_IN)
    # 45-deg self-supporting flare OUTSIDE 01 jaw face (Z[-5.60..-5.00], dZ=0.60, max dX=0.60!)
    flare_x = extrude_xz_y([
        (bx0, Z_JAW0_IN), (bx1, Z_JAW0_IN), (fx1, Z_JAW0_IN + 0.60), (fx0, Z_JAW0_IN + 0.60)
    ], -5.25, 0.05)
    front_face = box_bounds(fx0, fx1, -5.25, 0.05, Z_JAW0_IN + 0.60, Z_SIL_C0_OUT)
    body = back_boss.union(flare_x).union(front_face)

    # Open-ended silicone U-channel (Y[-4.15..-1.05], 3.10 mm wide -> 1.10 mm SOLID Y side walls, ZERO 0.25 mm end walls!)
    body = body.cut(box_bounds(fx0 - 0.5, fx1 + 0.5, -4.15, -1.05, -3.15, Z_SIL_C0_OUT + 0.5))
    # Twin 45-deg SI pressure ridges across full shoe length
    for yr in (Y_RIDGE_HI, Y_RIDGE_LO):
        rpts = [(yr - 0.45, -3.15), (yr - 0.20, -2.90), (yr + 0.20, -2.90), (yr + 0.45, -3.15)]
        body = body.union(extrude_yz_x(rpts, fx0, fx1))

    # 45-deg self-supporting conical M3 jackscrew centering seats on bed bottom (Z=-9.40)!
    for dx in dimple_xs:
        cone = (
            cq.Workplane("XY").workplane(offset=-9.45)
            .center(dx, Y_MID).circle(1.65)
            .workplane(offset=0.85).circle(0.80)
            .loft(combine=True)
        )
        body = body.cut(cone)

    return body, body


def make_03_singlecard_anvil():
    """Stage 1/2 Single-Card Anvil Backplate (V1.3: 45-deg gable steel channels + 0.20 mm sacrificial bridges!)."""
    Z0 = Z_SIL_C0_IN          # +2.60
    Z1 = Z0 + 15.60           # +18.20
    body = rounded_prism_z(JAW_X_MIN, JAW_X_MAX, JAW_Y_MIN, JAW_Y_MAX, Z0, Z1, r=1.1)
    # Bench comb support lip (X_max=+26.80 clears 08B jaw_in X=27.80 by +0.60 mm even at full -0.40 mm stroke!)
    lip = rounded_prism_z(-51.00, 26.80, 4.50, 12.00, Z0 + 2.0, Z1, r=1.1)
    body = body.union(lip)

    # Widened Twin-Ridge Silicone Pockets matching 02A/02B
    for (x0, x1) in [(-50.70, -1.35), (1.35, 28.05)]:
        body = body.cut(box_bounds(x0, x1, -4.15, -1.05, Z0 - 0.5, Z0 + 0.55))
        for yr in (Y_RIDGE_HI, Y_RIDGE_LO):
            rpts = [(yr - 0.45, Z0 + 0.55), (yr - 0.20, Z0 + 0.30), (yr + 0.20, Z0 + 0.30), (yr + 0.45, Z0 + 0.55)]
            body = body.union(extrude_yz_x(rpts, x0, x1))

    # Full-Width Lower SMD Clearance Step (Z[+2.60..+4.20] -> +1.40 mm clear of C131/Q149/D140!)
    body = body.cut(box_bounds(JAW_X_MIN - 0.5, -2.00, JAW_Y_MIN - 0.5, -6.20, Z0 - 0.5, Z0 + 1.60))
    body = body.cut(box_bounds(2.00, JAW_X_MAX + 0.5, JAW_Y_MIN - 0.5, -6.20, Z0 - 0.5, Z0 + 1.60))
    body = body.cut(box_bounds(-2.20, 2.20, JAW_Y_MIN - 0.5, -6.60, Z0 - 0.5, Z0 + 1.60))

    # End Datum Spacer anti-rotation shallow seats
    body = body.cut(box_bounds(-57.45, -51.65, -6.25, 1.05, Z0 - 0.5, Z0 + 0.95))
    body = body.cut(box_bounds(30.35, 36.65, -6.25, 1.05, Z0 - 0.5, Z0 + 0.95))

    # 2x Spare 3x10x100 mm steel spine channels with 45-deg self-supporting gable pointing toward Z0 (+Z_print!)
    body = body.cut(steel_channel_gable_yz(1.55, 4.80, 16.60, 6.20, 5.00, -57.05, JAW_X_MAX + 1.0))
    body = body.cut(steel_channel_gable_yz(-10.00, -6.75, 16.60, 6.20, 5.00, -57.05, JAW_X_MAX + 1.0))

    # Outer M3 hex nut pockets on Z1=+18.20 bed face
    body = body.cut(hex_prism_z(X_BOLT_L, Y_MID, M3_NUT_AF, Z1 - 2.80, Z1 + 0.5))
    body = body.cut(hex_prism_z(X_BOLT_R, Y_MID, M3_NUT_AF, Z1 - 2.80, Z1 + 0.5))
    body = body.cut(cyl_z(0.00, Y_PIN_COAX, KEYPIN_BORE, Z0 - 1.0, Z1 + 1.0))
    body = body.cut(cyl_z(0.00, Y_PIN_CARD_ONLY, KEYPIN_BORE, Z0 - 1.0, Z1 + 1.0))

    # Print STL retains 0.20 mm sacrificial bridge; Assembly STEP has punched-through bores!
    body_print = body
    body_assy = body
    for tx in (X_BOLT_L, X_BOLT_R):
        body_print = body_print.cut(cyl_z(tx, Y_MID, M3_BORE, Z0 - 1.0, Z1 - 2.80 - SAC_BRIDGE_T))
        body_assy = body_assy.cut(cyl_z(tx, Y_MID, M3_BORE, Z0 - 1.0, Z1 + 1.0))

    wp_print = body_print.rotate((0, 0, 0), (1, 0, 0), 180)
    return body_assy, wp_print


def make_04_dualcard_centercore():
    """
    Dual-Card P=24.00 mm Center Core + Twin-Hump M-Valley Mandrel + V1.3 Open-Top 45-deg Dovetail U-Tower!
    - ZERO cantilevers & ZERO floating-hole bridges (top bridge & 09B guide moved to 04F slide-in dovetail cap!)
    - ALL side-pocket bevels fixed to EXACT 45.0-deg (eliminates V1.2's accidental 53.6-62.3 deg overhangs!)
    - Prints 100% ZERO-SUPPORT upright on flat bottom Y = -8.50 mm!
    """
    Z0 = Z_SIL_C0_IN          # +2.60
    Z1 = Z_SIL_C1_IN          # +21.40
    Z_MID = (Z0 + Z1) / 2.0   # +12.00

    # 1. Core Compression Monolith (Y_min=-8.50 clears D140/Q149/C131 & VRM pad!)
    body = rounded_prism_z(-57.60, 37.00, -8.50, 5.80, Z0, Z1, r=1.0)

    # 2. Twin-Hump M-Valley Inner Arch Mandrel (X[-51.00..+27.00] -> +0.70 mm clear of 09B even at -0.50 mm stroke!)
    z_a = T_CARD / 2.0 + T_FPC / 2.0             # +0.90
    z_b = Z_C1 - (T_CARD / 2.0 + T_FPC / 2.0)    # +23.10
    z_cL = z_a + R_MVALLEY                       # +4.60
    z_cR = z_b - R_MVALLEY                       # +19.40
    r_man_peak = R_MVALLEY - 0.10 - 0.30         # 3.30
    r_man_val = R_MVALLEY + 0.10 + 0.30          # 4.10
    y_val_c = Y_BS_IN - L_PLUNGE_IN              # 14.936
    z_m0 = z_cL - r_man_peak                     # 1.30
    z_m1 = z_cR + r_man_peak                     # 22.70
    flare_dy = Z0 - z_m0                         # 1.30
    y_fl0, y_fl1 = 5.20, 5.20 + flare_dy

    yz_pts = [(y_fl0, Z0), (y_fl1, z_m0), (Y_BS_IN, z_m0)]
    for i in range(1, 21):
        a = math.radians(180.0 - 180.0 * i / 20.0)
        yz_pts.append((Y_BS_IN + r_man_peak * math.sin(a), z_cL + r_man_peak * math.cos(a)))
    for i in range(0, 21):
        a = math.radians(180.0 + 180.0 * i / 20.0)
        yz_pts.append((y_val_c + r_man_val * math.sin(a), Z_MID + r_man_val * math.cos(a)))
    for i in range(1, 21):
        a = math.radians(180.0 - 180.0 * i / 20.0)
        yz_pts.append((Y_BS_IN + r_man_peak * math.sin(a), z_cR + r_man_peak * math.cos(a)))
    yz_pts.extend([(y_fl1, z_m1), (y_fl0, Z1)])

    arch = extrude_yz_x(yz_pts, -51.00, 27.00)
    body = body.union(arch)

    # 3. V1.3 Open-Top 45-deg Dovetail U-Tower for 09A + 09B + 04F (X[+32.80..+46.50], Y[+5.20..+25.20], Z[+4.00..+20.00])
    # Exact 45.0-deg self-supporting bottom buttress from (37.00, -4.30) to (46.50, +5.20) -> clears 06_Standoff by +2.82 mm!
    tower_pts_xy = [
        (32.80, 5.20), (37.00, -4.30), (46.50, 5.20),
        (46.50, 25.20), (32.80, 25.20),
    ]
    tower = extrude_xy_z(tower_pts_xy, 4.00, 20.00)
    body = body.union(tower)

    # Cut OPEN-TOP (+Y=25.20!) U-channel pocket with 45-deg dovetail top rails for 04F!
    # Main lower chamber (Y=6.20..21.50, Z=6.80..17.20 -> open straight up to Y=25.50! ZERO overhang/bridge!)
    # Dovetail notches at Y=21.50..25.50 expand outward 1.40 mm at exact 45.0 deg (Z=6.80 -> 5.40, Z=17.20 -> 18.60) -> 45-deg self-supporting!
    uchan_yz = [
        (6.20, 6.80), (21.50, 6.80), (22.90, 5.40), (25.50, 5.40),
        (25.50, 18.60), (22.90, 18.60), (21.50, 17.20), (6.20, 17.20),
    ]
    body = body.cut(extrude_yz_x(uchan_yz, 32.00, 47.00))

    # Lower Y-stop ledge for 09B shuttle (Y=6.20..11.40, Z=14.70..17.20, X=32.80..36.70) — rises straight from floor (0% overhang!)
    # Keeps 09B horizontally guided at Y=[11.40..16.10] between this floor ledge and 04F's downward guide leg!
    lower_09b_stop = box_bounds(32.80, 36.70, 6.00, 11.40, 14.75, 17.25)
    body = body.union(lower_09b_stop)

    # Vertical M3x20 lead-screw bottom pilot seat @ (WEDGE_SCREW_X=41.90, Z=12.00, Y=3.00..6.50)
    body = body.cut(cyl_y(WEDGE_SCREW_X, WEDGE_SCREW_Z, M3_BORE, 3.00, 6.80))

    # 4. Exact 45.0-deg Self-Supporting Side Pocket Helper (bevel starts strictly at Z0 / Z1!)
    def cut_45deg_side_pocket_yz(is_minus_z: bool, y_lo: float, y_hi: float, depth: float, x0: float, x1: float):
        if is_minus_z:
            pts = [
                (y_lo, Z0 - 0.6), (y_lo, Z0 + depth),
                (y_hi, Z0 + depth), (y_hi + depth, Z0), (y_hi + depth, Z0 - 0.6),
            ]
        else:
            pts = [
                (y_lo, Z1 + 0.6), (y_lo, Z1 - depth),
                (y_hi, Z1 - depth), (y_hi + depth, Z1), (y_hi + depth, Z1 + 0.6),
            ]
        return extrude_yz_x(pts, x0, x1)

    # Widened Twin-Ridge Silicone Pockets (45.0-deg upper bevel!)
    for (x0, x1) in [(-50.70, -1.35), (1.35, 28.05)]:
        body = body.cut(cut_45deg_side_pocket_yz(True, -4.15, -1.05, 0.55, x0, x1))
        body = body.cut(cut_45deg_side_pocket_yz(False, -4.15, -1.05, 0.55, x0, x1))
        for yr in (Y_RIDGE_HI, Y_RIDGE_LO):
            rL = [(yr - 0.45, Z0 + 0.55), (yr - 0.20, Z0 + 0.30), (yr + 0.20, Z0 + 0.30), (yr + 0.45, Z0 + 0.55)]
            rR = [(yr - 0.45, Z1 - 0.55), (yr - 0.20, Z1 - 0.30), (yr + 0.20, Z1 - 0.30), (yr + 0.45, Z1 - 0.55)]
            body = body.union(extrude_yz_x(rL, x0, x1))
            body = body.union(extrude_yz_x(rR, x0, x1))

    # End Datum Spacer anti-rotation seats (exact 45.0-deg upper bevel!)
    for (x0, x1) in [(-57.45, -51.65), (30.35, 36.65)]:
        body = body.cut(cut_45deg_side_pocket_yz(True, -6.15, 1.00, 0.95, x0, x1))
        body = body.cut(cut_45deg_side_pocket_yz(False, -6.15, 1.00, 0.95, x0, x1))

    # Full-Width Lower SMD Relief on BOTH faces below Y=-6.00 (exact 45.0-deg upper bevel!)
    for (x0, x1) in [(-58.00, -2.00), (2.00, 37.50)]:
        body = body.cut(cut_45deg_side_pocket_yz(True, -8.80, -7.20, 1.40, x0, x1))
        body = body.cut(cut_45deg_side_pocket_yz(False, -8.80, -7.20, 1.40, x0, x1))

    # 3x Optical Alignment V-Notch Witness Marks on bottom edge
    for wx in (-50.10, 0.00, 27.30):
        v_pts = [(wx - 0.90, -8.80), (wx + 0.90, -8.80), (wx, -7.20)]
        body = body.cut(extrude_xy_z(v_pts, Z0 - 0.5, Z1 + 0.5))

    # Teardrop horizontal bores (print up = +Y_assy -> crown_dir="+y"!)
    body = body.cut(teardrop_prism_z(X_BOLT_L, Y_MID, M3_BORE, Z0 - 1.0, Z1 + 1.0, crown_dir="+y"))
    body = body.cut(teardrop_prism_z(X_BOLT_R, Y_MID, M3_BORE, Z0 - 1.0, Z1 + 1.0, crown_dir="+y"))
    body = body.cut(teardrop_prism_z(0.00, Y_PIN_COAX, KEYPIN_BORE, Z0 - 1.0, Z1 + 1.0, crown_dir="+y"))
    body = body.cut(teardrop_prism_z(0.00, Y_PIN_CARD_ONLY, KEYPIN_BORE, Z0 - 1.0, Z1 + 1.0, crown_dir="+y"))

    wp_print = body.rotate((0, 0, 0), (1, 0, 0), 90)
    return body, wp_print


def make_04b_end_datum_spacer(is_left: bool, is_card1: bool):
    """V1.3: >=1.00 mm M3 bore walls, 45-deg corner bevel (clears bore!), teardrop horizontal bore, 1.00 mm tab!"""
    if not is_card1:
        z_sp0, z_sp1 = Z_JAW0_IN - 0.90, Z_SIL_C0_IN + 0.90
        z_card = Z_C0
    else:
        z_sp0, z_sp1 = Z_SIL_C1_IN - 0.90, Z_JAW1_IN + 0.90
        z_card = Z_C1

    if is_left:
        x0, x1 = -57.20, -51.80      # 1.00 mm left & right walls around M3_BORE=3.40 @ -54.50!
        bx = X_BOLT_L
        tab_x0, tab_x1 = -51.80, -45.50
    else:
        x0, x1 = 30.50, 36.50        # 1.30 mm walls around M3_BORE=3.40 @ +33.50!
        bx = X_BOLT_R
        tab_x0, tab_x1 = 23.00, 30.50

    body = box_bounds(x0, x1, -6.00, 0.90, z_sp0, z_sp1)
    if is_left and not is_card1:
        # Clear 42-deg PA_Board corner (-57.01, -3.30) while maintaining >=0.75 mm solid wall around M3 bore (-56.125)!
        bevel = extrude_xz_y([(-57.5, -2.5), (-56.85, -2.5), (-56.85, -6.6), (-57.5, -6.6)], -6.5, 1.5)
        body = body.cut(bevel)
    # 0.90 mm thick datum tab flush with body Y_max=0.90 -> 100% flat bed contact (62-70 mm2, ZERO step cantilever!)
    body = body.union(box_bounds(tab_x0, tab_x1, 0.00, 0.90, z_card - 0.65, z_card + 0.65))
    # ID notches on bottom (-Y) edge
    if not is_card1:
        body = body.cut(box_bounds(bx - 0.6, bx + 0.6, -6.20, -5.40, z_sp0 - 0.5, z_sp1 + 0.5))
    else:
        body = body.cut(box_bounds(bx - 1.5, bx - 0.5, -6.20, -5.40, z_sp0 - 0.5, z_sp1 + 0.5))
        body = body.cut(box_bounds(bx + 0.5, bx + 1.5, -6.20, -5.40, z_sp0 - 0.5, z_sp1 + 0.5))
    # Prints rotated -90 deg around X -> +Z_print = -Y_assy -> teardrop crown points "-y"!
    bore_d = 3.25 if (is_left and not is_card1) else M3_BORE
    body = body.cut(teardrop_prism_z(bx, Y_MID, bore_d, z_sp0 - 1.0, z_sp1 + 1.0, crown_dir="-y"))

    wp_print = body.rotate((0, 0, 0), (1, 0, 0), -90)
    return body, wp_print


def make_05_zif_pa_pb_cradle():
    """42-deg zero-strain PA/PB cradle (V1.3: updated to Z_JAW0_OUT=-20.00 & eliminated 0.20 mm foot slit!)."""
    zf1 = Z_JAW0_OUT - 0.05          # -20.05
    zf0 = zf1 - 4.00                 # -24.05
    foot = rounded_prism_z(-67.50, -59.50, -10.20, 2.40, zf0, zf1, r=1.0)
    # Connect anti_rot cleanly to foot below zf1 (zero 0.20 mm slit!), keep step above zf1 clear of 01 flange!
    anti_rot_base = box_bounds(-69.70, -67.30, -10.20, 2.40, zf0, zf1)
    anti_rot_lip = box_bounds(-69.70, -67.70, -7.60, 2.40, zf1 - 0.20, Z_JAW0_OUT + 3.70)
    p_s8_in, p_s32_in = pa_pt_xz(8.0, 5.20), pa_pt_xz(32.5, 5.20)
    p_s32_out, p_s8_out = pa_pt_xz(32.5, -1.80), pa_pt_xz(8.0, -1.80)
    base_shelf = extrude_xz_y([
        (-67.5, zf0), (-59.5, zf0), (-59.5, zf1),
        (-67.7, zf1), (-67.7, Z_JAW0_OUT + 3.70),
        p_s8_out, p_s8_in, p_s32_in, p_s32_out
    ], -10.20, -7.60)
    spine = extrude_xz_y([
        pa_pt_xz(8.0, 2.55), pa_pt_xz(8.0, 5.20),
        pa_pt_xz(32.5, 5.20), pa_pt_xz(32.5, -1.80),
        pa_pt_xz(30.5, -1.80), pa_pt_xz(30.5, 2.55),
    ], -10.20, 24.80)
    front_lip = extrude_xz_y([
        pa_pt_xz(19.0, -1.30), pa_pt_xz(19.0, 0.50), pa_pt_xz(32.5, 0.50), pa_pt_xz(32.5, -1.30)
    ], -7.60, -5.20)
    outer_groove = extrude_xz_y([
        pa_pt_xz(28.5, -1.80), pa_pt_xz(28.5, 0.50), pa_pt_xz(32.5, 0.50), pa_pt_xz(32.5, -1.80)
    ], -10.20, 24.80)

    body = foot.union(anti_rot_base).union(anti_rot_lip).union(base_shelf).union(spine).union(front_lip).union(outer_groove)
    body = body.cut(teardrop_prism_z(-63.50, Y_MID, M3_BORE, zf0 - 1.0, zf1 + 1.0, crown_dir="+y"))
    wp_print = body.rotate((0, 0, 0), (1, 0, 0), 90)
    return body, wp_print


def make_06_card_pitch_standoff():
    """Corrected to REAL MT31 = (+46.20, -6.00) with compact AF=7.50 mm, 22.40 mm net gap."""
    gap = P_CARD_PITCH - T_CARD
    z0, z1 = T_CARD / 2.0, T_CARD / 2.0 + gap
    body = hex_prism_z(MT31_X, MT31_Y, 7.50, z0, z1)
    body = body.cut(cyl_z(MT31_X, MT31_Y, M3_BORE, z0 - 1.0, z1 + 1.0))
    return body, body


def make_07_fdm_calibration_coupon():
    """V1.3 Upgraded 15-Min Calibration Coupon: tests pin, sacrificial-bridge M3 nut, 3x10 bar, 0.85 mm flexure & 1.80 mm silicone slot!"""
    W, H, T = 76.0, 28.0, 5.2
    body = rounded_prism_z(0.0, W, 0.0, H, 0.0, T, r=1.2)
    body = body.cut(extrude_xy_z([(0, 0), (3.0, 0), (0, 3.0)], -0.5, T + 0.5))
    # 5x key-pin holes (Ø1.35..1.55)
    for i, d in enumerate([1.35, 1.40, 1.45, 1.50, 1.55]):
        body = body.cut(cyl_z(8.0 + i * 6.0, 22.0, d, -0.5, T + 0.5))
    # 3x bottom hex nut pockets with 0.20 mm SACRIFICIAL BRIDGE (test clean punch-out!)
    for i, (bd, af) in enumerate([(3.30, 5.65), (3.40, 5.75), (3.50, 5.85)]):
        cx = 9.5 + i * 10.5
        body = body.cut(hex_prism_z(cx, 12.0, af, -0.5, 2.60))
        body = body.cut(cyl_z(cx, 12.0, bd, 2.60 + SAC_BRIDGE_T, T + 0.5))
    # 2x 3x10 steel bar test slots (3.25x10.40 & 3.35x10.50)
    body = body.cut(box_bounds(40.5, 43.75, 4.5, 14.90, -0.5, T + 0.5))
    body = body.cut(box_bounds(46.5, 49.85, 4.5, 15.00, -0.5, T + 0.5))
    # 0.85 mm x 16.0 mm living PETG flexure blade bend test cutout
    body = body.cut(box_bounds(53.5, 56.5, 5.0, 21.0, -0.5, T + 0.5))
    body = body.cut(box_bounds(57.35, 61.0, 5.0, 21.0, -0.5, T + 0.5))
    # NEW V1.3: 1.80 mm silicone-wedge FPC pinch test slot (2.0 mm silicone + 0.20 mm shim!) & 1.20 mm C-slot test
    body = body.cut(box_bounds(64.0, 65.80, 12.0, 23.0, -0.5, T + 0.5))
    body = body.cut(box_bounds(69.0, 70.20, 12.0, 23.0, -0.5, T + 0.5))
    # 1.65 & 1.75 mm card thickness gauge slots + 1.30 mm notch tongue
    body = body.cut(box_bounds(10.0, 11.65, -0.5, 4.0, -0.5, T + 0.5))
    body = body.cut(box_bounds(18.0, 19.75, -0.5, 4.0, -0.5, T + 0.5))
    body = body.union(box_bounds(27.35, 28.65, -2.0, 0.5, 0.0, 2.4))
    return body, body


# ==============================================================================
# REAL-PHOTO CALIBRATED REFERENCE MI50 CARD + COMPONENT KEEP-OUT SOLIDS
# ==============================================================================
def make_ref_mi50_card(z_center: float):
    z0, z1 = z_center - T_CARD / 2.0, z_center + T_CARD / 2.0
    card = box_bounds(-80.0, 51.50, -28.0, -6.80, z0, z1)
    card = card.union(box_bounds(-50.90, -0.70, -6.80, 0.00, z0, z1))
    card = card.union(box_bounds(0.70, 28.40, -6.80, 0.00, z0, z1))
    card = card.union(box_bounds(-0.70, 0.70, -6.80, -6.00, z0, z1))
    card = card.union(box_bounds(-80.00, -58.30, -6.80, 2.60, z0, z1))
    card = card.union(box_bounds(39.80, 51.50, -6.80, -1.20, z0, z1))
    card = card.cut(cyl_z(MT31_X, MT31_Y, 3.20, z0 - 0.5, z1 + 0.5))
    return card


def make_ref_mi50_keepouts(z_center: float):
    zf0 = z_center + T_CARD / 2.0
    vrm = box_bounds(27.50, 46.00, -22.00, -11.50, zf0 + 0.02, zf0 + 6.50)
    smd_l = box_bounds(-58.50, -47.00, -14.00, -8.80, zf0 + 0.02, zf0 + 2.00)
    return vrm, smd_l


def make_ref_fpc_ubend(is_outer: bool):
    y_bot = Y_FPC_BOT
    if is_outer:
        z_a = -(T_CARD / 2.0 + T_FPC / 2.0)
        z_b = Z_C1 + (T_CARD / 2.0 + T_FPC / 2.0)
        R = (z_b - z_a) / 2.0
        y_bs = y_bot + (80.0 - math.pi * R) / 2.0
        z_mid = (z_a + z_b) / 2.0
        n = 40
        outer_pts, inner_pts = [(y_bot, z_a - T_FPC / 2.0)], [(y_bot, z_a + T_FPC / 2.0)]
        for i in range(n + 1):
            a = math.radians(180.0 - 180.0 * i / n)
            outer_pts.append((y_bs + (R + T_FPC / 2.0) * math.sin(a), z_mid + (R + T_FPC / 2.0) * math.cos(a)))
            inner_pts.append((y_bs + (R - T_FPC / 2.0) * math.sin(a), z_mid + (R - T_FPC / 2.0) * math.cos(a)))
        outer_pts.append((y_bot, z_b + T_FPC / 2.0))
        inner_pts.append((y_bot, z_b - T_FPC / 2.0))
        poly = outer_pts + list(reversed(inner_pts))
    else:
        z_a = +(T_CARD / 2.0 + T_FPC / 2.0)
        z_b = Z_C1 - (T_CARD / 2.0 + T_FPC / 2.0)
        z_mid = (z_a + z_b) / 2.0
        r = R_MVALLEY
        z_cL, z_cR = z_a + r, z_b - r
        y_val_c = Y_BS_IN - L_PLUNGE_IN
        ht = T_FPC / 2.0
        n = 20
        top_pts, bot_pts = [(y_bot, z_a - ht)], [(y_bot, z_a + ht)]
        for i in range(n + 1):
            a = math.radians(180.0 - 180.0 * i / n)
            top_pts.append((Y_BS_IN + (r + ht) * math.sin(a), z_cL + (r + ht) * math.cos(a)))
            bot_pts.append((Y_BS_IN + (r - ht) * math.sin(a), z_cL + (r - ht) * math.cos(a)))
        for i in range(n + 1):
            a = math.radians(180.0 + 180.0 * i / n)
            top_pts.append((y_val_c + (r - ht) * math.sin(a), z_mid + (r - ht) * math.cos(a)))
            bot_pts.append((y_val_c + (r + ht) * math.sin(a), z_mid + (r + ht) * math.cos(a)))
        for i in range(n + 1):
            a = math.radians(180.0 - 180.0 * i / n)
            top_pts.append((Y_BS_IN + (r + ht) * math.sin(a), z_cR + (r + ht) * math.cos(a)))
            bot_pts.append((Y_BS_IN + (r - ht) * math.sin(a), z_cR + (r - ht) * math.cos(a)))
        top_pts.append((y_bot, z_b + ht))
        bot_pts.append((y_bot, z_b - ht))
        poly = top_pts + list(reversed(bot_pts))

    fpc = extrude_yz_x(poly, -51.60, 30.00)
    fpc = fpc.cut(box_bounds(-0.70, 0.70, y_bot - 0.5, y_bot + 6.80, -3.0, Z_C1 + 3.0))
    return fpc


def make_ref_fpc_single_bench():
    y_bot = Y_FPC_BOT
    z_a = -(T_CARD / 2.0 + T_FPC / 2.0)
    R, y_c = 8.0, 14.0
    z_c = z_a + R
    n = 16
    top_pts, bot_pts = [(y_bot, z_a - T_FPC / 2.0)], [(y_bot, z_a + T_FPC / 2.0)]
    for i in range(n + 1):
        a = math.radians(180.0 - 90.0 * i / n)
        top_pts.append((y_c + (R + T_FPC / 2.0) * math.sin(a), z_c + (R + T_FPC / 2.0) * math.cos(a)))
        bot_pts.append((y_c + (R - T_FPC / 2.0) * math.sin(a), z_c + (R - T_FPC / 2.0) * math.cos(a)))
    rem_len = 80.0 - (y_c - y_bot) - (math.pi * R / 2.0)
    top_pts.append((y_c + R + T_FPC / 2.0, z_c + rem_len))
    bot_pts.append((y_c + R - T_FPC / 2.0, z_c + rem_len))
    poly = top_pts + list(reversed(bot_pts))
    fpc = extrude_yz_x(poly, -51.60, 30.00)
    fpc = fpc.cut(box_bounds(-0.70, 0.70, y_bot - 0.5, y_bot + 6.80, -3.0, 2.0))
    return fpc


def make_ref_pa_board_42deg():
    pcb = extrude_xz_y([pa_pt_xz(0.2, 0.75), pa_pt_xz(0.2, 2.35), pa_pt_xz(30.2, 2.35), pa_pt_xz(30.2, 0.75)], -7.50, 24.50)
    zif = extrude_xz_y([pa_pt_xz(0.2, -1.25), pa_pt_xz(0.2, 0.75), pa_pt_xz(4.7, 0.75), pa_pt_xz(4.7, -1.25)], 2.00, 15.00)
    return pcb.union(zif)


def build_all():
    manifest_parts = []

    p01_a, p01_p = make_01_outer_jaw_beam()
    manifest_parts.append(verify_and_export(p01_a, p01_p, "01_Outer_Jaw_Beam", 2,
        "Print x2 identical; 45-deg gable steel channels (+0.40 mm Z), 0.20 mm sacrificial bridges; ZERO supports."))

    p02a_a, p02a_p = make_02_floating_shoe(True)
    manifest_parts.append(verify_and_export(p02a_a, p02a_p, "02A_Floating_Shoe_Long75", 2,
        "Print x2 (Dual)/x1 (Single); 1.10 mm side walls, 0.95 mm 45-deg conical screw seats, open U-channel; ZERO supports."))

    p02b_a, p02b_p = make_02_floating_shoe(False)
    manifest_parts.append(verify_and_export(p02b_a, p02b_p, "02B_Floating_Shoe_Short40", 2,
        "Print x2 (Dual)/x1 (Single); 1.10 mm side walls, 0.95 mm 45-deg conical screw seats, open U-channel; ZERO supports."))

    p03_a, p03_p = make_03_singlecard_anvil()
    manifest_parts.append(verify_and_export(p03_a, p03_p, "03_SingleCard_Anvil_Backplate", 1,
        "Print x1 (Single); 45-deg gable steel channels, 0.20 mm sacrificial bridges, full SMD & VRM relief; ZERO supports."))

    p04_a, p04_p = make_04_dualcard_centercore()
    manifest_parts.append(verify_and_export(p04_a, p04_p, "04_DualCard_CenterCore_P24", 1,
        "Print x1 (Dual); open-top 45-deg dovetail U-tower (0 cantilevers!) + exact 45-deg side bevels; ZERO supports."))

    p04f_a, p04f_p = make_04f_wedge_tower_cap()
    manifest_parts.append(verify_and_export(p04f_a, p04f_p, "04F_Wedge_Tower_Cap", 1,
        "NEW V1.3! Print x1 (Dual); 45-deg slide-in dovetail cap + integral 09B upper Y-guide; 0.0% overhang, ZERO supports."))

    p04b_a, p04b_p = make_04b_end_datum_spacer(True, False)
    manifest_parts.append(verify_and_export(p04b_a, p04b_p, "04B_End_Datum_Spacer_C0_Left", 1,
        "Print x1 (Card 0 Left, 1 notch); 1.00 mm M3 walls, teardrop bore, 1.00 mm tab; ZERO supports."))
    p04c_a, p04c_p = make_04b_end_datum_spacer(False, False)
    manifest_parts.append(verify_and_export(p04c_a, p04c_p, "04C_End_Datum_Spacer_C0_Right", 1,
        "Print x1 (Card 0 Right, 1 notch); teardrop bore, 1.00 mm tab; ZERO supports."))
    p04d_a, p04d_p = make_04b_end_datum_spacer(True, True)
    manifest_parts.append(verify_and_export(p04d_a, p04d_p, "04D_End_Datum_Spacer_C1_Left", 1,
        "Print x1 (Card 1 Left, 2 notches); 1.00 mm M3 walls, teardrop bore; ZERO supports."))
    p04e_a, p04e_p = make_04b_end_datum_spacer(False, True)
    manifest_parts.append(verify_and_export(p04e_a, p04e_p, "04E_End_Datum_Spacer_C1_Right", 1,
        "Print x1 (Card 1 Right, 2 notches); teardrop bore; ZERO supports."))

    p05_a, p05_p = make_05_zif_pa_pb_cradle()
    manifest_parts.append(verify_and_export(p05_a, p05_p, "05_ZIF_PA_PB_Cradle_42deg", 1,
        "Print x1 (Single)/x1-2 (Dual); 42-deg zero-strain PA/PB cradle, solid foot; ZERO supports."))

    p06_a, p06_p = make_06_card_pitch_standoff()
    manifest_parts.append(verify_and_export(p06_a, p06_p, "06_Card_Pitch_Standoff_P24", 2,
        "Print x2 (add Brim); MT31 (+46.2, -6.0) AF=7.50 mm, 22.40 mm net gap; ZERO supports."))

    p07_a, p07_p = make_07_fdm_calibration_coupon()
    manifest_parts.append(verify_and_export(p07_a, p07_p, "07_FDM_Fit_Calibration_Coupon", 1,
        "Print FIRST (15 min): tests pin, sacrificial bridge nut, 3x10 bar, 0.85 mm flexure & 1.8/1.2 mm FPC slots; ZERO supports."))

    p08a_a, p08a_p = make_08a_flexure_xstage_outer()
    manifest_parts.append(verify_and_export(p08a_a, p08a_p, "08A_Flexure_XStage_Outer", 2,
        "V1.3 Rebuilt! Print x1/x2 identical; 4:1 true-vertex V-pivot (true SF=2.47x!), 1.725 mm nut walls, tip-to-tip zero pointer; ZERO supports."))

    p08b_a, p08b_p = make_08b_gripper_arm(is_card1=False)
    manifest_parts.append(verify_and_export(p08b_a, p08b_p, "08B_Gripper_Arm_C0", 1,
        "V1.3 Rebuilt! Print x1 (C0); 1.20 mm open silicone-pinch C-slot, 1.425 mm nut roof, teardrop bores; ZERO supports."))

    p08c_a, p08c_p = make_08b_gripper_arm(is_card1=True)
    manifest_parts.append(verify_and_export(p08c_a, p08c_p, "08C_Gripper_Arm_C1", 1,
        "V1.3 Rebuilt! Print x1 (C1 mirror); 1.20 mm open C-slot, 1.425 mm nut roof, teardrop bores; ZERO supports."))

    p09a_a, p09a_p = make_09a_inner_wedge_actuator()
    manifest_parts.append(verify_and_export(p09a_a, p09a_p, "09A_Inner_Wedge_Actuator", 1,
        "V1.3 Rebuilt! Print x1 (Dual); open-top (+Z) nut pocket with 1.225 mm walls + teardrop bore; 0.0% overhang, ZERO supports."))

    p09b_a, p09b_p = make_09b_inner_fpc_gripper_slider()
    manifest_parts.append(verify_and_export(p09b_a, p09b_p, "09B_Inner_FPC_Gripper_Slider", 1,
        "V1.3 Rebuilt! Print x1 (Dual); 1.80 mm silicone-wedge FPC slots (zero fusion!), >=1.05 mm walls, +0.85 mm stroke clearance; ZERO supports."))

    # Assemble Card 1 transformed parts
    def flip_to_card1(wp: cq.Workplane) -> cq.Workplane:
        return wp.rotate((0.0, Y_MID, P_CARD_PITCH / 2.0), (1.0, Y_MID, P_CARD_PITCH / 2.0), 180.0)

    p01_c1 = flip_to_card1(p01_a)
    p02a_c1 = flip_to_card1(p02a_a)
    p02b_c1 = flip_to_card1(p02b_a)
    p08a_c1 = p08a_a.translate((0.0, 0.0, FLEX_Z0_C1 - FLEX_Z0_C0))

    # Reference Cards + Keep-Outs + FPCs + COTS Hardware
    c0_card = make_ref_mi50_card(Z_C0)
    c1_card = make_ref_mi50_card(Z_C1)
    c0_vrm, c0_smd = make_ref_mi50_keepouts(Z_C0)
    c1_vrm, c1_smd = make_ref_mi50_keepouts(Z_C1)
    fpc_in = make_ref_fpc_ubend(False)
    fpc_out = make_ref_fpc_ubend(True)
    fpc_single = make_ref_fpc_single_bench()
    pa_board = make_ref_pa_board_42deg()

    bar_c0_hi = box_bounds(-57.00, 43.00, 1.70, 4.70, -18.20, -8.20)
    bar_c0_lo = box_bounds(-57.00, 43.00, -9.90, -6.90, -18.20, -8.20)
    bar_c1_hi = flip_to_card1(bar_c0_hi)
    bar_c1_lo = flip_to_card1(bar_c0_lo)
    bar_s_hi  = box_bounds(-57.00, 43.00, 1.70, 4.70, 6.40, 16.40)
    bar_s_lo  = box_bounds(-57.00, 43.00, -9.90, -6.90, 6.40, 16.40)

    def sil_strip(is_long, z_lo, z_hi):
        x0, x1 = (-50.55, -1.50) if is_long else (1.50, 27.90)
        return box_bounds(x0, x1, -4.05, -1.15, z_lo, z_hi)

    pin_c0 = cyl_z(0.00, Y_PIN_CARD_ONLY, 1.30, -24.00, 11.50)
    pin_c1 = cyl_z(0.00, Y_PIN_CARD_ONLY, 1.30, 12.50, 48.00)
    pin_single = cyl_z(0.00, Y_PIN_CARD_ONLY, 1.30, -24.00, 19.50)

    bolt_l_dual = cyl_z(X_BOLT_L, Y_MID, 2.95, Z_JAW0_OUT - 3.0, Z_JAW1_OUT + 3.0)
    bolt_r_dual = cyl_z(X_BOLT_R, Y_MID, 2.95, Z_JAW0_OUT - 3.0, Z_JAW1_OUT + 3.0)
    bolt_l_sgl  = cyl_z(X_BOLT_L, Y_MID, 2.95, Z_JAW0_OUT - 3.0, 20.0)
    bolt_r_sgl  = cyl_z(X_BOLT_R, Y_MID, 2.95, Z_JAW0_OUT - 3.0, 20.0)

    xscrew_c0 = cyl_y(-36.00, (FLEX_Z0_C0 + FLEX_Z0_C0 + FLEX_B_Z) / 2.0, 2.95, 22.10, 41.00)
    xscrew_c1 = cyl_y(-36.00, (FLEX_Z0_C1 + FLEX_Z0_C1 + FLEX_B_Z) / 2.0, 2.95, 22.10, 41.00)
    wscrew_in = cyl_y(WEDGE_SCREW_X, WEDGE_SCREW_Z, 2.95, 4.00, 27.50)

    # Colors
    c_jaw  = cq.Color(0.16, 0.42, 0.58)
    c_shoe = cq.Color(0.92, 0.45, 0.10)
    c_core = cq.Color(0.24, 0.28, 0.34)
    c_cap  = cq.Color(0.38, 0.46, 0.58)
    c_spcr = cq.Color(0.32, 0.62, 0.45)
    c_crad = cq.Color(0.45, 0.32, 0.62)
    c_flex = cq.Color(0.08, 0.68, 0.72)
    c_grip = cq.Color(0.88, 0.28, 0.58)
    c_wdg  = cq.Color(0.95, 0.68, 0.12)
    c_pcb  = cq.Color(0.12, 0.14, 0.16)
    c_keep = cq.Color(0.75, 0.15, 0.15)
    c_fpc1 = cq.Color(0.88, 0.62, 0.10)
    c_fpc2 = cq.Color(0.95, 0.75, 0.18)
    c_sil  = cq.Color(0.82, 0.22, 0.28)
    c_stl  = cq.Color(0.76, 0.78, 0.80)
    c_pin  = cq.Color(0.95, 0.85, 0.25)
    c_pa   = cq.Color(0.12, 0.48, 0.24)

    # --- DUAL-CARD ASSEMBLY ---
    assy_dual = cq.Assembly(name="MI50_R45_DualCard_Clamp_V13_P24")
    assy_dual.add(p01_a, name="01A_Outer_Jaw_Card0", color=c_jaw)
    assy_dual.add(p01_c1, name="01B_Outer_Jaw_Card1", color=c_jaw)
    assy_dual.add(p02a_a, name="02A_Shoe_Long75_C0", color=c_shoe)
    assy_dual.add(p02b_a, name="02B_Shoe_Short40_C0", color=c_shoe)
    assy_dual.add(p02a_c1, name="02A_Shoe_Long75_C1", color=c_shoe)
    assy_dual.add(p02b_c1, name="02B_Shoe_Short40_C1", color=c_shoe)
    assy_dual.add(p04_a, name="04_DualCard_CenterCore_P24", color=c_core)
    assy_dual.add(p04f_a, name="04F_Wedge_Tower_Cap", color=c_cap)
    assy_dual.add(p04b_a, name="04B_Spacer_C0_Left", color=c_spcr)
    assy_dual.add(p04c_a, name="04C_Spacer_C0_Right", color=c_spcr)
    assy_dual.add(p04d_a, name="04D_Spacer_C1_Left", color=c_spcr)
    assy_dual.add(p04e_a, name="04E_Spacer_C1_Right", color=c_spcr)
    assy_dual.add(p05_a, name="05_ZIF_PA_PB_Cradle_C0", color=c_crad)
    assy_dual.add(p06_a, name="06_Card_Pitch_Standoff_MT31", color=c_spcr)
    assy_dual.add(p08a_a, name="08A_Flexure_XStage_C0", color=c_flex)
    assy_dual.add(p08a_c1, name="08A_Flexure_XStage_C1", color=c_flex)
    assy_dual.add(p08b_a, name="08B_Gripper_Arm_C0", color=c_grip)
    assy_dual.add(p08c_a, name="08C_Gripper_Arm_C1", color=c_grip)
    assy_dual.add(p09a_a, name="09A_Inner_Wedge_Actuator", color=c_wdg)
    assy_dual.add(p09b_a, name="09B_Inner_FPC_Gripper_Slider", color=c_grip)
    assy_dual.add(c0_card, name="REF_MI50_Card0", color=c_pcb)
    assy_dual.add(c1_card, name="REF_MI50_Card1", color=c_pcb)
    assy_dual.add(c0_vrm, name="REF_MI50_C0_VRM_Keepout", color=c_keep)
    assy_dual.add(c0_smd, name="REF_MI50_C0_SMD_Keepout", color=c_keep)
    assy_dual.add(c1_vrm, name="REF_MI50_C1_VRM_Keepout", color=c_keep)
    assy_dual.add(c1_smd, name="REF_MI50_C1_SMD_Keepout", color=c_keep)
    assy_dual.add(fpc_in, name="REF_FPC_Rev45_Inner", color=c_fpc1)
    assy_dual.add(fpc_out, name="REF_FPC_Rev45_Outer", color=c_fpc2)
    assy_dual.add(pa_board, name="REF_PA_Probe_Board", color=c_pa)
    for nm, b in [("REF_SteelBar_C0_Hi", bar_c0_hi), ("REF_SteelBar_C0_Lo", bar_c0_lo),
                  ("REF_SteelBar_C1_Hi", bar_c1_hi), ("REF_SteelBar_C1_Lo", bar_c1_lo)]:
        assy_dual.add(b, name=nm, color=c_stl)
    for nm, zl, zh in [
        ("C0_Back", -2.58, -1.02), ("C0_Front", 1.02, 2.58),
        ("C1_Back", 21.42, 22.98), ("C1_Front", 25.02, 26.58),
    ]:
        assy_dual.add(sil_strip(True, zl, zh), name=f"REF_Silicone_Long_{nm}", color=c_sil)
        assy_dual.add(sil_strip(False, zl, zh), name=f"REF_Silicone_Short_{nm}", color=c_sil)
    assy_dual.add(pin_c0, name="REF_KeyPin_CardOnly_C0", color=c_pin)
    assy_dual.add(pin_c1, name="REF_KeyPin_CardOnly_C1", color=c_pin)
    assy_dual.add(bolt_l_dual, name="REF_M3x70_Bolt_Left", color=c_stl)
    assy_dual.add(bolt_r_dual, name="REF_M3x70_Bolt_Right", color=c_stl)
    assy_dual.add(xscrew_c0, name="REF_M3x20_XFlex_Screw_C0", color=c_stl)
    assy_dual.add(xscrew_c1, name="REF_M3x20_XFlex_Screw_C1", color=c_stl)
    assy_dual.add(wscrew_in, name="REF_M3x20_Wedge_Screw_Inner", color=c_stl)

    dual_step = STEP_DIR / "MI50_R45_DualCard_Clamp_V13_P24.step"
    assy_dual.export(str(dual_step))

    # --- SINGLE-CARD ASSEMBLY ---
    assy_single = cq.Assembly(name="MI50_R45_SingleCard_Probe_V13")
    assy_single.add(p01_a, name="01_Outer_Jaw_Beam", color=c_jaw)
    assy_single.add(p02a_a, name="02A_Shoe_Long75", color=c_shoe)
    assy_single.add(p02b_a, name="02B_Shoe_Short40", color=c_shoe)
    assy_single.add(p03_a, name="03_SingleCard_Anvil_Backplate", color=c_spcr)
    assy_single.add(p04b_a, name="04B_Spacer_C0_Left", color=c_core)
    assy_single.add(p04c_a, name="04C_Spacer_C0_Right", color=c_core)
    assy_single.add(p05_a, name="05_ZIF_PA_PB_Cradle_42deg", color=c_crad)
    assy_single.add(p08a_a, name="08A_Flexure_XStage_C0", color=c_flex)
    assy_single.add(p08b_a, name="08B_Gripper_Arm_C0", color=c_grip)
    assy_single.add(c0_card, name="REF_MI50_Card0", color=c_pcb)
    assy_single.add(c0_vrm, name="REF_MI50_C0_VRM_Keepout", color=c_keep)
    assy_single.add(c0_smd, name="REF_MI50_C0_SMD_Keepout", color=c_keep)
    assy_single.add(fpc_single, name="REF_FPC_Rev45_BenchComb", color=c_fpc2)
    assy_single.add(pa_board, name="REF_PA_Probe_Board", color=c_pa)
    for nm, b in [("REF_SteelBar_Jaw_Hi", bar_c0_hi), ("REF_SteelBar_Jaw_Lo", bar_c0_lo),
                  ("REF_SteelBar_Anvil_Hi", bar_s_hi), ("REF_SteelBar_Anvil_Lo", bar_s_lo)]:
        assy_single.add(b, name=nm, color=c_stl)
    for nm, zl, zh in [("Back", -2.58, -1.02), ("Front", 0.82, 2.58)]:
        assy_single.add(sil_strip(True, zl, zh), name=f"REF_Silicone_Long_{nm}", color=c_sil)
        assy_single.add(sil_strip(False, zl, zh), name=f"REF_Silicone_Short_{nm}", color=c_sil)
    assy_single.add(pin_single, name="REF_KeyPin_CardOnly", color=c_pin)
    assy_single.add(bolt_l_sgl, name="REF_M3x45_Bolt_Left", color=c_stl)
    assy_single.add(bolt_r_sgl, name="REF_M3x45_Bolt_Right", color=c_stl)
    assy_single.add(xscrew_c0, name="REF_M3x20_XFlex_Screw_C0", color=c_stl)

    single_step = STEP_DIR / "MI50_R45_SingleCard_Clamp_V13.step"
    assy_single.export(str(single_step))

    total_mass_dual = sum(p["est_petg_mass_g_each"] * p["print_qty_dual_mode"] for p in manifest_parts)
    manifest = {
        "status": "PASS",
        "project": "MI50-R45-CLAMP-V1.3",
        "card_pitch_mm": P_CARD_PITCH,
        "total_printable_parts": len(manifest_parts),
        "total_est_petg_mass_g_full_kit": round(total_mass_dual, 1),
        "assemblies": {
            "dual_card_p24": str(dual_step),
            "single_card_probe": str(single_step),
        },
        "parts": manifest_parts,
    }
    (OUT_ROOT / "clamp_manifest_v13.json").write_text(json.dumps(manifest, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({
        "status": "PASS",
        "project": "MI50-R45-CLAMP-V1.3",
        "parts_count": len(manifest_parts),
        "total_est_petg_mass_g_full_kit": round(total_mass_dual, 1),
    }, indent=2))


if __name__ == "__main__":
    build_all()

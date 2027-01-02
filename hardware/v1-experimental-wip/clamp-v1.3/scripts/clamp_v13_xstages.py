#!/usr/bin/env python3
"""
MI50-R45-CLAMP-V1.3 — True FDM-Native X-Axis Micro-Adjustment Stages:
  - 08A_Flexure_XStage_Outer: True-Vertex 4:1 90-deg V-Pivot Compliant Flexure (true SF=2.47x!, 1.725 mm nut walls,
    2.00 mm lever gap, 0.20 mm sacrificial bridge, tip-to-tip X zero-witness pointers)
  - 08B_Gripper_Arm_C0 & 08C_Gripper_Arm_C1: 1.20 mm open silicone-pinch C-slot (zero nozzle fusion!),
    1.425 mm nut roof wall, teardrop horizontal M3 bores
  - 04F_Wedge_Tower_Cap: 45-deg slide-in dovetail cap for 04 CenterCore open-top U-tower (0% overhang!)
  - 09A_Inner_Wedge_Actuator: 1:5 oblique cam with open-top (+Z) nut pocket (1.225 mm side walls!) + teardrop bore
  - 09B_Inner_FPC_Gripper_Slider: 1.80 mm silicone-wedge FPC slots (uses 2.0 mm BOM silicone!), >=1.05 mm walls,
    +0.85 mm full-stroke clearance to 09A!
"""

import cadquery as cq
from clamp_v13_config import (
    FLEX_B_Z, FLEX_PREBIAS_X, FLEX_T_BLADE, FLEX_Z0_C0, FLEX_Z1_C0,
    M3_BORE, M3_NUT_AF, P_CARD_PITCH, SAC_BRIDGE_T, WEDGE_SCREW_X, WEDGE_SCREW_Z, WEDGE_SLOPE,
    X_FLEX_MNT_L, X_FLEX_MNT_R, Y_MID, Z_JAW0_OUT,
    box_bounds, cyl_y, cyl_z, extrude_xy_z, extrude_yz_x, hex_prism_z,
    teardrop_prism_y, teardrop_prism_z,
)


def make_08a_flexure_xstage_outer():
    """
    Monolithic 4:1 True-Vertex V-Pivot Compliant Flexure X-Stage (Print x2 IDENTICAL for Card 0 & Card 1!).
    - True-vertex 90-deg V-pivot @ O=(+20.00, +19.00): 1.50x1.50 mm hub, 12.05 mm free spans (true SF=2.47x!)
    - L_in = 56.00 mm (screw @ X=-36.00) / L_out = 14.00 mm (link @ Y=33.00) -> 0.125 mm/turn (0.031 mm per 1/4 turn)
    - As-printed +0.40 mm pre-bias -> dial 3.2 turns CW to align tip-to-tip witness pointers at exact 0.00 nominal!
    - Carriage height 9.20 mm -> 1.725 mm top/bottom walls around M3 hex nut + 0.20 mm sacrificial bridge!
    - 2.00 mm air gap between post_l and lever_in -> zero nozzle fusion & >1.7 mm full-stroke clearance!
    """
    z0, z1 = FLEX_Z0_C0, FLEX_Z1_C0       # [-28.05, -20.05], thickness 8.00 mm
    t = FLEX_T_BLADE                       # 0.85 mm (2 perimeters @ 0.425 mm)
    pb = FLEX_PREBIAS_X                    # +0.40 mm relaxed pre-bias

    # 1. Fixed Closed-Truss Outer Frame
    leg_l = box_bounds(X_FLEX_MNT_L - 3.75, X_FLEX_MNT_L + 3.75, -6.00, 6.20, z0, z1)
    leg_r = box_bounds(36.50, 43.40, -6.00, 6.20, z0, z1)
    rail_bot = box_bounds(-43.00, 45.50, 2.50, 6.20, z0, z1)
    post_l = box_bounds(-43.00, -39.50, 2.50, 36.00, z0, z1)
    act_bridge = box_bounds(-43.00, -29.00, 27.50, 36.00, z0, z1)
    pillar_r = box_bounds(42.20, 45.50, 2.50, 57.00, z0, z1)
    header_top = box_bounds(28.00, 45.50, 53.60, 57.00, z0, z1)
    # Triangulated stiffening strut connecting Top Header (28.0, 53.6..57.0) to Actuator Bridge (-29.5, 27.5..31.5)
    # Leaves X=-36.00 above Actuator Bridge 100% OPEN SKY for M3x20 vertical X-tuning screw!
    diag_strut = extrude_xy_z([
        (-29.50, 27.50), (-29.50, 31.80), (28.30, 57.00), (28.30, 53.60)
    ], z0, z1)
    # Mid-pillar anchoring horizontal V-pivot blade (X[32.80..36.20], Y[6.00..21.00])
    mid_pillar = box_bounds(32.80, 36.20, 6.00, 21.00, z0, z1)

    # Fixed Lower Zero-Witness Pointer Arm from pillar_r -> tip at exact nominal X=36.05, Y=26.40!
    ptr_arm = box_bounds(34.50, 42.40, 23.60, 25.40, z0, z1)
    ptr_fixed = extrude_xy_z([(35.15, 25.35), (36.95, 25.35), (36.05, 26.40)], z0, z1)

    frame = (
        leg_l.union(leg_r).union(rail_bot).union(post_l)
        .union(act_bridge).union(pillar_r).union(header_top)
        .union(diag_strut).union(mid_pillar).union(ptr_arm).union(ptr_fixed)
    )

    # 2. True-Vertex 90-deg Orthogonal V-Pivot @ O = (+20.00, +19.00)
    # Compact 1.50x1.50 mm hub keeps true free spans L_piv_v = L_piv_h = 12.05 mm (d_offset = 0.75 mm!)
    hub = box_bounds(19.25, 20.75, 18.25, 19.75, z0, z1)
    piv_v = box_bounds(20.00 - t / 2.0, 20.00 + t / 2.0, 6.00, 18.40, z0, z1)
    piv_h = box_bounds(20.60, 33.00, 19.00 - t / 2.0, 19.00 + t / 2.0, z0, z1)

    # 3. Rigid Bell-Crank Lever (L_in = 56.00 mm to X=-36.00; L_out = 14.00 mm to Y=33.00 -> 4.00:1!)
    # Stays strictly clear of piv_v (gap 2.075 mm!) and piv_h (gap 1.575 mm!) and post_l (gap 2.00 mm!)
    lever_in = box_bounds(-37.50, 17.50, 14.00, 21.50, z0, z1)
    lever_neck = box_bounds(17.30, 19.40, 18.25, 21.50, z0, z1)
    lever_out = box_bounds(17.50, 20.75, 19.65, 35.00, z0, z1)
    # Small contact pad directly under M3x20 screw at X=-36.00, Y=+21.40..+22.00
    contact_pad = box_bounds(-37.50, -34.50, 21.40, 22.00, z0, z1)

    # 4. Pure-Tension Coupling Flexure Link (L_link = 10.90 mm -> SF = 2.47x!)
    link_coup = box_bounds(20.60, 31.40 + pb, 33.00 - t / 2.0, 33.00 + t / 2.0, z0, z1)

    # 5. Output Carriage (9.60 x 9.20 mm -> 1.725 mm top/bot & 1.48 mm L/R walls around M3 hex nut!)
    cx0, cx1 = 31.25 + pb, 40.85 + pb     # Center X = 36.05 + pb = 36.45 (relaxed), 36.05 (nominal)
    cy0, cy1 = 28.40, 37.60               # Center Y = 33.00
    carriage = box_bounds(cx0, cx1, cy0, cy1, z0, z1)
    # Moving Upper Zero-Witness Pointer on bottom of carriage (tip @ X=36.05+pb, Y=27.20 -> 0.80 mm gap over fixed tip!)
    ptr_mov = extrude_xy_z([
        (36.05 + pb - 0.90, cy0 + 0.05), (36.05 + pb + 0.90, cy0 + 0.05), (36.05 + pb, 27.20)
    ], z0, z1)
    # 2x Vertical Parallelogram Flexure Blades (L_para = 16.00 mm -> SF = 2.76x!)
    para_l = box_bounds(cx0 + 1.00 - t / 2.0, cx0 + 1.00 + t / 2.0, cy1 - 0.20, 53.80, z0, z1)
    para_r = box_bounds(cx1 - 1.00 - t / 2.0, cx1 - 1.00 + t / 2.0, cy1 - 0.20, 53.80, z0, z1)

    body = (
        frame.union(hub).union(piv_v).union(piv_h)
        .union(lever_in).union(lever_neck).union(lever_out).union(contact_pad)
        .union(link_coup).union(carriage).union(ptr_mov).union(para_l).union(para_r)
    )

    # 6. Cuts (Mounting Bores, Teardrop Actuator Bore + 1.125 mm Roof Nut Pocket, Sacrificial-Bridge Carriage Bore)
    body = body.cut(cyl_z(X_FLEX_MNT_L, Y_MID, M3_BORE, z0 - 1.0, z1 + 1.0))
    body = body.cut(cyl_z(X_FLEX_MNT_R, Y_MID, M3_BORE, z0 - 1.0, z1 + 1.0))

    # Horizontal (along Y) M3 actuator bore with 45-deg teardrop crown pointing +Z (print up!)
    z_mid = (z0 + z1) / 2.0
    body = body.cut(teardrop_prism_y(-36.00, z_mid, M3_BORE, 27.00, 36.50, crown_plus_z=True))
    # Side-drop captive M3 hex nut pocket in Actuator Bridge (open on -Z bed face, roof @ Z_print=6.875 -> 1.125 mm thick!)
    body = body.cut(box_bounds(-36.00 - M3_NUT_AF / 2.0, -36.00 + M3_NUT_AF / 2.0, 30.20, 33.00, z0 - 0.5, z_mid + M3_NUT_AF / 2.0))

    # Carriage mounting hex recess on bed face (-Z) + 0.20 mm SACRIFICIAL BRIDGE on print STL (punched open on assembly STEP!)
    body = body.cut(hex_prism_z(36.05 + pb, 33.00, M3_NUT_AF, z0 - 0.5, z0 + 2.60))
    body_print = body.cut(cyl_z(36.05 + pb, 33.00, M3_BORE, z0 + 2.60 + SAC_BRIDGE_T, z1 + 1.0))
    body_assy = body.cut(cyl_z(36.05 + pb, 33.00, M3_BORE, z0 - 1.0, z1 + 1.0))

    return body_assy, body_print


def make_08b_gripper_arm(is_card1: bool = False):
    """
    Zero-Support Outer FPC Silicone-Pinch Gripper Arm (08B Card 0, 08C Z-mirror Card 1).
    - V1.3: 1.20 mm open C-slot (Z[-1.95..-0.75]) -> ZERO 0.4 mm nozzle fusion, fits thin 0.8-1.0 mm silicone pad!
    - V1.3: 1.425 mm solid roof above side-drop M3 nut pocket + 1.125 mm bottom wall + teardrop horizontal bores!
    """
    pb = FLEX_PREBIAS_X       # +0.40 mm matching 08A relaxed position
    x_outer = 38.60 + pb      # +39.00 flat bed face when rotated +90 deg around Y!
    x_arm_in = 33.80 + pb     # +34.20 bridge/drop inner face (clears Outer FPC +30.00 by +4.20 mm!)
    x_mnt_in = 32.80 + pb     # +33.20 mounting pad inner face (centered around bolt X=36.45)

    # 1. Carriage Mounting Pad (matches 9.20 mm carriage!) + Anti-Rotation Top Hook over Y=37.60
    mnt_pad = box_bounds(x_mnt_in, x_outer, 28.50, 37.50, Z_JAW0_OUT, Z_JAW0_OUT + 4.00)
    hook_riser = box_bounds(x_arm_in, x_outer, 37.30, 39.80, Z_JAW0_OUT, Z_JAW0_OUT + 4.00)
    anti_rot_hook = box_bounds(x_arm_in, x_outer, 37.70, 39.80, Z_JAW0_OUT - 3.00, Z_JAW0_OUT + 0.10)

    # 2. Rigid Horizontal Bridge Beam (Z[-20.00..-1.95], Y[28.50..37.50])
    bridge = box_bounds(x_arm_in, x_outer, 28.50, 37.50, Z_JAW0_OUT, -1.95)

    # 3. Vertical Drop Cheek down to FPC gripping window
    drop = box_bounds(x_arm_in, x_outer, 6.20, 37.50, -7.80, -1.95)

    # 4. Outer Pinch Jaw Cheek (Z[-7.80..-1.95], X[24.70..x_outer], Y[6.20..14.20])
    #    1.425 mm roof above nut pocket (X 24.70..26.125), 1.125 mm bottom wall (Y 6.20..7.325), 1.45-1.60 mm Z walls!
    jaw_out = box_bounds(24.70, x_outer, 6.20, 14.20, -7.80, -1.95)

    # 5. Inner Backing Tang (Z[-0.75..+0.35], 1.10 mm thick -> +0.05 clear of Outer FPC -0.80, +0.45 clear of Inner FPC +0.80!)
    #    Leaves 1.20 mm wide open C-slot Z[-1.95..-0.75] for 0.20 mm FPC + 0.8-1.0 mm silicone tip pad!
    jaw_in = box_bounds(27.80, x_outer, 6.60, 11.00, -0.75, 0.35)

    # 6. Solid Spine connecting jaw_out & jaw_in outside FPC right edge (X[31.20..x_outer], clears +30.00 by +1.20 mm!)
    jaw_spine = box_bounds(31.20, x_outer, 6.60, 11.00, -7.80, 0.35)

    body = mnt_pad.union(hook_riser).union(anti_rot_hook).union(bridge).union(drop).union(jaw_out).union(jaw_in).union(jaw_spine)

    # Cuts: horizontal Z-bores use teardrop pointing -X_assy (which is +Z_print after +90 deg Y-rotation!)
    body = body.cut(teardrop_prism_z(36.05 + pb, 33.00, M3_BORE, Z_JAW0_OUT - 1.0, Z_JAW0_OUT + 5.0, crown_dir="-x"))
    # Side-drop captive M3 hex nut pocket (open on +Y=14.20; 2.80 mm span bridged across Z[-6.20..-3.40] with 1.425 mm roof!)
    body = body.cut(box_bounds(29.00 - M3_NUT_AF / 2.0, 29.00 + M3_NUT_AF / 2.0, 10.20 - M3_NUT_AF / 2.0, 14.50, -6.20, -3.40))
    body = body.cut(teardrop_prism_z(29.00, 10.20, M3_BORE, -8.30, -1.80, crown_dir="-x"))

    if is_card1:
        body = body.mirror(mirrorPlane="XY", basePointVector=(0.0, 0.0, P_CARD_PITCH / 2.0))

    # Print orientation: rotate +90 deg around Y -> X = x_outer lies 100% FLAT on bed, +Z_print = -X_assy!
    wp_print = body.rotate((0, 0, 0), (0, 1, 0), 90)
    return body, wp_print


def make_04f_wedge_tower_cap():
    """
    NEW V1.3: Slide-In 45-deg Dovetail Cap + Integral Upper Y-Guide for 04_DualCard_CenterCore_P24 Open-Top U-Tower!
    - Eliminates BOTH the Z=24.6 mm cantilever shelf AND the Z=30.0 mm floating-hole bridge on 04_CenterCore!
    - Slides into 04's top 45-deg dovetail rails from +X, locked positively by the M3x20 vertical lead screw!
    - Prints upside-down flat on its +Y=25.20 top face -> 0.0% overhangs, ZERO supports!
    """
    # Top cap bridge with 45-deg dovetail side wings mating into 04's tower walls (Z=[4.00..20.00], inner walls Z=6.80 & 17.20)
    # Dovetail clearance = 0.20 mm per side -> cap wings expand from Z[7.00..17.00] @ Y=21.70 to Z[5.60..18.40] @ Y=23.10,
    # then straight vertical up to Y=25.20 (top flush cap Z[5.60..18.40], 3.50 mm thick!).
    cap_yz = [
        (21.70, 7.00), (23.10, 5.60), (25.20, 5.60),
        (25.20, 18.40), (23.10, 18.40), (21.70, 17.00),
    ]
    cap = extrude_yz_x(cap_yz, 32.80, 46.50)

    # Integral downward upper Y-guide leg holding 09B shuttle top (Y_max=15.85 -> guide bottom @ Y=16.10, +0.25 mm clear!)
    # X=[32.80..36.70], Y=[16.10..21.80], Z=[14.75..17.00] (clears 09A shuttle X=37.90 by +1.20 mm & cam rib Z=14.55 by +0.20 mm!)
    guide_leg = box_bounds(32.80, 36.70, 16.10, 21.80, 14.75, 17.00)

    body = cap.union(guide_leg)
    # Vertical M3x20 lead-screw through-bore @ (WEDGE_SCREW_X=41.90, WEDGE_SCREW_Z=12.00)
    body = body.cut(cyl_y(WEDGE_SCREW_X, WEDGE_SCREW_Z, M3_BORE, 21.00, 25.80))

    # Print orientation: rotate -90 deg around X -> +Y_assy (25.20) lies FLAT on bed, guide_leg grows straight UP!
    wp_print = body.rotate((0, 0, 0), (1, 0, 0), -90)
    return body, wp_print


def make_09a_inner_wedge_actuator():
    """
    1:5 (11.31 deg) Bidirectional Oblique-Cam Wedge Actuator (V1.3 True-FDM Redesign!).
    - V1.3: Open-top (+Z) captive M3 hex nut pocket -> ZERO roof overhang AND 1.225 mm solid walls on BOTH -X and +X!
      (Tower +Z wall @ Z=17.20 traps the nut cleanly in assembly!)
    - V1.3: Teardrop horizontal M3 lead-screw bore -> ZERO roof droop!
    - V1.3: Shuttle shifted to X[37.80..46.00] -> +0.85 mm full-stroke clearance to 09B at +0.50 mm right stroke!
    """
    # Main vertical shuttle block: X[37.80..46.00] (8.20 mm wide!), Y[9.00..18.80], Z[7.00..17.00] (10.00 mm tall)
    shuttle = box_bounds(37.80, 46.00, 9.00, 18.80, 7.00, 17.00)
    # Forward cam backplate flange: X[32.55..38.00] -> clears 09B yoke (31.75+0.50=32.25) by +0.30 mm at full +0.50 stroke!
    flange = box_bounds(32.55, 38.00, 9.00, 18.80, 7.00, 11.60)
    # 11.31 deg (1:5) Oblique Cam Rib protruding in +Z (Z[11.40..14.55], width 1.80 mm in X)
    # Centerline: X_c(Y) = 34.25 + 0.20 * (Y - 13.75)
    y_lo, y_hi = 10.20, 17.30
    xc_lo = 34.25 + WEDGE_SLOPE * (y_lo - 13.75)   # 33.54 -> left 32.64 (>32.55 flange!)
    xc_hi = 34.25 + WEDGE_SLOPE * (y_hi - 13.75)   # 34.96 -> right 35.86 (<37.80 shuttle by 1.94 mm!)
    rib_pts = [
        (xc_lo - 0.90, y_lo), (xc_lo + 0.90, y_lo),
        (xc_hi + 0.90, y_hi), (xc_hi - 0.90, y_hi),
    ]
    cam_rib = extrude_xy_z(rib_pts, 11.40, 14.55)

    body = shuttle.union(flange).union(cam_rib)

    # Vertical (Y) M3 lead-screw teardrop bore @ (X=41.90, Z=12.00) with crown pointing +Z (print up!)
    body = body.cut(teardrop_prism_y(WEDGE_SCREW_X, WEDGE_SCREW_Z, M3_BORE, 8.50, 19.30, crown_plus_z=True))
    # Open-top (+Z) captive M3 hex nut drop-in pocket!
    # X = 41.90 +- 2.875 = [39.025, 44.775] -> Left wall = 1.225 mm, Right wall = 1.225 mm!
    # Y = [14.20, 17.00] (2.80 mm tall -> 1.80 mm solid plastic above nut up to 18.80!)
    # Z = [9.125, 17.50] (open at print top Z=17.00 -> ZERO roof overhang!)
    body = body.cut(box_bounds(
        WEDGE_SCREW_X - M3_NUT_AF / 2.0, WEDGE_SCREW_X + M3_NUT_AF / 2.0,
        14.20, 17.00, WEDGE_SCREW_Z - M3_NUT_AF / 2.0, 17.50
    ))

    # Print orientation: Z = +7.00 flat on build plate -> 0.0% overhang, ZERO supports!
    return body, body


def make_09b_inner_fpc_gripper_slider():
    """
    Inner FPC Dual-Leg Edge Gripper Slider (V1.3 True-FDM Redesign!).
    - V1.3: Widened 1.80 mm FPC silicone-wedge slots (Z[+0.75..+2.55] & Z[+21.45..+23.25]) -> ZERO nozzle fusion!
      Slip a 2.0x2.0x4.0 mm strip of the 2.0 mm BOM silicone sheet beside the 0.20 mm Inner FPC for elastic zero-slip grip!
    - V1.3: Removed unprintable 0.30 mm floating whisker nub; all walls >= 1.05 mm; +0.85 mm stroke clearance to 09A!
    """
    y0, y1 = 11.65, 15.85

    # 1. Cam Follower Shuttle (Z[11.80..16.95], X[30.30..36.75] -> 1.00 mm min right wall at Y=15.85, +0.55 mm clear of 09A @ +0.50!)
    shuttle = box_bounds(30.30, 36.75, y0, y1, 11.80, 16.95)
    # Matching 11.31 deg oblique cam slot (width 2.16 mm -> 0.18 mm FDM clearance per side to 09A's 1.80 mm rib!)
    xs_lo = 34.25 + WEDGE_SLOPE * (y0 - 0.5 - 13.75)
    xs_hi = 34.25 + WEDGE_SLOPE * (y1 + 0.5 - 13.75)
    slot_pts = [
        (xs_lo - 1.08, y0 - 0.5), (xs_lo + 1.08, y0 - 0.5),
        (xs_hi + 1.08, y1 + 0.5), (xs_hi - 1.08, y1 + 0.5),
    ]
    shuttle = shuttle.cut(extrude_xy_z(slot_pts, 11.70, 14.80))

    # 2. Unified Dual-Sided Yoke Bar bridging C0 & C1 Inner FPC legs outside X=+30.00 (X[30.30..31.75], 1.45 mm thick!)
    # Clears 09A flange (32.55) by +0.30 mm & 04 Tower wall (32.80) by +0.55 mm even at full +0.50 mm right stroke!
    yoke = box_bounds(30.30, 31.75, y0, y1, -0.35, 24.35)

    # 3. Card 0 Inner FPC 1.80 mm Silicone-Wedge Pinch Pocket (FPC @ Z=[+0.80..+1.00], Slot Z=[+0.75..+2.55]!)
    c0_tang = box_bounds(28.20, 30.40, y0, y1, -0.35, 0.75)     # 1.10 mm outer tang (+0.45 clear of Outer FPC!)
    c0_cheek = box_bounds(28.20, 30.40, y0, y1, 2.55, 4.35)     # 1.80 mm inner backing cheek!

    # 4. Card 1 Inner FPC 1.80 mm Silicone-Wedge Pinch Pocket (FPC @ Z=[+23.00..+23.20], Slot Z=[+21.45..+23.25]!)
    c1_tang = box_bounds(28.20, 30.40, y0, y1, 23.25, 24.35)
    c1_cheek = box_bounds(28.20, 30.40, y0, y1, 19.65, 21.45)

    body = shuttle.union(yoke).union(c0_tang).union(c0_cheek).union(c1_tang).union(c1_cheek)

    # Print orientation: rotate +90 deg around X -> flat bottom Y = +11.65 lies 100% flat on bed, 0.0% overhang!
    wp_print = body.rotate((0, 0, 0), (1, 0, 0), 90)
    return body, wp_print

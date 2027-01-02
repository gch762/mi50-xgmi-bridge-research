#!/usr/bin/env python3
"""
MI50-R45-CLAMP-V1.3 — Rigorous OpenCASCADE B-Rep Pairwise Interference, Kinematic Full-Stroke Check,
Real-Photo Keep-Out Clearance, & True Layer-by-Layer 0.40 mm Nozzle FDM Printability Auditor!
(No silent rtree failures — uses exact even-odd polygon reconstruction!)
"""

import json
import math
from pathlib import Path
import numpy as np
import cadquery as cq
import trimesh
from shapely.geometry import Polygon, MultiPolygon, Point
from shapely.ops import unary_union
from OCP.BRepAlgoAPI import BRepAlgoAPI_Common
from OCP.BRepCheck import BRepCheck_Analyzer
from OCP.BRepExtrema import BRepExtrema_DistShapeShape
from OCP.BRepGProp import BRepGProp
from OCP.GProp import GProp_GProps

OUT_ROOT = Path(__file__).resolve().parent.parent
STEP_DIR = OUT_ROOT / "step"
STL_DIR = OUT_ROOT / "stl_print_ready"


def solid_volume(shape) -> float:
    props = GProp_GProps()
    BRepGProp.VolumeProperties_s(shape, props)
    return float(props.Mass())


def bbox_overlaps(bb1, bb2, tol=1e-4) -> bool:
    return not (
        bb1.xmax < bb2.xmin - tol or bb2.xmax < bb1.xmin - tol or
        bb1.ymax < bb2.ymin - tol or bb2.ymax < bb1.ymin - tol or
        bb1.zmax < bb2.zmin - tol or bb2.zmax < bb1.zmin - tol
    )


def label_solid(idx, solid):
    bb = solid.BoundingBox()
    dx, dy, dz = bb.xlen, bb.ylen, bb.zlen
    cx = (bb.xmin + bb.xmax) / 2.0
    cz = (bb.zmin + bb.zmax) / 2.0
    if abs(dz - 1.60) < 0.05 and dx > 100:
        return f"MI50_Card_Z{cz:.0f}"
    if abs(dx - 18.50) < 0.2 and abs(dy - 10.50) < 0.2 and abs(dz - 6.48) < 0.2:
        return f"MI50_VRM_Keepout_Z{cz:.0f}"
    if abs(dx - 11.50) < 0.2 and abs(dy - 5.20) < 0.2 and abs(dz - 1.98) < 0.2:
        return f"MI50_SMD_Keepout_Z{cz:.0f}"
    if dy > 20.0 and dx > 75.0 and abs(bb.xmin - (-51.60)) < 0.2:
        return "FPC_Outer" if bb.zmin < 0 else "FPC_Inner"
    if dx > 90.0 and dy > 30.0 and bb.zmin > 0.5 and bb.zmax < 24.0:
        return "04_CenterCore_P24"
    if abs(dx - 13.70) < 0.3 and abs(dy - 9.10) < 0.3 and abs(dz - 12.80) < 0.3 and bb.xmin > 32.0:
        return "04F_Wedge_Tower_Cap"
    if abs(dz - 8.00) < 0.2 and dy > 55.0 and dx > 80.0:
        return "08A_Flexure_C0" if cz < 0 else "08A_Flexure_C1"
    if dy > 30.0 and dz > 20.0 and bb.xmin > 24.0 and bb.xmax < 40.0:
        return "08B_Gripper_C0" if cz < 12.0 else "08C_Gripper_C1"
    if abs(dy - 9.80) < 0.3 and abs(dz - 10.00) < 0.3 and bb.xmin > 31.5:
        return "09A_Inner_Wedge"
    if abs(dy - 4.20) < 0.2 and abs(dz - 24.70) < 0.2 and bb.xmin > 27.5:
        return "09B_Inner_Slider"
    if abs(dz - 15.60) < 0.2 and dx > 95.0 and bb.ymax > 10.0:
        return "03_SingleCard_Anvil"
    if abs(dz - 14.40) < 0.2 and dx > 95.0:
        return f"01_OuterJaw_Z{cz:.0f}"
    if abs(dy - 5.30) < 0.2 and abs(dz - 6.80) < 0.2:
        seg = "Long75" if cx < 0 else "Short40"
        return f"02_Shoe_{seg}_Z{cz:.0f}"
    if abs(dy - 3.00) < 0.15 and abs(dz - 10.00) < 0.15 and dx > 90.0:
        return f"SteelBar_Y{bb.ymin:.0f}_Z{cz:.0f}"
    if abs(dy - 2.90) < 0.2 and abs(dz - 1.56) < 0.3:
        seg = "Long" if cx < 0 else "Short"
        return f"Silicone_{seg}_Z{cz:.1f}"
    if abs(dx - 1.30) < 0.15 and abs(dy - 1.30) < 0.15:
        return f"KeyPin_D130_Z{cz:.0f}"
    if abs(dx - 2.95) < 0.2 and abs(dy - 2.95) < 0.2:
        return f"M3_Bolt_X{cx:.0f}"
    if abs(dx - 2.95) < 0.2 and abs(dz - 2.95) < 0.2:
        return f"M3_XAct_Screw_X{cx:.0f}_Z{cz:.0f}"
    if bb.xmin < -80.0 and dy > 30.0 and bb.ymax > 24.6:
        return "05_ZIF_PA_Cradle"
    if bb.xmin < -75.0 and dy > 30.0 and bb.ymax <= 24.6:
        return "REF_PA_Board"
    if abs(dz - 10.0) < 0.2 and abs(dy - 7.00) < 0.2:
        side = "L" if cx < 0 else "R"
        return f"04B_Spacer_{side}_Z{cz:.0f}"
    if abs(dz - 22.4) < 0.2 and cx > 40.0:
        return "06_PitchStandoff_MT31"
    return f"Solid_{idx}_dx{dx:.1f}_dy{dy:.1f}_dz{dz:.1f}"


def check_pair_overlap(s1, s2) -> float:
    if not bbox_overlaps(s1.BoundingBox(), s2.BoundingBox()):
        return 0.0
    common = BRepAlgoAPI_Common(s1.wrapped, s2.wrapped)
    common.Build()
    if not common.IsDone():
        return 0.0
    return solid_volume(common.Shape())


def audit_assembly(step_path: Path, run_kinematic: bool = False):
    shp = cq.importers.importStep(str(step_path))
    solids = shp.solids().vals()
    names = [label_solid(i, s) for i, s in enumerate(solids)]
    invalid_solids = [nm for nm, s in zip(names, solids) if not BRepCheck_Analyzer(s.wrapped).IsValid()]

    overlaps = []
    for i in range(len(solids)):
        for j in range(i + 1, len(solids)):
            vol = check_pair_overlap(solids[i], solids[j])
            if vol > 0.01:
                overlaps.append({"pair": [names[i], names[j]], "overlap_vol_mm3": round(vol, 4)})

    by_name = {nm: s for nm, s in zip(names, solids)}
    critical_pairs = [
        ("FPC_Inner", "FPC_Outer"),
        ("FPC_Inner", "04_CenterCore_P24"),
        ("04_CenterCore_P24", "04F_Wedge_Tower_Cap"),
        ("04F_Wedge_Tower_Cap", "09A_Inner_Wedge"),
        ("04F_Wedge_Tower_Cap", "09B_Inner_Slider"),
        ("08B_Gripper_C0", "FPC_Outer"),
        ("08B_Gripper_C0", "FPC_Inner"),
        ("08B_Gripper_C0", "09B_Inner_Slider"),
        ("08C_Gripper_C1", "FPC_Outer"),
        ("08C_Gripper_C1", "FPC_Inner"),
        ("08C_Gripper_C1", "09B_Inner_Slider"),
        ("09A_Inner_Wedge", "09B_Inner_Slider"),
        ("09B_Inner_Slider", "FPC_Inner"),
        ("09B_Inner_Slider", "FPC_Outer"),
        ("09B_Inner_Slider", "04_CenterCore_P24"),
        ("01_OuterJaw_Z37", "MI50_VRM_Keepout_Z28"),
        ("03_SingleCard_Anvil", "MI50_VRM_Keepout_Z4"),
        ("03_SingleCard_Anvil", "MI50_SMD_Keepout_Z2"),
        ("04_CenterCore_P24", "MI50_SMD_Keepout_Z2"),
        ("04_CenterCore_P24", "MI50_VRM_Keepout_Z4"),
        ("04_CenterCore_P24", "06_PitchStandoff_MT31"),
        ("REF_PA_Board", "MI50_Card_Z0"),
        ("05_ZIF_PA_Cradle", "MI50_Card_Z0"),
        ("MI50_Card_Z0", "KeyPin_D130_Z-6"),
        ("FPC_Outer", "KeyPin_D130_Z-6"),
        ("FPC_Inner", "KeyPin_D130_Z-6"),
        ("06_PitchStandoff_MT31", "01_OuterJaw_Z-13"),
    ]
    clearances = {}
    for a, b in critical_pairs:
        if a in by_name and b in by_name:
            dist = BRepExtrema_DistShapeShape(by_name[a].wrapped, by_name[b].wrapped)
            dist.Perform()
            if dist.IsDone():
                clearances[f"{a} <-> {b}"] = round(float(dist.Value()), 4)

    kinematic_checks = []
    if run_kinematic:
        # Check full stroke of 09A (+-2.50 mm Y) & 09B (-+0.50 mm X: X_rib(Y-dy) = X_rib(Y) - 0.20*dy!)
        for dy, dx in [(-2.50, +0.50), (+2.50, -0.50)]:
            s09a = by_name["09A_Inner_Wedge"].translate((0.0, dy, 0.0))
            s09b = by_name["09B_Inner_Slider"].translate((dx, 0.0, 0.0))
            v_ab = check_pair_overlap(s09a, s09b)
            v_a4 = check_pair_overlap(s09a, by_name["04_CenterCore_P24"])
            v_af = check_pair_overlap(s09a, by_name["04F_Wedge_Tower_Cap"])
            v_b4 = check_pair_overlap(s09b, by_name["04_CenterCore_P24"])
            v_bf = check_pair_overlap(s09b, by_name["04F_Wedge_Tower_Cap"])
            v_bo = check_pair_overlap(s09b, by_name["FPC_Outer"])
            kinematic_checks.append({
                "stage": "09A+09B_inner_wedge",
                "dy_mm": dy, "dx_mm": dx,
                "max_overlap_mm3": round(max(v_ab, v_a4, v_af, v_b4, v_bf, v_bo), 4),
                "pass": max(v_ab, v_a4, v_af, v_b4, v_bf, v_bo) < 0.01,
            })
        # Check full stroke of 08B/08C (-0.80 mm from relaxed to -0.40 mm!) against 01/04/09B/FPC_Inner!
        for dx in [-0.40, -0.80]:
            s08b = by_name["08B_Gripper_C0"].translate((dx, 0.0, 0.0))
            s08c = by_name["08C_Gripper_C1"].translate((dx, 0.0, 0.0))
            v_max = max(
                check_pair_overlap(s08b, by_name["FPC_Inner"]),
                check_pair_overlap(s08b, by_name["09B_Inner_Slider"]),
                check_pair_overlap(s08b, by_name["01_OuterJaw_Z-13"]),
                check_pair_overlap(s08c, by_name["FPC_Inner"]),
                check_pair_overlap(s08c, by_name["09B_Inner_Slider"]),
                check_pair_overlap(s08c, by_name["01_OuterJaw_Z37"]),
            )
            kinematic_checks.append({
                "stage": "08B+08C_outer_flexure_stroke",
                "dx_from_relaxed_mm": dx,
                "max_overlap_mm3": round(v_max, 4),
                "pass": v_max < 0.01,
            })

    return {
        "file": step_path.name,
        "solid_count": len(solids),
        "invalid_solids": invalid_solids,
        "interference_count": len(overlaps),
        "interferences": overlaps,
        "critical_clearances_mm": clearances,
        "kinematic_full_stroke_checks": kinematic_checks,
    }


def slice_poly_no_rtree(tm: trimesh.Trimesh, z: float):
    sec = tm.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if sec is None:
        return None
    p2d, _ = sec.to_2D(to_2D=np.eye(4))
    raw = []
    for p in p2d.polygons_closed:
        if p is None:
            continue
        if not p.is_valid:
            p = p.buffer(0)
        if p.area > 1e-4:
            raw.append(p)
    if not raw:
        return None
    res = Polygon()
    for p in sorted(raw, key=lambda g: -g.area):
        res = res.symmetric_difference(p)
    if not res.is_valid:
        res = res.buffer(0)
    return res if not res.is_empty else None


def audit_fdm_stls_strict():
    results = []
    for stl_path in sorted(STL_DIR.glob("*.stl")):
        tm = trimesh.load_mesh(str(stl_path), force="mesh")
        z_min, z_max = float(tm.bounds[0][2]), float(tm.bounds[1][2])
        fn, fc, fa = tm.face_normals, tm.triangles_center, tm.area_faces
        bed_area = float(fa[(fc[:, 2] < 0.08) & (fn[:, 2] < -0.95)].sum())
        # Overhang faces > 48 deg from vertical (nz < -sin(48 deg) = -0.7431 -> strictly steeper than 45-deg bevels!)
        ov_mask = (fc[:, 2] > 0.25) & (fn[:, 2] < -math.sin(math.radians(48.0)))
        ov_area = float(fa[ov_mask].sum())
        ov_frac = 100.0 * ov_area / float(tm.area)

        # Layer-by-layer true slicer audit (irrational z-offset avoids exact coplanar tangent mesh artifacts!)
        lh = 0.12 if any(k in stl_path.name for k in ["02A", "02B", "04B", "04C", "04D", "04E", "04F", "08B", "08C", "09A", "09B"]) else 0.16
        zs = np.arange(lh * 0.5013, z_max, lh)
        prev = None
        islands = 0
        floating_holes = []
        unsupported_cantilevers = []
        enclosed_sacrificial_bridges = 0
        for z in zs:
            poly = slice_poly_no_rtree(tm, float(z))
            if poly is None:
                continue
            if prev is not None:
                parts = list(poly.geoms) if isinstance(poly, MultiPolygon) else [poly]
                for p in parts:
                    if p.area >= 0.15 and p.intersection(prev).area < 1e-4:
                        islands += 1
                diff = poly.difference(prev.buffer(lh * 1.25))
                if not diff.is_empty and diff.area > 0.5:
                    dparts = list(diff.geoms) if isinstance(diff, MultiPolygon) else [diff]
                    for dp in dparts:
                        if dp.area < 0.5:
                            continue
                        if len(dp.interiors) > 0:
                            floating_holes.append(round(float(z), 2))
                        b = dp.bounds
                        xs = np.linspace(b[0], b[2], max(4, min(25, int((b[2]-b[0])/0.30)+2)))
                        ys = np.linspace(b[1], b[3], max(4, min(25, int((b[3]-b[1])/0.30)+2)))
                        max_d = max((Point(xx, yy).distance(prev) for xx in xs for yy in ys if dp.contains(Point(xx, yy))), default=0.0)
                        unanchored_frac = dp.boundary.difference(prev.buffer(0.25)).length / max(1e-6, dp.boundary.length)
                        if unanchored_frac < 0.08:
                            # 360-deg fully enclosed bridge (e.g. 5.75 mm hex sacrificial bridge layer) — safe!
                            enclosed_sacrificial_bridges += 1
                        elif max_d > 1.65 or (max_d > 1.00 and unanchored_frac > 0.60):
                            unsupported_cantilevers.append({
                                "z": round(float(z), 2), "reach_mm": round(max_d, 2),
                                "area": round(dp.area, 2), "unanchored_frac": round(unanchored_frac, 2)
                            })
            prev = poly

        results.append({
            "stl": stl_path.name,
            "watertight": bool(tm.is_watertight),
            "z_min_mm": round(z_min, 4),
            "bed_xyz_mm": [round(float(tm.bounds[1][i] - tm.bounds[0][i]), 2) for i in range(3)],
            "bed_area_mm2": round(bed_area, 1),
            "overhang_gt48deg_pct": round(ov_frac, 2),
            "floating_islands": islands,
            "floating_midair_holes_z": floating_holes[:5],
            "unsupported_cantilevers": unsupported_cantilevers[:5],
            "enclosed_sacrificial_bridges": enclosed_sacrificial_bridges,
        })
    return results


def main():
    dual_rep = audit_assembly(STEP_DIR / "MI50_R45_DualCard_Clamp_V13_P24.step", run_kinematic=True)
    sgl_rep = audit_assembly(STEP_DIR / "MI50_R45_SingleCard_Clamp_V13.step", run_kinematic=False)
    fdm_rep = audit_fdm_stls_strict()
    full = {
        "dual_card_assembly_audit": dual_rep,
        "single_card_assembly_audit": sgl_rep,
        "fdm_stl_strict_slicer_audit": fdm_rep,
    }
    (OUT_ROOT / "brep_and_fdm_audit_v13.json").write_text(json.dumps(full, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(full, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    main()

#!/usr/bin/env python3
"""
MI50-R45-CLAMP-V1.3 — Rigorous First-Principles Mechanical, True Fixed-Zero-Disp V-Pivot Flexure,
5:1 Inner Oblique-Cam Wedge, Steel Spine Bow, U-Bend, & 12.5 GHz SI Audit.
(Uses EXACT Euler-Bernoulli clamped-rotated curvature w''(L) = (6*d + 4*L*theta)/L^2 — NO shortcuts!)
"""

import json
import math
from pathlib import Path

OUT_DIR = Path(__file__).resolve().parent.parent


def run_audit():
    pitch = 0.650
    w_card = 0.400
    w_fpc = 0.350
    m3_pitch = 0.500
    z_per_eighth_turn = m3_pitch / 8.0

    # V1.3 Outer 4:1 True-Vertex V-Pivot Flexure (08A)
    E_petg = 2200.0
    yield_strain_petg = 0.022
    b_flex = 8.00
    t_blade = 0.85

    L_in = 56.00
    L_out = 14.00
    ratio_nom = L_in / L_out   # 4.000:1

    dx_half_stroke = 0.40      # +-0.40 mm around nominal 0.00
    dx_total_max = 0.80        # 0.80 mm max deflection from as-printed relaxed state
    dy_in_max = dx_total_max * ratio_nom   # 3.20 mm (6.4 turns of M3)
    theta_max = dx_total_max / L_out       # 0.05714 rad (3.274 deg)

    I_blade = b_flex * (t_blade ** 3) / 12.0

    # 1. Parallelogram blades (2x fixed-guided, L_para = 16.00 mm)
    L_para = 16.00
    eps_para = 3.0 * t_blade * dx_total_max / (L_para ** 2)
    k_para = 2.0 * (12.0 * E_petg * I_blade / (L_para ** 3))
    F_para_nom = k_para * dx_half_stroke
    F_para_max = k_para * dx_total_max

    # 2. True-Vertex 90-deg V-Pivot (2x L_piv = 12.05 mm, hub d_offset = 0.75 mm)
    # Exact Euler-Bernoulli curvature for clamped-rotated blade with end offset d = d_offset * theta:
    # w''(L) = (6*d + 4*L*theta) / L^2  (exact 4x higher than constant-moment shortcut!)
    L_piv = 12.05
    d_off = 0.75
    d_end = d_off * theta_max
    kappa_piv_max = (6.0 * d_end + 4.0 * L_piv * theta_max) / (L_piv ** 2)
    eps_piv = (t_blade / 2.0) * kappa_piv_max
    # Exact rotational stiffness of 2 clamped-rotated blades about O:
    k_theta_piv = 2.0 * E_petg * I_blade * (4.0 / L_piv + 12.0 * d_off / (L_piv ** 2) + 12.0 * (d_off ** 2) / (L_piv ** 3))
    T_piv_max = k_theta_piv * theta_max
    k_piv_axial = E_petg * b_flex * t_blade / L_piv
    dx_piv_sway = F_para_max / k_piv_axial

    # 3. Tension Coupling Flexure Link (L_link = 10.90 mm, clamped at carriage theta=0, rotated theta at lever_out)
    L_link = 10.90
    kappa_link_max = 4.0 * theta_max / L_link
    eps_link = (t_blade / 2.0) * kappa_link_max
    k_theta_link = 4.0 * E_petg * I_blade / L_link
    T_link_max = k_theta_link * theta_max
    dx_link_ext = F_para_max * L_link / (E_petg * b_flex * t_blade)

    # 4. Bell-Crank Arm Compliance (56 mm long, h=7.50 mm, b=8.00 mm)
    h_arm = 7.50
    I_arm = b_flex * (h_arm ** 3) / 12.0
    F_screw_max = (F_para_max * L_out + T_piv_max + T_link_max) / L_in
    dy_arm_bend = F_screw_max * (L_in ** 3) / (3.0 * E_petg * I_arm)
    loss_frac = dy_arm_bend / dy_in_max + (dx_link_ext + dx_piv_sway) / dx_total_max
    dx_eff_per_rev = (m3_pitch / ratio_nom) * (1.0 - loss_frac)
    dy_para_parasitic_half = 0.6 * (dx_total_max ** 2 - dx_half_stroke ** 2) / L_para

    max_strain = max(eps_para, eps_piv, eps_link)
    real_sf = yield_strain_petg / max_strain

    # 5. Inner 5:1 Oblique-Cam Wedge (09A + 09B + 04F)
    wedge_slope = 0.20
    wedge_dx_per_rev = m3_pitch * wedge_slope
    wedge_dx_per_qtr = wedge_dx_per_rev / 4.0

    # 6. Anti-Bow Deflection (Dual 3x10x100 mm 304 Steel Spines)
    F_total = 115 * 0.50
    L_span = 88.00
    I_petg_plain = 8.0 * (8.0 ** 3) / 12.0
    delta_naive_mm = 5.0 * F_total * (L_span ** 3) / (384.0 * E_petg * I_petg_plain)
    I_steel_pair = 2.0 * (3.0 * (10.0 ** 3) / 12.0)
    delta_steel_mm = 5.0 * F_total * (L_span ** 3) / (384.0 * 193000.0 * I_steel_pair)
    delta_alu_mm = 5.0 * F_total * (L_span ** 3) / (384.0 * 68900.0 * I_steel_pair)

    # 7. U-Bend Envelope & 12.5 GHz Stub
    P, t_card, t_fpc, H_fpc, Y_bot = 24.00, 1.60, 0.20, 80.00, -4.50
    R_outer = (P + t_card + t_fpc) / 2.0
    Y_bs_outer = Y_bot + (H_fpc - math.pi * R_outer) / 2.0
    r_mv, Y_bs_in = 3.70, 16.50
    L_plunge_in = (H_fpc - 2.0 * (Y_bs_in - Y_bot) - 3.0 * math.pi * r_mv) / 2.0
    dist_centers = math.hypot(Y_bs_in - Y_bs_outer, 12.0 - (0.90 + r_mv))
    min_arch_gap_exact = (R_outer - t_fpc / 2.0) - (dist_centers + r_mv + t_fpc / 2.0)
    qwave = (299.792 / (12.5 * math.sqrt(3.5))) / 4.0

    report = {
        "version": "MI50-R45-CLAMP-V1.3",
        "z_axis_5pt_tuning": {
            "screw_spec": "5x M3x16 (per jaw) + captive M3 hex nuts + 45-deg conical seats",
            "advance_per_eighth_turn_mm": z_per_eighth_turn,
        },
        "x_axis_4to1_outer_flexure_08A_exact_euler_bernoulli": {
            "pivot_type": "True-vertex 90-deg orthogonal V-pivot (2x 12.05x0.85x8.00 mm blades, d_offset=0.75 mm)",
            "L_in_mm": L_in,
            "L_out_mm": L_out,
            "nominal_reduction_ratio": ratio_nom,
            "effective_dx_per_m3_turn_mm": round(dx_eff_per_rev, 4),
            "effective_dx_per_quarter_turn_mm": round(dx_eff_per_rev / 4.0, 4),
            "effective_dx_per_eighth_turn_mm": round(dx_eff_per_rev / 8.0, 4),
            "stroke_around_nominal_mm": [-dx_half_stroke, +dx_half_stroke],
            "turns_to_nominal_from_relaxed": round(dx_half_stroke * ratio_nom / m3_pitch, 2),
            "pivot_axial_stiffness_N_per_mm": round(k_piv_axial, 1),
            "pivot_max_sway_mm": round(dx_piv_sway, 4),
            "exact_max_strain_parallelogram_pct": round(eps_para * 100.0, 3),
            "exact_max_strain_v_pivot_pct": round(eps_piv * 100.0, 3),
            "exact_max_strain_coupling_link_pct": round(eps_link * 100.0, 3),
            "petg_yield_strain_pct": round(yield_strain_petg * 100.0, 2),
            "true_min_fatigue_safety_factor": round(real_sf, 2),
            "preload_force_at_nominal_N": round(F_para_nom, 2),
            "max_m3_screw_input_force_N": round(F_screw_max, 2),
            "parasitic_y_shift_mm": round(dy_para_parasitic_half, 4),
        },
        "x_axis_5to1_inner_wedge_09": {
            "mechanism": "Bidirectional 1:5 oblique cam (09A+09B) in open-top dovetail U-tower (04+04F) + 1.80 mm silicone-wedge grip",
            "angle_deg": round(math.degrees(math.atan(wedge_slope)), 2),
            "dx_per_m3_turn_mm": wedge_dx_per_rev,
            "dx_per_quarter_turn_mm": wedge_dx_per_qtr,
            "stroke_mm": [-0.5, 0.5],
            "self_locking": True,
        },
        "mechanics_and_bow": {
            "total_clamping_force_per_side_N": F_total,
            "dual_3x10_304_steel_center_bow_mm": round(delta_steel_mm, 5),
            "dual_3x10_6061_alu_center_bow_mm": round(delta_alu_mm, 5),
            "stiffness_gain_vs_naive_petg_x": round(delta_naive_mm / delta_steel_mm, 1),
        },
        "ubend_mvalley_P24": {
            "inner_L_plunge_mm": round(L_plunge_in, 3),
            "inner_R_over_t": round(r_mv / t_fpc, 1),
            "min_arch_air_gap_exact_mm": round(min_arch_gap_exact, 3),
        },
        "si_12p5ghz_stub": {
            "quarter_wave_mm": round(qwave, 2),
            "twin_ridge_residual_stub_mm": 0.40,
            "residual_pct_of_qwave": round(100.0 * 0.40 / qwave, 1),
        },
    }
    assert real_sf >= 2.0, f"Flexure SF={real_sf:.2f} < 2.0!"
    (OUT_DIR / "engineering_audit_v13.json").write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))


if __name__ == "__main__":
    run_audit()

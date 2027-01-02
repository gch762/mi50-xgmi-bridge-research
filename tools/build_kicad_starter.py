#!/usr/bin/env python3
"""Generate audited KiCad 9 connector starter libs & 1/2/4-GPU empty skeletons
for the AMD Instinct MI50 230-pin xGMI interface (Amphenol SET023023101011 Rev. 6).

Reads ONLY public repository CSVs (pinout_230.csv, docs/pairs.csv) and produces
deterministic, self-verified KiCad 9 files licensed under CERN-OHL-W-2.0.
"""

from __future__ import annotations

import csv
import json
import os
import re
import sys
import uuid
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
KICAD_DIR = REPO / "kicad"
FP_DIR = KICAD_DIR / "MI50_xGMI.pretty"

UUID_NS = uuid.UUID("a4b26f10-7c4e-4b9c-8b1e-023023101011")
DATASHEET_URL = "https://media.digikey.com/pdf/Data%20Sheets/Amphenol%20PDFs/SET02302310101X-6.pdf"
FP_LIB = "MI50_xGMI"
FP_NAME = "Amphenol_SET023023101011_230P_Rev6"
SYM_LIB = "MI50_xGMI_Reference"
SYM_6U = "MI50_xGMI_SET023023101011_6Unit"
SYM_1U = "MI50_xGMI_SET023023101011_SingleUnit"
DATE_STR = "2027-01-02"
REV_STR = "v0.1.0-reference"


def uid(key: str) -> str:
    return str(uuid.uuid5(UUID_NS, key))


def load_pinout() -> list[dict[str, str]]:
    with (REPO / "pinout_230.csv").open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 230, f"Expected 230 pins, got {len(rows)}"
    return rows


def load_pairs() -> list[dict[str, str]]:
    with (REPO / "docs" / "pairs.csv").open("r", encoding="utf-8", newline="") as f:
        rows = list(csv.DictReader(f))
    assert len(rows) == 68, f"Expected 68 pairs, got {len(rows)}"
    return rows


def pad_coords_rev6(pin: int) -> tuple[float, float]:
    """Return exact Rev. 6 PCB pad (x_mm, y_mm) in KiCad PCB coords (+X right, +Y down).
    Origin = Center locating peg Datum A (Ø1.25 ± 0.025 mm).
    Odd pins (MI50 Front) sit on top row Y = -1.710 mm; even pins (MI50 Back) on Y = +1.710 mm.
    Outer pad span = 4.920 mm, pad length = 1.500 mm => row center spacing = 3.420 mm.
    """
    is_odd = (pin % 2) == 1
    y = -1.710 if is_odd else 1.710
    if pin <= 150:
        k = (pin + 1) // 2  # 1..75
        x = (49.900 if is_odd else 50.225) - (k - 1) * 0.650
    else:
        m = (pin - 150 + 1) // 2  # 1..40
        x = (-2.125 if is_odd else -1.800) - (m - 1) * 0.650
    return round(x, 4), round(y, 4)


def clean_pin_label(row: dict[str, str]) -> str:
    p = int(row["pin"])
    side = "F" if row["side"] == "Front" else "B"
    grp = row["group"]
    cls = row["class"].replace("A_prime", "Ap")
    role = row["role"]
    if role == "GND":
        if grp.startswith("Edge_"):
            return f"P{p:03d}_{side}_{grp.replace('Edge_', '').upper()}_GND"
        return f"P{p:03d}_{side}_{grp}_GND"
    if grp.startswith("Edge_"):
        idx = grp.replace("Edge_", "").upper()
        return f"P{p:03d}_{side}_{idx}_{cls}_{role}"
    return f"P{p:03d}_{side}_{grp}_{cls}_{role}"


def build_footprint() -> str:
    lines = [
        f'(footprint "{FP_NAME}"',
        '  (version 20241229)',
        '  (generator "mi50_kicad_starter")',
        f'  (generator_version "{REV_STR}")',
        '  (layer "F.Cu")',
        '  (descr "Amphenol ICC Slim Cool Edge SET023023101011, 230-pin 0.65mm pitch (75+40 keyed), 1.60mm card, Vertical SMT. Audited against C SET02302310101X rev. 6 proposal drawing & official AP214 STEP (Issue #4). Verify post-rev.6 drawing before production fab.")',
        '  (tags "MI50 xGMI SET023023101011 Amphenol 230P 0.65mm 75+40 SlimCoolEdge")',
        f'  (property "Reference" "J**" (at 9.37 -5.20 0) (layer "F.SilkS") (uuid "{uid("fp_ref")}") (effects (font (size 1.2 1.2) (thickness 0.18))))',
        f'  (property "Value" "SET023023101011" (at 9.37 5.20 0) (layer "F.Fab") (uuid "{uid("fp_val")}") (effects (font (size 1.0 1.0) (thickness 0.15))))',
        f'  (property "Datasheet" "{DATASHEET_URL}" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (uuid "{uid("fp_ds")}") (effects (font (size 1.0 1.0) (thickness 0.15))))',
        f'  (property "Description" "230-pin 0.65mm (75+40) xGMI vertical SMT receptacle, Rev. 6 audited" (at 0 0 0) (unlocked yes) (layer "F.Fab") (hide yes) (uuid "{uid("fp_desc")}") (effects (font (size 1.0 1.0) (thickness 0.15))))',
        '  (attr smd)',
        # Housing outline (7.00 mm width, 93.80 mm ref length: X=-37.53..+56.27)
        f'  (fp_rect (start -37.530 -3.500) (end 56.270 3.500) (stroke (width 0.12) (type solid)) (fill none) (layer "F.Fab") (uuid "{uid("fp_fab_body")}"))',
        # Courtyard encloses full housing + right solder hold-down pad (56.70 mm) + 0.30 mm clearance
        f'  (fp_rect (start -37.830 -3.800) (end 57.000 3.800) (stroke (width 0.05) (type solid)) (fill none) (layer "F.CrtYd") (uuid "{uid("fp_crtyd")}"))',
        # Card-slot end wall reference lines on F.Fab (Left 28.70, Right 51.45 from key datum)
        f'  (fp_line (start -28.700 -2.600) (end -28.700 2.600) (stroke (width 0.10) (type dash)) (layer "F.Fab") (uuid "{uid("fp_wall_l")}"))',
        f'  (fp_line (start 51.450 -2.600) (end 51.450 2.600) (stroke (width 0.10) (type dash)) (layer "F.Fab") (uuid "{uid("fp_wall_r")}"))',
        # Silkscreen end brackets outside pad spans (never overlapping copper)
        f'  (fp_line (start -37.530 -3.700) (end -28.200 -3.700) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{uid("fp_s1")}"))',
        f'  (fp_line (start -37.530 3.700) (end -28.200 3.700) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{uid("fp_s2")}"))',
        f'  (fp_line (start -37.530 -3.700) (end -37.530 3.700) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{uid("fp_s3")}"))',
        f'  (fp_line (start 51.200 -3.700) (end 56.900 -3.700) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{uid("fp_s4")}"))',
        f'  (fp_line (start 51.200 3.700) (end 56.900 3.700) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{uid("fp_s5")}"))',
        f'  (fp_line (start 56.900 -3.700) (end 56.900 3.700) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{uid("fp_s6")}"))',
        # Key datum tick marks on SilkS
        f'  (fp_line (start 0.000 -3.900) (end 0.000 -2.900) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{uid("fp_key_t")}"))',
        f'  (fp_line (start 0.000 2.900) (end 0.000 3.900) (stroke (width 0.15) (type solid)) (layer "F.SilkS") (uuid "{uid("fp_key_b")}"))',
        f'  (fp_text user "KEY A (0,0)" (at 0.0 -0.9 0) (layer "F.Fab") (uuid "{uid("fp_txt_key")}") (effects (font (size 0.55 0.55) (thickness 0.09))))',
        f'  (fp_text user "1" (at 49.90 -3.15 0) (layer "F.SilkS") (uuid "{uid("fp_t1")}") (effects (font (size 0.65 0.65) (thickness 0.11))))',
        f'  (fp_text user "2" (at 50.225 3.15 0) (layer "F.SilkS") (uuid "{uid("fp_t2")}") (effects (font (size 0.65 0.65) (thickness 0.11))))',
        f'  (fp_text user "149" (at 1.80 -3.15 0) (layer "F.SilkS") (uuid "{uid("fp_t149")}") (effects (font (size 0.55 0.55) (thickness 0.10))))',
        f'  (fp_text user "150" (at 2.125 3.15 0) (layer "F.SilkS") (uuid "{uid("fp_t150")}") (effects (font (size 0.55 0.55) (thickness 0.10))))',
        f'  (fp_text user "151" (at -2.125 -3.15 0) (layer "F.SilkS") (uuid "{uid("fp_t151")}") (effects (font (size 0.55 0.55) (thickness 0.10))))',
        f'  (fp_text user "152" (at -1.80 3.15 0) (layer "F.SilkS") (uuid "{uid("fp_t152")}") (effects (font (size 0.55 0.55) (thickness 0.10))))',
        f'  (fp_text user "229" (at -27.475 -3.15 0) (layer "F.SilkS") (uuid "{uid("fp_t229")}") (effects (font (size 0.65 0.65) (thickness 0.11))))',
        f'  (fp_text user "230" (at -27.15 3.15 0) (layer "F.SilkS") (uuid "{uid("fp_t230")}") (effects (font (size 0.65 0.65) (thickness 0.11))))',
    ]
    # 230 audited Rev. 6 signal pads (0.40 x 1.50 mm, outer span 4.92 mm => Y = +-1.710 mm)
    for pin in range(1, 231):
        x, y = pad_coords_rev6(pin)
        lines.append(
            f'  (pad "{pin}" smd roundrect (at {x:.4f} {y:.4f}) (size 0.400 1.500) '
            f'(layers "F.Cu" "F.Paste" "F.Mask") (roundrect_rratio 0.15) (uuid "{uid(f"pad_{pin}")}"))'
        )
    # 3 audited Rev. 6 round NPTH locating peg holes
    pegs = [
        ("peg_center_A", 0.000, 0.000, 1.250),
        ("peg_left", -34.050, 0.000, 2.150),
        ("peg_right", 52.500, 1.000, 1.350),
    ]
    for pname, px, py, pd in pegs:
        lines.append(
            f'  (pad "" np_thru_hole circle (at {px:.4f} {py:.4f}) (size {pd:.3f} {pd:.3f}) '
            f'(drill {pd:.3f}) (layers "*.Cu" "*.Mask") (uuid "{uid(pname)}"))'
        )
    # 1 audited Rev. 6 right mechanical hold-down SMD pad (2.70 x 3.60 mm, X=54.00..56.70)
    lines.append(
        f'  (pad "" smd rect (at 55.3500 0.0000) (size 2.700 3.600) '
        f'(layers "F.Cu" "F.Paste" "F.Mask") (uuid "{uid("holddown_right")}"))'
    )
    lines.append(")")
    return "\n".join(lines) + "\n"


def _sym_pin(x: float, y: float, angle: int, name: str, num: int, length: float = 3.81) -> str:
    return (
        f'      (pin passive line (at {x:.2f} {y:.2f} {angle}) (length {length:.2f}) '
        f'(name "{name}" (effects (font (size 0.89 0.89)))) '
        f'(number "{num}" (effects (font (size 0.89 0.89)))))'
    )


def partition_units(rows: list[dict[str, str]]) -> dict[int, tuple[str, list[dict[str, str]], list[dict[str, str]]]]:
    """Partition all 230 pins into 6 logical schematic units (left_pins, right_pins)."""
    by_pin = {int(r["pin"]): r for r in rows}
    # Unit 1: Sideband & isolation k=1..12 (pins 1..24: 12 Front left, 12 Back right)
    u1_l = [by_pin[2 * k - 1] for k in range(1, 13)]
    u1_r = [by_pin[2 * k] for k in range(1, 13)]

    def bank_pairs(side: str, prefix: str, count: int) -> tuple[list[dict[str, str]], list[dict[str, str]]]:
        half = (count + 1) // 2
        left, right = [], []
        for idx in range(1, count + 1):
            grp = f"{prefix}{idx}"
            members = [r for r in rows if r["side"] == side and r["group"] == grp and r["role"] != "GND"]
            assert len(members) == 2, f"Expected 2 signal pins in {side} {grp}, got {len(members)}"
            members.sort(key=lambda r: int(r["pin"]))
            if idx <= half:
                left.extend(members)
            else:
                right.extend(members)
        return left, right

    u2_l, u2_r = bank_pairs("Front", "L", 21)
    u3_l, u3_r = bank_pairs("Front", "S", 13)
    u4_l, u4_r = bank_pairs("Back", "L", 21)
    u5_l, u5_r = bank_pairs("Back", "S", 13)

    # Unit 6: Remaining 70 main-array GND contacts (35 Front left, 35 Back right)
    gnd_f = sorted([r for r in rows if int(r["pin"]) > 24 and r["side"] == "Front" and r["role"] == "GND"], key=lambda r: int(r["pin"]))
    gnd_b = sorted([r for r in rows if int(r["pin"]) > 24 and r["side"] == "Back" and r["role"] == "GND"], key=lambda r: int(r["pin"]))
    assert len(gnd_f) == 35 and len(gnd_b) == 35

    units = {
        1: ("Sideband & Isolation (k=1..12, Pins 1-24)", u1_l, u1_r),
        2: ("Front Main Array Class A - Long L1..L21 (21 pairs)", u2_l, u2_r),
        3: ("Front Main Array Class A - Short S1..S13 (13 pairs)", u3_l, u3_r),
        4: ("Back Main Array Class B - Long L1..L21 (21 pairs)", u4_l, u4_r),
        5: ("Back Main Array Class B - Short S1..S13 (13 pairs)", u5_l, u5_r),
        6: ("Main Array GND Contacts (70 pins; +12 in Unit A = 82 total)", gnd_f, gnd_b),
    }
    # Verify exact 1..230 coverage
    seen = []
    for _, ls, rs in units.values():
        seen.extend(int(r["pin"]) for r in ls + rs)
    assert sorted(seen) == list(range(1, 231)), f"Pin coverage mismatch: len={len(seen)}"
    return units


def unit_pin_positions(unit_idx: int, left: list[dict[str, str]], right: list[dict[str, str]]) -> tuple[float, float, list[tuple[dict[str, str], float, float, int]]]:
    """Compute crisp 2.54 mm grid positions for a unit. Returns (half_w, half_h, [(row, x, y, angle)])."""
    half_w = 17.78  # 35.56 mm wide body (plenty of room for left/right pin names)
    pin_len = 3.81
    pair_grouped = unit_idx in (2, 3, 4, 5)

    def make_ys(items: list[dict[str, str]]) -> list[float]:
        ys = []
        y = 0.0
        for i in range(len(items)):
            ys.append(y)
            if pair_grouped and (i % 2 == 1) and i + 1 < len(items):
                y -= 5.08  # visual gap between differential pairs
            else:
                y -= 2.54
        return ys

    yl = make_ys(left)
    yr = make_ys(right)
    span = max(abs(yl[-1]) if yl else 0.0, abs(yr[-1]) if yr else 0.0)
    # Snap top/bottom symmetrically to 2.54 mm grid
    half_steps = int(round((span / 2.54) / 2.0)) + 2
    half_h = round(half_steps * 2.54, 2)
    y_top = round((half_steps - 1) * 2.54, 2)

    placed = []
    for row, dy in zip(left, yl):
        placed.append((row, round(-(half_w + pin_len), 2), round(y_top + dy, 2), 0))
    for row, dy in zip(right, yr):
        placed.append((row, round(half_w + pin_len, 2), round(y_top + dy, 2), 180))
    return half_w, half_h, placed


def build_symbol_block_6u(rows: list[dict[str, str]], qualified_name: str) -> str:
    units = partition_units(rows)
    out = [
        f'  (symbol "{qualified_name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
        '    (property "Reference" "J" (at 0 2.54 0) (effects (font (size 1.27 1.27))))',
        '    (property "Value" "SET023023101011" (at 0 -2.54 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "{FP_LIB}:{FP_NAME}" (at 0 0 0) (effects (font (size 1.016 1.016)) hide))',
        f'    (property "Datasheet" "{DATASHEET_URL}" (at 0 0 0) (effects (font (size 1.016 1.016)) hide))',
        '    (property "Description" "MI50 xGMI 230-pin (0.65mm, 75+40) Stage 0 electrical map. SIG_A/SIG_B polarity, lane order & coupling UNVERIFIED." (at 0 0 0) (effects (font (size 1.016 1.016)) hide))',
    ]
    base_name = qualified_name.split(":")[-1]
    for u_idx in range(1, 7):
        _, ls, rs = units[u_idx]
        hw, hh, placed = unit_pin_positions(u_idx, ls, rs)
        out.append(f'    (symbol "{base_name}_{u_idx}_1"')
        out.append(
            f'      (rectangle (start {-hw:.2f} {hh:.2f}) (end {hw:.2f} {-hh:.2f}) '
            f'(stroke (width 0.254) (type default)) (fill (type background)))'
        )
        for r, px, py, ang in placed:
            out.append(_sym_pin(px, py, ang, clean_pin_label(r), int(r["pin"])))
        out.append("    )")
    out.append("  )")
    return "\n".join(out)


def build_symbol_block_1u(rows: list[dict[str, str]], qualified_name: str) -> str:
    by_pin = {int(r["pin"]): r for r in rows}
    hw = 17.78
    pin_len = 3.81
    # 115 pins per side + 1 extra notch gap step = 116 intervals => half_h = 152.40 mm
    hh = 152.40
    y_top = 147.32
    base_name = qualified_name.split(":")[-1]
    out = [
        f'  (symbol "{qualified_name}" (pin_names (offset 1.016)) (exclude_from_sim no) (in_bom yes) (on_board yes)',
        f'    (property "Reference" "J" (at 0 {hh + 2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Value" "SET023023101011" (at 0 {-hh - 2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "{FP_LIB}:{FP_NAME}" (at 0 0 0) (effects (font (size 1.016 1.016)) hide))',
        f'    (property "Datasheet" "{DATASHEET_URL}" (at 0 0 0) (effects (font (size 1.016 1.016)) hide))',
        '    (property "Description" "MI50 xGMI 230-pin single-unit symbol (Odd Front left, Even Back right, notch gap between 149/150 and 151/152)." (at 0 0 0) (effects (font (size 1.016 1.016)) hide))',
        f'    (symbol "{base_name}_0_1"',
        f'      (rectangle (start {-hw:.2f} {hh:.2f}) (end {hw:.2f} {-hh:.2f}) (stroke (width 0.254) (type default)) (fill (type background)))',
        '    )',
        f'    (symbol "{base_name}_1_1"',
    ]
    for idx in range(115):
        extra_gap = 2.54 if idx >= 75 else 0.0
        y = round(y_top - idx * 2.54 - extra_gap, 2)
        p_odd = 2 * idx + 1
        p_even = 2 * idx + 2
        out.append(_sym_pin(-(hw + pin_len), y, 0, clean_pin_label(by_pin[p_odd]), p_odd, pin_len))
        out.append(_sym_pin(hw + pin_len, y, 180, clean_pin_label(by_pin[p_even]), p_even, pin_len))
    out.append("    )")
    out.append("  )")
    return "\n".join(out)


def build_symbol_library(rows: list[dict[str, str]]) -> str:
    return (
        '(kicad_symbol_lib\n'
        '  (version 20241209)\n'
        '  (generator "mi50_kicad_starter")\n'
        f'  (generator_version "{REV_STR}")\n'
        + build_symbol_block_6u(rows, SYM_6U)
        + "\n"
        + build_symbol_block_1u(rows, SYM_1U)
        + "\n)\n"
    )


def make_kicad_pro(proj_name: str) -> str:
    data = {
        "board": {"3dviewports": [], "design_settings": {"defaults": {"board_outline_line_width": 0.1}}},
        "boards": [],
        "cvpcb": {"equivalence_files": []},
        "libraries": {"pinned_footprint_libs": [FP_LIB], "pinned_symbol_libs": [SYM_LIB]},
        "meta": {"filename": f"{proj_name}.kicad_pro", "version": 3},
        "net_settings": {"classes": [{"name": "Default", "clearance": 0.2, "track_width": 0.2}]},
        "pcbnew": {"last_paths": {}, "page_layout_descr_file": ""},
        "schematic": {
            "drawing": {"default_line_thickness": 6.0, "default_text_size": 50.0, "pin_symbol_size": 25.0},
            "legacy_lib_dir": "",
            "legacy_lib_list": [],
            "meta": {"version": 1},
            "ngspice": {},
            "page_layout_descr_file": "",
        },
        "sheets": [],
        "text_variables": {
            "PROJECT_STATUS": "Stage 0 Reference Skeleton (UNWIRED / DO NOT FAB)",
            "CONNECTOR_MPN": "SET023023101011",
        },
    }
    return json.dumps(data, indent=2) + "\n"


def make_lib_tables(rel_prefix: str) -> tuple[str, str]:
    sym_tbl = (
        "(sym_lib_table\n"
        "  (version 7)\n"
        f'  (lib (name "{SYM_LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{rel_prefix}{SYM_LIB}.kicad_sym")(options "")(descr "MI50 xGMI 230-pin Stage 0 reference symbols"))\n'
        ")\n"
    )
    fp_tbl = (
        "(fp_lib_table\n"
        "  (version 7)\n"
        f'  (lib (name "{FP_LIB}")(type "KiCad")(uri "${{KIPRJMOD}}/{rel_prefix}{FP_LIB}.pretty")(options "")(descr "Audited Amphenol SET023023101011 rev. 6 footprint"))\n'
        ")\n"
    )
    return sym_tbl, fp_tbl


def sch_text(txt: str, x: float, y: float, size: float = 1.5, bold: bool = False, key: str = "") -> str:
    esc = txt.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")
    bstr = " (bold yes)" if bold else ""
    return (
        f'  (text "{esc}" (exclude_from_sim no) (at {x:.2f} {y:.2f} 0)\n'
        f'    (effects (font (size {size:.2f} {size:.2f}){bstr}) (justify left top))\n'
        f'    (uuid "{uid(key or esc + str(x) + str(y))}")\n'
        "  )"
    )


def sch_rect(x1: float, y1: float, x2: float, y2: float, key: str, stroke_type: str = "solid") -> str:
    return (
        f'  (rectangle (start {x1:.2f} {y1:.2f}) (end {x2:.2f} {y2:.2f})\n'
        f'    (stroke (width 0.25) (type {stroke_type})) (fill (type none)) (uuid "{uid(key)}")\n'
        "  )"
    )


def place_unit_with_labels(
    proj_name: str,
    inst_path: str,
    ref: str,
    gpu_prefix: str,
    unit_idx: int,
    cx: float,
    cy: float,
    rows: list[dict[str, str]],
) -> list[str]:
    units = partition_units(rows)
    title, ls, rs = units[unit_idx]
    hw, hh, placed = unit_pin_positions(unit_idx, ls, rs)
    out = []
    # Banner above unit
    out.append(sch_text(f"{ref} Unit {chr(64 + unit_idx)}: {title}", cx - hw - 12.7, cy - hh - 7.62, 1.4, True, f"{inst_path}_{ref}_u{unit_idx}_hdr"))
    # Symbol instance (KiCad schematic +Y is DOWN, whereas symbol definition +Y is UP!)
    sym_uuid = uid(f"{inst_path}_{ref}_u{unit_idx}_sym")
    out.extend([
        f'  (symbol (lib_id "{SYM_LIB}:{SYM_6U}") (at {cx:.2f} {cy:.2f} 0) (unit {unit_idx})',
        '    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)',
        f'    (uuid "{sym_uuid}")',
        f'    (property "Reference" "{ref}" (at {cx:.2f} {cy - hh - 2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Value" "SET023023101011" (at {cx:.2f} {cy + hh + 2.54:.2f} 0) (effects (font (size 1.27 1.27))))',
        f'    (property "Footprint" "{FP_LIB}:{FP_NAME}" (at {cx:.2f} {cy:.2f} 0) (effects (font (size 1.016 1.016)) hide))',
        f'    (property "Datasheet" "{DATASHEET_URL}" (at {cx:.2f} {cy:.2f} 0) (effects (font (size 1.016 1.016)) hide))',
    ])
    for r, _, _, _ in placed:
        p = int(r["pin"])
        out.append(f'    (pin "{p}" (uuid "{uid(f"{inst_path}_{ref}_u{unit_idx}_p{p}")}"))')
    out.extend([
        "    (instances",
        f'      (project "{proj_name}"',
        f'        (path "{inst_path}" (reference "{ref}") (unit {unit_idx}))',
        "      )",
        "    )",
        "  )",
    ])
    # Add short wire stubs + net labels on every pin (symbol +Y maps to schematic -Y!)
    stub = 7.62
    for r, px, py, ang in placed:
        p = int(r["pin"])
        sx = round(cx + px, 2)
        sy = round(cy - py, 2)
        ex = round(sx - stub, 2) if ang == 0 else round(sx + stub, 2)
        just = "right" if ang == 0 else "left"
        lbl_ang = 0
        net = "GND" if r["role"] == "GND" else f"{gpu_prefix}_{clean_pin_label(r)}"
        out.append(
            f'  (wire (pts (xy {sx:.2f} {sy:.2f}) (xy {ex:.2f} {sy:.2f})) '
            f'(stroke (width 0) (type default)) (uuid "{uid(f"{inst_path}_{ref}_w_{p}")}"))'
        )
        out.append(
            f'  (label "{net}" (at {ex:.2f} {sy:.2f} {lbl_ang}) '
            f'(effects (font (size 0.95 0.95)) (justify {just} bottom)) '
            f'(uuid "{uid(f"{inst_path}_{ref}_l_{p}")}"))'
        )
    return out


def wrap_sch(
    sheet_uuid: str,
    paper: str,
    title: str,
    c1: str,
    c2: str,
    c3: str,
    body_lines: list[str],
    lib_sym_xml: str = "",
) -> str:
    hdr = [
        "(kicad_sch",
        "  (version 20250114)",
        '  (generator "mi50_kicad_starter")',
        f'  (generator_version "{REV_STR}")',
        f'  (uuid "{sheet_uuid}")',
        f'  (paper "{paper}")',
        "  (title_block",
        f'    (title "{title}")',
        f'    (date "{DATE_STR}")',
        f'    (rev "{REV_STR}")',
        f'    (comment 1 "{c1}")',
        f'    (comment 2 "{c2}")',
        f'    (comment 3 "{c3}")',
        "  )",
        "  (lib_symbols",
    ]
    if lib_sym_xml:
        hdr.append(lib_sym_xml)
    hdr.append("  )")
    hdr.extend(body_lines)
    hdr.append(")")
    return "\n".join(hdr) + "\n"


def make_gpu_sheet(
    proj_name: str,
    root_uuid: str,
    sheet_uuid: str,
    ref: str,
    gpu_prefix: str,
    rows: list[dict[str, str]],
    lib_sym_xml: str,
) -> str:
    """Single A1 sheet holding all 6 units of one MI50 SET023023101011 connector cleanly."""
    inst_path = f"/{root_uuid}/{sheet_uuid}" if sheet_uuid != root_uuid else f"/{root_uuid}"
    body = [
        sch_text(
            f"{gpu_prefix} ({ref}) — MI50 230-Pin xGMI Connector Skeleton (Amphenol SET023023101011, Rev. 6 Audited)\n"
            "ALL 230 CONTACTS LABELLED BY STAGE 0 POWER-OFF CLASS | INTENTIONALLY UNWIRED ACROSS GPUs\n"
            "DO NOT ASSUME LANE ORDER, P/N POLARITY, AC/DC COUPLING, OR U40/U50/U60/Y40 IDENTITIES.",
            20.32, 15.24, 2.0, True, f"{inst_path}_banner"
        )
    ]
    # Place 6 units in a clean 3x2 grid on A1 (841 x 594 mm) with generous label clearance
    placements = [
        (1, 139.70, 127.00),   # Unit A: Sideband k=1..12
        (2, 419.10, 177.80),   # Unit B: Front Long L1..L21
        (3, 698.50, 139.70),   # Unit C: Front Short S1..S13
        (6, 139.70, 381.00),   # Unit F: Main Array GND (70)
        (4, 419.10, 419.10),   # Unit D: Back Long L1..L21
        (5, 698.50, 381.00),   # Unit E: Back Short S1..S13
    ]
    for u_idx, cx, cy in placements:
        body.extend(place_unit_with_labels(proj_name, inst_path, ref, gpu_prefix, u_idx, cx, cy, rows))
    return wrap_sch(
        sheet_uuid,
        "A1",
        f"MI50 xGMI {gpu_prefix} ({ref}) - 230-Pin Reference Skeleton",
        "License: CERN-OHL-W-2.0 | Stage 0 Power-Off Map (gch762/mi50-xgmi-bridge-research)",
        "Footprint: Amphenol SET023023101011 Rev. 6 (0.65mm, 75+40, 1.60mm card)",
        "WARNING: Unwired reference skeleton - lane order, coupling & sideband UNVERIFIED",
        body,
        lib_sym_xml,
    )


def sheet_block(proj_name: str, root_uuid: str, s_uuid: str, name: str, fname: str, x: float, y: float, w: float, h: float, page_num: str) -> str:
    return (
        f'  (sheet (at {x:.2f} {y:.2f}) (size {w:.2f} {h:.2f})\n'
        '    (exclude_from_sim no) (in_bom yes) (on_board yes) (dnp no)\n'
        '    (stroke (width 0.25) (type solid)) (fill (color 0 0 0 0.0000))\n'
        f'    (uuid "{s_uuid}")\n'
        f'    (property "Sheetname" "{name}" (at {x:.2f} {y - 1.27:.2f} 0) (effects (font (size 1.524 1.524) (bold yes)) (justify left bottom)))\n'
        f'    (property "Sheetfile" "{fname}" (at {x:.2f} {y + h + 1.27:.2f} 0) (effects (font (size 1.27 1.27)) (justify left top)))\n'
        '    (instances\n'
        f'      (project "{proj_name}"\n'
        f'        (path "/{root_uuid}" (page "{page_num}"))\n'
        '      )\n'
        '    )\n'
        '  )'
    )


def build_projects(rows: list[dict[str, str]]) -> dict[str, list[Path]]:
    lib_sym_xml = build_symbol_block_6u(rows, f"{SYM_LIB}:{SYM_6U}")
    created: dict[str, list[Path]] = {}

    # --- 1. Single MI50 Connector Starter (1-MI50) ---
    d1 = KICAD_DIR / "1-MI50"
    d1.mkdir(parents=True, exist_ok=True)
    p1 = "MI50_Connector_Starter"
    r1_uuid = uid("proj_1_root")
    s1_uuid = uid("proj_1_gpu0")
    sym_t, fp_t = make_lib_tables("../")
    (d1 / "sym-lib-table").write_text(sym_t, encoding="utf-8")
    (d1 / "fp-lib-table").write_text(fp_t, encoding="utf-8")
    (d1 / f"{p1}.kicad_pro").write_text(make_kicad_pro(p1), encoding="utf-8")

    root1_body = [
        sch_text(
            "AMD Instinct MI50 xGMI (230-Pin) — Single-Connector KiCad 9 Starter\n"
            "Connector: Amphenol ICC Slim Cool Edge SET023023101011 (0.65 mm pitch, 75+40 keyed, 1.60 mm card)\n"
            "Audited against C SET02302310101X rev. 6 proposal drawing & official STEP (GitHub Issue #4).",
            20.32, 17.78, 2.0, True, "r1_title"
        ),
        sch_rect(20.32, 43.18, 274.32, 91.44, "r1_box_status", "solid"),
        sch_text(
            "STAGE 0 ELECTRICAL INVENTORY (POWER-OFF MULTIMETER, ONE OWNED MI50 215-0914174):\n"
            "  * 82 GND contacts (41 Front odd + 41 Back even; 12 inside k=1..12 + 70 in main array)\n"
            "  * 136 main-array contacts grouped into 68 candidate pairs (34 Front Class A + 34 Back Class B; split 21 Long + 13 Short)\n"
            "  * 12 sideband / special non-GND contacts in k=1..12 (Classes A', A_iso, C, D, E)\n\n"
            "STILL UNVERIFIED (DO NOT BLIND-FAB A HIGH-SPEED BRIDGE FROM THIS STARTER ALONE):\n"
            "  1) Lane order / swizzle & 68 candidate pairs vs. 64-pair 2x16-lane hypothesis\n"
            "  2) Series AC coupling location (bridge 0201 vs. DC direct) & U40/U50/U60/Y40 roles (U50 NB3N51054 / 0x69 hypothesis)\n"
            "  3) Sideband k=1..12 live voltages & protocol",
            25.40, 48.26, 1.35, False, "r1_status_txt"
        ),
        sheet_block(p1, r1_uuid, s1_uuid, "GPU0_xGMI_230P", "GPU0_xGMI.kicad_sch", 25.40, 106.68, 86.36, 40.64, "2"),
        sch_text(
            "Double-click GPU0_xGMI_230P to open all 6 logical units (A..F) of J1.\n"
            "A single-unit 230P symbol (MI50_xGMI_SET023023101011_SingleUnit) is also included in MI50_xGMI_Reference.kicad_sym.",
            121.92, 114.30, 1.35, False, "r1_hint"
        ),
    ]
    (d1 / f"{p1}.kicad_sch").write_text(
        wrap_sch(
            r1_uuid, "A4", "MI50 xGMI 230-Pin Connector Starter (Overview)",
            "License: CERN-OHL-W-2.0 | Source: gch762/mi50-xgmi-bridge-research",
            "Includes Rev. 6 audited SET023023101011 footprint + 6-unit & 1-unit symbols",
            "Stage 0 Reference Skeleton - verify open blockers before fab",
            root1_body,
        ),
        encoding="utf-8",
    )
    (d1 / "GPU0_xGMI.kicad_sch").write_text(
        make_gpu_sheet(p1, r1_uuid, s1_uuid, "J1", "GPU0", rows, lib_sym_xml),
        encoding="utf-8",
    )
    created["1-MI50"] = [d1 / f"{p1}.kicad_pro", d1 / f"{p1}.kicad_sch", d1 / "GPU0_xGMI.kicad_sch"]

    # --- 2. Dual MI50 Bridge Skeleton (2-MI50) ---
    d2 = KICAD_DIR / "2-MI50"
    d2.mkdir(parents=True, exist_ok=True)
    p2 = "MI50_2GPU_Bridge_Skeleton"
    r2_uuid = uid("proj_2_root")
    s2_g0 = uid("proj_2_gpu0")
    s2_g1 = uid("proj_2_gpu1")
    (d2 / "sym-lib-table").write_text(sym_t, encoding="utf-8")
    (d2 / "fp-lib-table").write_text(fp_t, encoding="utf-8")
    (d2 / f"{p2}.kicad_pro").write_text(make_kicad_pro(p2), encoding="utf-8")

    root2_body = [
        sch_text(
            "AMD Instinct MI50 — Dual-GPU xGMI Bridge Empty Skeleton (UNWIRED)\n"
            "Two SET023023101011 receptacles (J1 = GPU0, J2 = GPU1; 460 total contacts labelled, intentionally UNWIRED).",
            20.32, 17.78, 2.0, True, "r2_title"
        ),
        sheet_block(p2, r2_uuid, s2_g0, "GPU0_xGMI_J1", "GPU0_xGMI.kicad_sch", 25.40, 48.26, 76.20, 45.72, "2"),
        sheet_block(p2, r2_uuid, s2_g1, "GPU1_xGMI_J2", "GPU1_xGMI.kicad_sch", 289.56, 48.26, 76.20, 45.72, "3"),
        sch_rect(121.92, 48.26, 269.24, 93.98, "r2_interconnect_box", "dash"),
        sch_text(
            "INTER-GPU HIGH-SPEED MAPPING — INTENTIONALLY UNWIRED\n\n"
            "Working cross-face hypothesis (UNVERIFIED):\n"
            "  * Both sockets mounted parallel same-orientation (Long left, Short right)\n"
            "  * Inner rows oppose: GPU0 Front (Class A) <-> GPU1 Back (Class B)\n"
            "  * Outer rows oppose: GPU0 Back (Class B) <-> GPU1 Front (Class A)\n\n"
            "BLOCKERS BEFORE WIRING: lane swizzle, 68 vs. 64 pairs, AC coupling (0201 100nF vs. 0R).",
            127.00, 53.34, 1.30, False, "r2_inter_txt"
        ),
        sch_rect(25.40, 114.30, 198.12, 177.80, "r2_sb_box", "dash"),
        sch_text(
            "UNVERIFIED LEFT-SIDE ACTIVE CLUSTER PLACEHOLDER (k = 1..12)\n"
            "Observed on black 102-D24401 (Issue #3) — NOT VERIFIED ON MI50:\n"
            "  * U40 (SOT-23-5): unverified 3.3 V LDO candidate (TLV70033DDCR)\n"
            "  * U50 (TSSOP-24): top unverified clock-gen hypothesis NB3N51054 / 841S104\n"
            "    (from MI100 U5 NB3N5/1054G photo; check Pin 12=475R & I2C 0x69)\n"
            "  * U60 (SC-70-5): confirmed POPULATED, identity completely unknown\n"
            "  * Y40: crystal / oscillator footprint (frequency unverified)\n\n"
            "Do NOT build a passive 25G bridge until U50/U60/k=1..12 are verified!",
            30.48, 119.38, 1.30, False, "r2_sb_txt"
        ),
        sch_rect(213.36, 114.30, 365.76, 177.80, "r2_mech_box", "solid"),
        sch_text(
            "MECHANICAL & HIGH-SPEED FAB TARGETS (STAGE 3/4 PLANNING)\n"
            "  * Factory 2-slot spacing (D244): 40.64 mm center-to-center\n"
            "  * Factory 3-slot spacing (D245): 60.96 mm center-to-center\n"
            "  * Slim water-cooled 1-slot target: 20.32 mm pitch (13.32 mm gap)\n"
            "  * Planned stackup: 6-layer 1.2 mm controlled 85R diff (e.g. JLC06121H-3313)\n"
            "    with VIPPO, inner NFP removal, pad antipads, 10 deg weave mitigation.\n"
            "  * ALWAYS lock card pitch with rigid standoffs before mating rigid bridge.",
            218.44, 119.38, 1.30, False, "r2_mech_txt"
        ),
    ]
    (d2 / f"{p2}.kicad_sch").write_text(
        wrap_sch(
            r2_uuid, "A3", "MI50 Dual-GPU xGMI Bridge Skeleton [UNWIRED / WIP]",
            "License: CERN-OHL-W-2.0 | 460 contacts labelled, intentionally unwired",
            "Verify lane order, AC coupling, and U40/U50/U60/Y40 before routing",
            "Reference: gch762/mi50-xgmi-bridge-research",
            root2_body,
        ),
        encoding="utf-8",
    )
    (d2 / "GPU0_xGMI.kicad_sch").write_text(make_gpu_sheet(p2, r2_uuid, s2_g0, "J1", "GPU0", rows, lib_sym_xml), encoding="utf-8")
    (d2 / "GPU1_xGMI.kicad_sch").write_text(make_gpu_sheet(p2, r2_uuid, s2_g1, "J2", "GPU1", rows, lib_sym_xml), encoding="utf-8")
    created["2-MI50"] = [d2 / f"{p2}.kicad_pro", d2 / f"{p2}.kicad_sch", d2 / "GPU0_xGMI.kicad_sch", d2 / "GPU1_xGMI.kicad_sch"]

    # --- 3. Quad MI50 Hive Ring Skeleton (4-MI50) ---
    d4 = KICAD_DIR / "4-MI50"
    d4.mkdir(parents=True, exist_ok=True)
    p4 = "MI50_4GPU_Ring_Skeleton"
    r4_uuid = uid("proj_4_root")
    s4_uuids = [uid(f"proj_4_gpu{i}") for i in range(4)]
    (d4 / "sym-lib-table").write_text(sym_t, encoding="utf-8")
    (d4 / "fp-lib-table").write_text(fp_t, encoding="utf-8")
    (d4 / f"{p4}.kicad_pro").write_text(make_kicad_pro(p4), encoding="utf-8")

    root4_body = [
        sch_text(
            "AMD Instinct MI50 — 4-GPU xGMI Hive Ring Empty Skeleton (UNWIRED)\n"
            "Four SET023023101011 receptacles (J1..J4 = GPU0..GPU3; 920 contacts labelled, intentionally UNWIRED).",
            20.32, 17.78, 2.0, True, "r4_title"
        ),
        sheet_block(p4, r4_uuid, s4_uuids[0], "GPU0_xGMI_J1", "GPU0_xGMI.kicad_sch", 25.40, 48.26, 68.58, 40.64, "2"),
        sheet_block(p4, r4_uuid, s4_uuids[1], "GPU1_xGMI_J2", "GPU1_xGMI.kicad_sch", 116.84, 48.26, 68.58, 40.64, "3"),
        sheet_block(p4, r4_uuid, s4_uuids[2], "GPU2_xGMI_J3", "GPU2_xGMI.kicad_sch", 208.28, 48.26, 68.58, 40.64, "4"),
        sheet_block(p4, r4_uuid, s4_uuids[3], "GPU3_xGMI_J4", "GPU3_xGMI.kicad_sch", 299.72, 48.26, 68.58, 40.64, "5"),
        sch_rect(25.40, 104.14, 368.30, 185.42, "r4_topo_box", "dash"),
        sch_text(
            "4-GPU HIVE RING PLANNING TOPOLOGY (0 - 1 - 2 - 3 - 0) — INTENTIONALLY UNWIRED\n\n"
            "  * Planned logical ring (each MI50 carries 2 xGMI links: Link 0 + Link 1):\n"
            "      GPU0 <-> GPU1  |  GPU1 <-> GPU2  |  GPU2 <-> GPU3  |  GPU3 <-> GPU0 (wrap-around)\n"
            "  * Why ultra-slim 1-slot (20.32 mm) spacing matters for a 4-card ring:\n"
            "      At 2-slot (40.64 mm) pitch, the GPU0 <-> GPU3 wrap-around trace is 121.92 mm (severe FR-4 loss at 25G).\n"
            "      At 1-slot (20.32 mm) slim water-cooled pitch, the GPU0 <-> GPU3 wrap-around shrinks to 60.96 mm (= factory 3-slot D245 span!).\n"
            "  * Stackup requirement: wrap-around lanes must pass beneath J2/J3 -> requires 6 to 8 layers (inner stripline pairs).\n"
            "  * OPEN BLOCKERS BEFORE ROUTING:\n"
            "      (1) Exact Link 0 vs. Link 1 physical boundary inside the 68 candidate pairs (21 Long + 13 Short)\n"
            "      (2) Lane order, polarity, AC/DC coupling, and per-card clock / sideband fanout (U50/U60/k=1..12).",
            30.48, 109.22, 1.35, False, "r4_topo_txt"
        ),
    ]
    (d4 / f"{p4}.kicad_sch").write_text(
        wrap_sch(
            r4_uuid, "A3", "MI50 4-GPU xGMI Hive Ring Skeleton [UNWIRED / WIP]",
            "License: CERN-OHL-W-2.0 | 920 contacts labelled, intentionally unwired",
            "Verify Link 0/1 split, lane order, coupling & sideband before routing",
            "Reference: gch762/mi50-xgmi-bridge-research",
            root4_body,
        ),
        encoding="utf-8",
    )
    for i in range(4):
        (d4 / f"GPU{i}_xGMI.kicad_sch").write_text(
            make_gpu_sheet(p4, r4_uuid, s4_uuids[i], f"J{i + 1}", f"GPU{i}", rows, lib_sym_xml),
            encoding="utf-8",
        )
    created["4-MI50"] = [d4 / f"{p4}.kicad_pro", d4 / f"{p4}.kicad_sch"] + [d4 / f"GPU{i}_xGMI.kicad_sch" for i in range(4)]
    return created


def verify_sexpr_balanced(path: Path) -> None:
    txt = path.read_text(encoding="utf-8")
    depth = 0
    in_str = False
    esc = False
    for ch in txt:
        if esc:
            esc = False
            continue
        if ch == "\\" and in_str:
            esc = True
            continue
        if ch == '"':
            in_str = not in_str
            continue
        if not in_str:
            if ch == "(":
                depth += 1
            elif ch == ")":
                depth -= 1
                assert depth >= 0, f"Negative paren depth in {path}"
    assert depth == 0 and not in_str, f"Unbalanced S-expr in {path}: depth={depth}, in_str={in_str}"


def verify_footprint(fp_path: Path) -> dict[str, object]:
    txt = fp_path.read_text(encoding="utf-8")
    verify_sexpr_balanced(fp_path)
    pads = re.findall(r'\(pad "(\d+)" smd roundrect \(at ([-0-9.]+) ([-0-9.]+)\) \(size ([0-9.]+) ([0-9.]+)\)', txt)
    assert len(pads) == 230, f"Expected 230 signal pads, got {len(pads)}"
    pmap = {int(n): (float(x), float(y), float(w), float(h)) for n, x, y, w, h in pads}
    assert sorted(pmap.keys()) == list(range(1, 231))
    # Verify exact Rev. 6 anchor coordinates
    assert pmap[1] == (49.900, -1.710, 0.400, 1.500), pmap[1]
    assert pmap[2] == (50.225, 1.710, 0.400, 1.500), pmap[2]
    assert pmap[149] == (1.800, -1.710, 0.400, 1.500), pmap[149]
    assert pmap[150] == (2.125, 1.710, 0.400, 1.500), pmap[150]
    assert pmap[151] == (-2.125, -1.710, 0.400, 1.500), pmap[151]
    assert pmap[152] == (-1.800, 1.710, 0.400, 1.500), pmap[152]
    assert pmap[229] == (-27.475, -1.710, 0.400, 1.500), pmap[229]
    assert pmap[230] == (-27.150, 1.710, 0.400, 1.500), pmap[230]
    # Verify key gap and row span
    assert round(pmap[149][0] - pmap[151][0], 4) == 3.925
    assert round(pmap[150][0] - pmap[152][0], 4) == 3.925
    assert round((pmap[2][1] + 0.75) - (pmap[1][1] - 0.75), 4) == 4.920
    # Verify 3 NPTH pegs + 1 right solder tab
    pegs = re.findall(r'\(pad "" np_thru_hole circle \(at ([-0-9.]+) ([-0-9.]+)\) \(size ([0-9.]+) ([0-9.]+)\)', txt)
    assert len(pegs) == 3, f"Expected 3 pegs, got {len(pegs)}"
    assert '(pad "" smd rect (at 55.3500 0.0000) (size 2.700 3.600)' in txt
    return {"signal_pads": 230, "npth_pegs": 3, "holddown_pads": 1, "outer_span_mm": 4.92, "key_gap_mm": 3.925}


def main() -> None:
    rows = load_pinout()
    _ = load_pairs()
    KICAD_DIR.mkdir(parents=True, exist_ok=True)
    FP_DIR.mkdir(parents=True, exist_ok=True)

    fp_path = FP_DIR / f"{FP_NAME}.kicad_mod"
    fp_path.write_text(build_footprint(), encoding="utf-8")
    fp_summary = verify_footprint(fp_path)

    sym_path = KICAD_DIR / f"{SYM_LIB}.kicad_sym"
    sym_path.write_text(build_symbol_library(rows), encoding="utf-8")
    verify_sexpr_balanced(sym_path)

    sym_t, fp_t = make_lib_tables("")
    (KICAD_DIR / "sym-lib-table").write_text(sym_t, encoding="utf-8")
    (KICAD_DIR / "fp-lib-table").write_text(fp_t, encoding="utf-8")

    created = build_projects(rows)
    for files in created.values():
        for f in files:
            if f.suffix in (".kicad_sch", ".kicad_sym", ".kicad_mod"):
                verify_sexpr_balanced(f)
            elif f.suffix == ".kicad_pro":
                json.loads(f.read_text(encoding="utf-8"))

    print("OK build_kicad_starter:", json.dumps({"footprint": fp_summary, "projects": list(created.keys())}))


if __name__ == "__main__":
    main()

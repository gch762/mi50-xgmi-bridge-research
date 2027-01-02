#!/usr/bin/env python3
"""Generate offline Excel workbook, vector reference PDFs (Print & Dark editions),
preview PNGs for README/Pages, and the packaged GitHub Release ZIP + SHA256SUMS.txt
for MI50 xGMI v0.1.0-reference.
"""

from __future__ import annotations

import csv
import hashlib
import os
import shutil
import zipfile
from pathlib import Path

import openpyxl
import pymupdf
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from reportlab.lib import colors
from reportlab.lib.pagesizes import A3, A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from build_kicad_starter import clean_pin_label, load_pairs, load_pinout, pad_coords_rev6, partition_units

REPO = Path(__file__).resolve().parent.parent
WORKBOOK_DIR = REPO / "workbook"
IMG_DIR = REPO / "docs" / "images"
RELEASE_DIR = Path(os.environ.get("MI50_RELEASE_DIR", str(REPO.parent / "mi50-xgmi-release-v0.1.0")))
REV_TAG = "v0.1.0-reference"
DATE_STR = "2027-01-02"


# ---------------------------------------------------------------------------
# 1. Offline Excel Workbook
# ---------------------------------------------------------------------------
def build_workbook(rows: list[dict[str, str]], pairs: list[dict[str, str]]) -> Path:
    WORKBOOK_DIR.mkdir(parents=True, exist_ok=True)
    out = WORKBOOK_DIR / "MI50-xGMI-230P-Reference.xlsx"
    wb = openpyxl.Workbook()

    thin = Side(style="thin", color="D0D7DE")
    border = Border(left=thin, right=thin, top=thin, bottom=thin)
    hdr_fill = PatternFill("solid", fgColor="1F2937")
    hdr_font = Font(name="Calibri", size=10, bold=True, color="FFFFFF")
    title_font = Font(name="Calibri", size=14, bold=True, color="0F172A")
    sub_font = Font(name="Calibri", size=10, italic=True, color="475569")
    body_font = Font(name="Calibri", size=10, color="111827")
    bold_font = Font(name="Calibri", size=10, bold=True, color="111827")

    class_fills = {
        "GND": PatternFill("solid", fgColor="F1F5F9"),
        "A": PatternFill("solid", fgColor="DBEAFE"),
        "B": PatternFill("solid", fgColor="DCFCE7"),
        "A_prime": PatternFill("solid", fgColor="FEF3C7"),
        "A_iso": PatternFill("solid", fgColor="FFEDD5"),
        "C": PatternFill("solid", fgColor="FCE7F3"),
        "D": PatternFill("solid", fgColor="FEE2E2"),
        "E": PatternFill("solid", fgColor="EDE9FE"),
    }

    def style_table(ws, header_row: int, widths: list[int]) -> None:
        ws.freeze_panes = f"A{header_row + 1}"
        ws.auto_filter.ref = f"A{header_row}:{get_column_letter(len(widths))}{ws.max_row}"
        for idx, w in enumerate(widths, 1):
            ws.column_dimensions[get_column_letter(idx)].width = w
        for cell in ws[header_row]:
            cell.fill = hdr_fill
            cell.font = hdr_font
            cell.alignment = Alignment(horizontal="center", vertical="center", wrap_text=True)
            cell.border = border
        ws.row_dimensions[header_row].height = 24

    # Sheet 1: Overview
    ws0 = wb.active
    ws0.title = "Overview"
    ws0["A1"] = f"AMD Instinct MI50 xGMI (230-Pin) Reference Workbook — {REV_TAG}"
    ws0["A1"].font = title_font
    ws0["A2"] = f"Generated {DATE_STR} from gch762/mi50-xgmi-bridge-research | Docs/Data: CC-BY-SA-4.0 | KiCad: CERN-OHL-W-2.0"
    ws0["A2"].font = sub_font

    overview_rows = [
        ("Target GPU", "AMD Instinct MI50 (Vega 20, gfx906, 215-0914174, PCB 109-D16387-10_02). MI60 is UNVERIFIED."),
        ("Reference Factory Bridges", "102-D24403 (blue, Radeon Pro VII) & 102-D24401 (black, MI50/MI60), MODEL D244."),
        ("Audited Receptacle", "Amphenol ICC Slim Cool Edge SET023023101011 — 0.65 mm pitch, 75+40 keyed, 230P SMT, 1.60 mm card (Issue #4 Rev. 6)."),
        ("Incompatible Parts (DO NOT BUY)", "0.60 mm SFF-TA-1002, common 0.60 mm OCP/EDSFF, and NVIDIA 0.60 mm 124-pin NVLink connectors."),
        ("Stage 0 Pin Inventory", "230 total = 82 GND (41 Front + 41 Back) + 136 Main Array (68 candidate pairs: 34 Class A + 34 Class B) + 12 Sideband (k=1..12)."),
        ("Open Blocker #1", "Lane order / swizzle, P/N polarity, and 68 candidate pairs (21+13) vs. 64-pair 2x16-lane hypothesis."),
        ("Open Blocker #2", "AC coupling location (bridge 0201 series caps vs. DC direct) — no series caps seen on MI50 card."),
        ("Open Blocker #3", "U40 (SOT-23-5), U50 (TSSOP-24, top unverified hypothesis NB3N51054 / 0x69), U60 (SC-70-5 populated, unknown), Y40."),
        ("Open Blocker #4", "Factory D244 receptacle center pitch & PCB outline caliper confirmation."),
    ]
    ws0.append([])
    ws0.append(["Item", "Verified Status / Open Scope"])
    for k, v in overview_rows:
        ws0.append([k, v])
    style_table(ws0, 4, [30, 105])
    for r in range(5, ws0.max_row + 1):
        ws0.cell(r, 1).font = bold_font
        ws0.cell(r, 2).font = body_font
        ws0.cell(r, 1).border = border
        ws0.cell(r, 2).border = border
        ws0.cell(r, 2).alignment = Alignment(wrap_text=True, vertical="top")

    # Sheet 2: Pinout_230
    ws1 = wb.create_sheet("Pinout_230")
    cols1 = ["pin", "side", "segment", "group", "pos_axis", "pos_index", "class", "role",
             "kicad_pin_name", "diode_fwd_V", "diode_rev_V", "R_to_GND", "R_intra_pair", "status", "notes"]
    ws1.append(cols1)
    for row in rows:
        vals = [
            int(row["pin"]), row["side"], row["segment"], row["group"], row["pos_axis"], int(row["pos_index"]),
            row["class"], row["role"], clean_pin_label(row), row["diode_fwd_V"], row["diode_rev_V"],
            row["R_to_GND"], row["R_intra_pair"], row["status"], row["notes"],
        ]
        ws1.append(vals)
        fill = class_fills.get(row["class"])
        for c in range(1, len(cols1) + 1):
            cell = ws1.cell(ws1.max_row, c)
            cell.font = body_font
            cell.border = border
            if fill:
                cell.fill = fill
    style_table(ws1, 1, [7, 8, 9, 12, 8, 9, 10, 9, 26, 13, 13, 22, 22, 22, 34])

    # Sheet 3: Candidate_Pairs_68
    ws2 = wb.create_sheet("Candidate_Pairs_68")
    cols2 = list(pairs[0].keys())
    ws2.append(cols2)
    for pr in pairs:
        ws2.append([int(pr[c]) if c in ("pin_p_sigA", "pin_n_sigB", "pin_span") else pr[c] for c in cols2])
        fill = class_fills["A"] if pr["row"] == "A" else class_fills["B"]
        for c in range(1, len(cols2) + 1):
            cell = ws2.cell(ws2.max_row, c)
            cell.font = body_font
            cell.border = border
            cell.fill = fill
    style_table(ws2, 1, [8, 9, 8, 6, 8, 11, 11, 9, 13, 13, 13, 13, 22, 22, 26])

    # Sheet 4: Sideband_k1_12
    ws3 = wb.create_sheet("Sideband_k1_12")
    cols3 = ["k", "pin", "side", "class", "role", "kicad_pin_name", "diode_fwd_V", "diode_rev_V", "R_to_GND", "R_intra_pair", "notes"]
    ws3.append(cols3)
    for row in [r for r in rows if int(r["pin"]) <= 24]:
        ws3.append([
            int(row["pos_index"]), int(row["pin"]), row["side"], row["class"], row["role"],
            clean_pin_label(row), row["diode_fwd_V"], row["diode_rev_V"], row["R_to_GND"], row["R_intra_pair"], row["notes"],
        ])
        fill = class_fills.get(row["class"])
        for c in range(1, len(cols3) + 1):
            cell = ws3.cell(ws3.max_row, c)
            cell.font = body_font
            cell.border = border
            if fill:
                cell.fill = fill
    style_table(ws3, 1, [5, 7, 8, 10, 10, 26, 12, 12, 22, 16, 36])

    # Sheet 5: SET023023101011_Rev6
    ws4 = wb.create_sheet("SET023023101011_Rev6")
    cols4 = ["feature", "pin_or_id", "side", "x_mm", "y_mm", "width_or_dia_mm", "height_mm", "layer_type", "rev6_note"]
    ws4.append(cols4)
    for row in rows:
        p = int(row["pin"])
        x, y = pad_coords_rev6(p)
        ws4.append(["Signal Pad", p, row["side"], x, y, 0.400, 1.500, "SMD F.Cu", "Rev.6 0.40x1.50 mm, 4.92 mm outer span"])
    for fid, x, y, dia, note in [
        ("PEG_CENTER_A", 0.000, 0.000, 1.250, "Datum A round NPTH (+/-0.025 mm)"),
        ("PEG_LEFT", -34.050, 0.000, 2.150, "Left round NPTH (0.10 | A)"),
        ("PEG_RIGHT", 52.500, 1.000, 1.350, "Right round NPTH (0.10 | A, +1.00 mm toward even row)"),
    ]:
        ws4.append(["Locating Peg", fid, "NPTH", x, y, dia, dia, "NPTH Drill", note])
    ws4.append(["Solder Tab", "MP_RIGHT", "Top", 55.350, 0.000, 2.700, 3.600, "SMD F.Cu", "Right mechanical hold-down pad X=54.00..56.70 mm"])
    for r in range(2, ws4.max_row + 1):
        for c in range(1, len(cols4) + 1):
            ws4.cell(r, c).font = body_font
            ws4.cell(r, c).border = border
    style_table(ws4, 1, [14, 14, 8, 11, 11, 16, 11, 12, 46])

    wb.save(out)
    return out


# ---------------------------------------------------------------------------
# 2. Vector Reference PDFs (Print & Dark editions + Audited Footprint Sheet)
# ---------------------------------------------------------------------------
THEMES = {
    "print": {
        "bg": colors.HexColor("#FFFFFF"),
        "panel": colors.HexColor("#F8FAFC"),
        "fg": colors.HexColor("#0F172A"),
        "muted": colors.HexColor("#475569"),
        "border": colors.HexColor("#CBD5E1"),
        "accent": colors.HexColor("#0369A1"),
        "warn_bg": colors.HexColor("#FFF7ED"),
        "warn_fg": colors.HexColor("#9A3412"),
        "pad_odd": colors.HexColor("#2563EB"),
        "pad_even": colors.HexColor("#16A34A"),
        "pad_tab": colors.HexColor("#D97706"),
        "peg": colors.HexColor("#DC2626"),
        "sym_fill": colors.HexColor("#FEFCE8"),
        "sym_stroke": colors.HexColor("#991B1B"),
        "wire": colors.HexColor("#15803D"),
        "cls": {
            "GND": colors.HexColor("#64748B"),
            "A": colors.HexColor("#1D4ED8"),
            "B": colors.HexColor("#15803D"),
            "A_prime": colors.HexColor("#B45309"),
            "A_iso": colors.HexColor("#C2410C"),
            "C": colors.HexColor("#BE185D"),
            "D": colors.HexColor("#DC2626"),
            "E": colors.HexColor("#7E22CE"),
        },
    },
    "dark": {
        "bg": colors.HexColor("#1E1E2E"),
        "panel": colors.HexColor("#181825"),
        "fg": colors.HexColor("#CDD6F4"),
        "muted": colors.HexColor("#A6ADC8"),
        "border": colors.HexColor("#45475A"),
        "accent": colors.HexColor("#89B4FA"),
        "warn_bg": colors.HexColor("#2C2119"),
        "warn_fg": colors.HexColor("#FAB387"),
        "pad_odd": colors.HexColor("#89B4FA"),
        "pad_even": colors.HexColor("#A6E3A1"),
        "pad_tab": colors.HexColor("#F9E2AF"),
        "peg": colors.HexColor("#F38BA8"),
        "sym_fill": colors.HexColor("#313244"),
        "sym_stroke": colors.HexColor("#F38BA8"),
        "wire": colors.HexColor("#A6E3A1"),
        "cls": {
            "GND": colors.HexColor("#9399B2"),
            "A": colors.HexColor("#89B4FA"),
            "B": colors.HexColor("#A6E3A1"),
            "A_prime": colors.HexColor("#F9E2AF"),
            "A_iso": colors.HexColor("#FAB387"),
            "C": colors.HexColor("#F5C2E7"),
            "D": colors.HexColor("#F38BA8"),
            "E": colors.HexColor("#CBA6F7"),
        },
    },
}


def draw_frame(c: canvas.Canvas, w: float, h: float, th: dict, title: str, subtitle: str, page_str: str) -> None:
    c.setFillColor(th["bg"])
    c.rect(0, 0, w, h, stroke=0, fill=1)
    m = 10 * mm
    c.setStrokeColor(th["border"])
    c.setLineWidth(0.9)
    c.rect(m, m, w - 2 * m, h - 2 * m, stroke=1, fill=0)
    # Header bar
    c.setFillColor(th["panel"])
    c.rect(m, h - m - 16 * mm, w - 2 * m, 16 * mm, stroke=1, fill=1)
    c.setFillColor(th["fg"])
    c.setFont("Helvetica-Bold", 12)
    c.drawString(m + 4 * mm, h - m - 7 * mm, title)
    c.setFillColor(th["muted"])
    c.setFont("Helvetica", 8.2)
    c.drawString(m + 4 * mm, h - m - 13 * mm, subtitle)
    c.drawRightString(w - m - 4 * mm, h - m - 7 * mm, f"{REV_TAG}  |  {DATE_STR}")
    c.drawRightString(w - m - 4 * mm, h - m - 13 * mm, page_str)
    # Footer
    c.setFont("Helvetica", 7.2)
    c.drawString(m + 3 * mm, m + 2.5 * mm, "gch762/mi50-xgmi-bridge-research  |  CERN-OHL-W-2.0 (KiCad) & CC-BY-SA-4.0 (Dataset)  |  STAGE 0 REFERENCE — DO NOT BLIND-FAB")


def draw_footprint_diagram(c: canvas.Canvas, x0: float, y0: float, box_w: float, box_h: float, th: dict) -> None:
    """Draw exact scaled Rev. 6 footprint + zoomed notch/right-end callouts."""
    # Full overview scaled across top half of box
    c.setFillColor(th["panel"])
    c.setStrokeColor(th["border"])
    c.rect(x0, y0, box_w, box_h, stroke=1, fill=1)

    # Full-width scale: X in [-40, +59] -> 99 mm span
    span_x = 102.0
    scale = (box_w - 20 * mm) / span_x
    ox = x0 + 10 * mm + 40.0 * scale
    oy = y0 + box_h * 0.67

    def tx(xm: float) -> float:
        return ox + xm * scale

    def ty(ym: float) -> float:
        # PCB +Y is down, PDF +Y is up
        return oy - ym * scale

    # Centerline & datum cross
    c.setStrokeColor(th["muted"])
    c.setLineWidth(0.4)
    c.setDash(3, 2)
    c.line(tx(-39), ty(0), tx(58), ty(0))
    c.line(tx(0), ty(-6.5), tx(0), ty(6.5))
    c.setDash()

    # Body outline (7.00 mm wide)
    c.setStrokeColor(th["fg"])
    c.setLineWidth(0.8)
    c.rect(tx(-37.53), ty(3.50), 93.80 * scale, 7.00 * scale, stroke=1, fill=0)

    # 230 signal pads
    for p in range(1, 231):
        px, py = pad_coords_rev6(p)
        c.setFillColor(th["pad_odd"] if p % 2 == 1 else th["pad_even"])
        c.rect(tx(px - 0.20), ty(py + 0.75), 0.40 * scale, 1.50 * scale, stroke=0, fill=1)

    # Right hold-down solder pad
    c.setFillColor(th["pad_tab"])
    c.rect(tx(54.00), ty(1.80), 2.70 * scale, 3.60 * scale, stroke=0, fill=1)

    # 3 NPTH locating pegs
    c.setStrokeColor(th["peg"])
    c.setLineWidth(1.0)
    for px, py, dia in [(0.0, 0.0, 1.25), (-34.05, 0.0, 2.15), (52.50, 1.00, 1.35)]:
        c.circle(tx(px), ty(py), (dia / 2.0) * scale, stroke=1, fill=0)

    # Dimension annotations
    c.setFillColor(th["fg"])
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(x0 + 4 * mm, y0 + box_h - 6.5 * mm, "FULL TOP-VIEW PCB FOOTPRINT (Amphenol SET023023101011, Rev. 6 Audited — Origin = Center Datum A)")
    c.setFont("Helvetica", 7.5)
    c.drawCentredString(tx(-17.0), ty(-6.2), "Left Peg Ø2.15 @ X=-34.05, Y=0")
    c.drawCentredString(tx(0.0), ty(-8.8), "Datum A Ø1.25 (0, 0) | Key Gap = 3.925 mm")
    c.drawCentredString(tx(26.0), ty(-6.2), "Long Bank: 75 pins/row (Pins 1..150, 0.65 mm pitch, 0.325 mm stagger)")
    c.drawCentredString(tx(-14.8), ty(6.2), "Short Bank: 40 pins/row (Pins 151..230)")
    c.drawRightString(tx(58.0), ty(7.2), "Right Peg Ø1.35 @ (52.50, +1.00)  |  Hold-Down Tab 2.70×3.60 mm @ X=54.00..56.70")

    # Pin anchor labels
    c.setFont("Helvetica-Bold", 6.8)
    for lbl, px, py_off in [
        ("229", -27.475, -4.4), ("151", -2.125, -4.4), ("149", 1.800, -4.4), ("1", 49.900, -4.4),
        ("230", -27.150, 4.9), ("152", -1.800, 4.9), ("150", 2.125, 4.9), ("2", 50.225, 4.9),
    ]:
        c.setFillColor(th["pad_odd"] if int(lbl) % 2 == 1 else th["pad_even"])
        c.drawCentredString(tx(px), ty(py_off), lbl)

    # Bottom half: two zoomed engineering callouts (Key Notch + Right Peg/Tab)
    zy = y0 + 5 * mm
    zh = box_h * 0.40
    zw = (box_w - 12 * mm) / 2.0
    for idx, (ztitle, x_min, x_max) in enumerate([
        ("ZOOM A: Key Notch Stagger (X = -6.0 .. +6.0 mm)", -6.0, 6.0),
        ("ZOOM B: Pin 1/2 End, Right Peg & Solder Tab (X = +46.0 .. +58.0 mm)", 46.0, 58.0),
    ]):
        zx = x0 + 4 * mm + idx * (zw + 4 * mm)
        c.setFillColor(th["bg"])
        c.setStrokeColor(th["border"])
        c.setLineWidth(0.7)
        c.rect(zx, zy, zw, zh, stroke=1, fill=1)
        c.setFillColor(th["fg"])
        c.setFont("Helvetica-Bold", 8.0)
        c.drawString(zx + 3 * mm, zy + zh - 5 * mm, ztitle)

        zsc = min((zw - 14 * mm) / (x_max - x_min), (zh - 20 * mm) / 6.8)
        span_px = (x_max - x_min) * zsc
        zox = zx + (zw - span_px) / 2.0 - x_min * zsc
        zoy = zy + 6.5 * mm + (zh - 13.5 * mm) / 2.0
        # Centerline
        c.setStrokeColor(th["muted"])
        c.setLineWidth(0.4)
        c.setDash(2, 2)
        c.line(zox + x_min * zsc, zoy, zox + x_max * zsc, zoy)
        if x_min <= 0 <= x_max:
            c.line(zox, zoy - 3.1 * zsc, zox, zoy + 3.1 * zsc)
        c.setDash()

        for p in range(1, 231):
            px, py = pad_coords_rev6(p)
            if x_min <= px <= x_max:
                c.setFillColor(th["pad_odd"] if p % 2 == 1 else th["pad_even"])
                c.rect(zox + (px - 0.20) * zsc, zoy - (py + 0.75) * zsc, 0.40 * zsc, 1.50 * zsc, stroke=0, fill=1)
                if p in (1, 2, 3, 4, 147, 148, 149, 150, 151, 152, 153, 154):
                    c.setFont("Helvetica-Bold", 6.2)
                    label_y = zoy - (py + 1.15) * zsc if py > 0 else zoy - (py - 0.95) * zsc
                    c.drawCentredString(zox + px * zsc, label_y, str(p))

        if idx == 0:
            c.setStrokeColor(th["peg"])
            c.setLineWidth(1.1)
            c.circle(zox, zoy, (1.25 / 2.0) * zsc, stroke=1, fill=0)
            c.setFillColor(th["fg"])
            c.setFont("Helvetica", 6.8)
            c.drawString(zx + 3 * mm, zy + 2.5 * mm, "Odd (Top, Y=-1.71): 151@-2.125, 149@+1.800 | Even (Bot, Y=+1.71): 152@-1.800, 150@+2.125 | Outer span 4.92 mm")
        else:
            c.setFillColor(th["pad_tab"])
            c.rect(zox + 54.00 * zsc, zoy - 1.80 * zsc, 2.70 * zsc, 3.60 * zsc, stroke=0, fill=1)
            c.setStrokeColor(th["peg"])
            c.setLineWidth(1.1)
            c.circle(zox + 52.50 * zsc, zoy - 1.00 * zsc, (1.35 / 2.0) * zsc, stroke=1, fill=0)
            c.setFillColor(th["fg"])
            c.setFont("Helvetica", 6.8)
            c.drawString(zx + 3 * mm, zy + 2.5 * mm, "Pin 1 @ +49.90, Pin 2 @ +50.225 | Right Peg Ø1.35 @ (+52.50, +1.00) | Hold-Down 2.70×3.60 @ X=54.00..56.70")


def draw_unit_card(c: canvas.Canvas, x0: float, y0: float, w: float, h: float, title: str,
                   left: list[dict[str, str]], right: list[dict[str, str]], th: dict, pair_gap: bool) -> None:
    c.setFillColor(th["panel"])
    c.setStrokeColor(th["border"])
    c.setLineWidth(0.7)
    c.rect(x0, y0, w, h, stroke=1, fill=1)
    c.setFillColor(th["accent"])
    c.setFont("Helvetica-Bold", 8.5)
    c.drawString(x0 + 3 * mm, y0 + h - 5.2 * mm, title)

    # Central schematic body box
    bx = x0 + w * 0.30
    bw = w * 0.40
    by = y0 + 4 * mm
    bh = h - 12 * mm
    c.setFillColor(th["sym_fill"])
    c.setStrokeColor(th["sym_stroke"])
    c.setLineWidth(0.9)
    c.rect(bx, by, bw, bh, stroke=1, fill=1)

    max_rows = max(len(left), len(right), 1)
    extra_gaps = (max_rows // 2) * 0.35 if pair_gap else 0.0
    step = (bh - 5 * mm) / max(max_rows + extra_gaps, 1.0)
    fsize = max(4.8, min(6.8, step * 0.72))

    def draw_col(items: list[dict[str, str]], is_left: bool) -> None:
        y = by + bh - 3.2 * mm
        for i, r in enumerate(items):
            p = int(r["pin"])
            lbl = clean_pin_label(r)
            col = th["cls"].get(r["class"], th["fg"])
            c.setStrokeColor(th["sym_stroke"])
            c.setLineWidth(0.6)
            if is_left:
                c.line(bx - 5 * mm, y, bx, y)
                c.setStrokeColor(th["wire"])
                c.line(bx - 12 * mm, y, bx - 5 * mm, y)
                c.setFillColor(th["muted"])
                c.setFont("Helvetica", fsize * 0.88)
                c.drawRightString(bx - 1.0 * mm, y + 0.5, str(p))
                c.setFillColor(col)
                c.setFont("Helvetica-Bold", fsize)
                c.drawString(bx + 1.2 * mm, y - fsize * 0.3, lbl)
                c.drawRightString(bx - 13 * mm, y - fsize * 0.3, "GND" if r["role"] == "GND" else f"GPU0_{lbl}")
            else:
                c.line(bx + bw, y, bx + bw + 5 * mm, y)
                c.setStrokeColor(th["wire"])
                c.line(bx + bw + 5 * mm, y, bx + bw + 12 * mm, y)
                c.setFillColor(th["muted"])
                c.setFont("Helvetica", fsize * 0.88)
                c.drawString(bx + bw + 1.0 * mm, y + 0.5, str(p))
                c.setFillColor(col)
                c.setFont("Helvetica-Bold", fsize)
                c.drawRightString(bx + bw - 1.2 * mm, y - fsize * 0.3, lbl)
                c.drawString(bx + bw + 13 * mm, y - fsize * 0.3, "GND" if r["role"] == "GND" else f"GPU0_{lbl}")
            y -= step * (1.35 if (pair_gap and i % 2 == 1) else 1.0)

    draw_col(left, True)
    draw_col(right, False)


def build_1gpu_pdf(rows: list[dict[str, str]], theme_name: str, out_path: Path) -> None:
    th = THEMES[theme_name]
    w, h = landscape(A3)
    c = canvas.Canvas(str(out_path), pagesize=(w, h))
    c.setTitle(f"MI50 xGMI 230-Pin Connector Reference ({theme_name.title()})")
    units = partition_units(rows)

    # Page 1: Cover + Audited Rev. 6 Footprint
    draw_frame(c, w, h, th, "AMD Instinct MI50 xGMI (230-Pin) — Connector Reference & Audited Rev. 6 Footprint",
               "Amphenol ICC Slim Cool Edge SET023023101011 | 0.65 mm pitch | 75+40 keyed | 1.60 mm card | Stage 0 Power-Off Map", "Page 1 / 4")
    # Warning banner
    c.setFillColor(th["warn_bg"])
    c.setStrokeColor(th["warn_fg"])
    c.setLineWidth(0.8)
    c.rect(14 * mm, h - 41 * mm, w - 28 * mm, 12 * mm, stroke=1, fill=1)
    c.setFillColor(th["warn_fg"])
    c.setFont("Helvetica-Bold", 8.8)
    c.drawString(17 * mm, h - 34.5 * mm, "SCOPE & COMPATIBILITY GUARDRAIL: 0.60 mm SFF-TA-1002 / OCP / NVIDIA 124P NVLink connectors DO NOT FIT.")
    c.setFont("Helvetica", 8.0)
    c.drawString(17 * mm, h - 39.0 * mm, "This v0.1.0-reference kit covers Stage 0 power-off classes (82 GND, 68 candidate pairs, 12 sideband) & audited Rev. 6 footprint. Lane order, AC coupling & U40/U50/U60/Y40 remain OPEN.")
    draw_footprint_diagram(c, 14 * mm, 18 * mm, w - 28 * mm, h - 63 * mm, th)
    c.showPage()

    # Page 2: Unit A (Sideband k=1..12) + Unit F (Main Array 70 GND)
    draw_frame(c, w, h, th, "MI50 xGMI J1 — Unit A (Sideband k=1..12) & Unit F (Main-Array GND)",
               "Measured power-off electrical classes only; sideband signal roles (U40/U50/U60/Y40) remain unverified.", "Page 2 / 4")
    hw = (w - 32 * mm) / 2.0
    draw_unit_card(c, 14 * mm, 18 * mm, hw, h - 48 * mm, "Unit A — " + units[1][0], units[1][1], units[1][2], th, False)
    draw_unit_card(c, 18 * mm + hw, 18 * mm, hw, h - 48 * mm, "Unit F — " + units[6][0], units[6][1], units[6][2], th, False)
    c.showPage()

    # Page 3: Front Main Array Class A (Units B & C)
    draw_frame(c, w, h, th, "MI50 xGMI J1 — Front Main Array Class A (34 Candidate Pairs: Long L1–L21 + Short S1–S13)",
               "Odd pins (Front / GPU core side): asymmetric diode drop 0.397–0.402 / 0.854–0.855 V; pair-private ~1.55 kOhm branch. P/N polarity TBD.", "Page 3 / 4")
    draw_unit_card(c, 14 * mm, 18 * mm, hw, h - 48 * mm, "Unit B — " + units[2][0], units[2][1], units[2][2], th, True)
    draw_unit_card(c, 18 * mm + hw, 18 * mm, hw, h - 48 * mm, "Unit C — " + units[3][0], units[3][1], units[3][2], th, True)
    c.showPage()

    # Page 4: Back Main Array Class B (Units D & E)
    draw_frame(c, w, h, th, "MI50 xGMI J1 — Back Main Array Class B (34 Candidate Pairs: Long L1–L21 + Short S1–S13)",
               "Even pins (Back / rear side): symmetric diode drop 0.271–0.277 / 0.277–0.279 V; ~2.07 kOhm to GND common network. P/N polarity TBD.", "Page 4 / 4")
    draw_unit_card(c, 14 * mm, 18 * mm, hw, h - 48 * mm, "Unit D — " + units[4][0], units[4][1], units[4][2], th, True)
    draw_unit_card(c, 18 * mm + hw, 18 * mm, hw, h - 48 * mm, "Unit E — " + units[5][0], units[5][1], units[5][2], th, True)
    c.showPage()
    c.save()


def build_footprint_only_pdf(out_path: Path) -> None:
    th = THEMES["print"]
    w, h = landscape(A3)
    c = canvas.Canvas(str(out_path), pagesize=(w, h))
    c.setTitle("Amphenol SET023023101011 Rev. 6 Audited PCB Footprint Sheet")
    draw_frame(c, w, h, th, "Amphenol ICC Slim Cool Edge SET023023101011 — Audited Rev. 6 PCB Footprint Reference",
               "Derived from C SET02302310101X rev. 6 Sheet 2 & official AP214 STEP (GitHub Issue #4, credit @CELIANVF). Check post-rev.6 drawing before fab.", "Page 1 / 1")
    draw_footprint_diagram(c, 14 * mm, 52 * mm, w - 28 * mm, h - 82 * mm, th)
    # Audit summary table along bottom
    c.setFillColor(th["panel"])
    c.setStrokeColor(th["border"])
    c.rect(14 * mm, 16 * mm, w - 28 * mm, 32 * mm, stroke=1, fill=1)
    c.setFillColor(th["fg"])
    c.setFont("Helvetica-Bold", 8.8)
    c.drawString(18 * mm, 42.5 * mm, "KEY REV. 6 FOOTPRINT VERIFICATION CHECKLIST (ALL VALUES IN mm, ORIGIN = DATUM A CENTER PEG)")
    c.setFont("Helvetica", 7.8)
    specs = [
        "• Signal pads: 230 × (0.40 ± 0.05) × (1.50 ± 0.05) mm | Pitch: 0.65 mm TYP | Front/Back stagger: 0.325 mm | Outer span: 4.92 mm (Row centers Y = ±1.710 mm, 3.42 mm C-to-C)",
        "• Keying gap (same face): 2.125 + 1.800 = 3.925 mm | Long bank (Pins 1–150): Odd X = +1.800..+49.900, Even X = +2.125..+50.225 | Short bank (151–230): Odd X = -27.475..-2.125, Even X = -27.150..-1.800",
        "• Locating pegs (all round NPTH): Center Datum A Ø1.25 ± 0.025 @ (0, 0) | Left Ø2.15 ± 0.05 @ (-34.05, 0) | Right Ø1.35 ± 0.05 @ (+52.50, +1.00) | Right solder tab: 2.70 × 3.60 mm @ X = +54.00..+56.70",
        "• Housing ref: 92.80 mm nominal (93.80 mm ref) × 7.00 mm body/ear width | Card slot end walls: Left 28.70 / Right 51.45 mm | Mating card thickness: 1.60 mm (Detail A 3.74 mm is hex guide pin ref, NOT ear width)",
    ]
    for i, line in enumerate(specs):
        c.drawString(18 * mm, 36.5 * mm - i * 5.2 * mm, line)
    c.showPage()
    c.save()


def build_multigpu_pdf(num_gpus: int, out_path: Path) -> None:
    th = THEMES["print"]
    w, h = landscape(A3)
    c = canvas.Canvas(str(out_path), pagesize=(w, h))
    title = (
        "MI50 Dual-GPU xGMI Bridge Skeleton (2-MI50) — INTENTIONALLY UNWIRED"
        if num_gpus == 2
        else "MI50 4-GPU xGMI Hive Ring Skeleton (4-MI50) — INTENTIONALLY UNWIRED"
    )
    c.setTitle(title)
    draw_frame(c, w, h, th, title,
               f"{num_gpus}× Amphenol SET023023101011 ({num_gpus * 230} labelled contacts) | Stage 0 Planning Skeleton | Verify blockers before routing",
               "Page 1 / 1")

    # Draw GPU blocks across upper half
    gap = 10 * mm
    total_w = w - 28 * mm
    bw = (total_w - (num_gpus - 1) * gap) / num_gpus
    bh = 74 * mm
    by = h - 106 * mm
    for i in range(num_gpus):
        bx = 14 * mm + i * (bw + gap)
        c.setFillColor(th["panel"])
        c.setStrokeColor(th["accent"])
        c.setLineWidth(1.2)
        c.rect(bx, by, bw, bh, stroke=1, fill=1)
        c.setFillColor(th["accent"])
        c.setFont("Helvetica-Bold", 11)
        c.drawString(bx + 4 * mm, by + bh - 8 * mm, f"GPU{i} — J{i + 1} (SET023023101011)")
        c.setFillColor(th["fg"])
        c.setFont("Helvetica", 8.2)
        lines = [
            "230 contacts (all labelled in KiCad):",
            "• Unit A: Sideband k=1..12 (24 pins)",
            "• Unit B/C: Front Class A (34 pairs: 21L + 13S)",
            "• Unit D/E: Back Class B (34 pairs: 21L + 13S)",
            "• Unit F: Main-Array GND (70 pins; 82 total)",
            "",
            "Status: INTENTIONALLY UNWIRED",
            f"Sheet: GPU{i}_xGMI.kicad_sch",
        ]
        for j, ln in enumerate(lines):
            c.drawString(bx + 4 * mm, by + bh - 16 * mm - j * 6.5 * mm, ln)

    # Topology & engineering notes box in lower half
    ny = 18 * mm
    nh = by - 26 * mm
    c.setFillColor(th["warn_bg"])
    c.setStrokeColor(th["warn_fg"])
    c.setLineWidth(0.9)
    c.rect(14 * mm, ny, total_w, nh, stroke=1, fill=1)
    c.setFillColor(th["warn_fg"])
    c.setFont("Helvetica-Bold", 10.5)
    if num_gpus == 2:
        c.drawString(18 * mm, ny + nh - 8 * mm, "DUAL-GPU BRIDGE PLANNING NOTES & OPEN BLOCKERS (DO NOT ROUTE/FAB YET)")
        notes = [
            "1. Mechanical orientation: Factory D244/D245 mount both SET023023101011 sockets parallel same-orientation (Long bank left, Short bank right).",
            "   Inner rows naturally oppose GPU0 Front (Class A) <-> GPU1 Back (Class B); outer rows oppose GPU0 Back (Class B) <-> GPU1 Front (Class A).",
            "2. Target connector pitches: Factory 2-slot D244 = 40.64 mm | Factory 3-slot D245 = 60.96 mm | Custom slim water-cooled 1-slot = 20.32 mm (13.32 mm gap).",
            "3. Active left-side cluster beside k=1..12 (Issue #3 black D24401): U40 (SOT-23-5), U50 (TSSOP-24, top hypothesis NB3N51054 / 0x69), U60 (SC-70-5 populated), Y40.",
            "   WARNING: If U50 supplies a required 100 MHz refclk, a passive bridge will NOT train. Verify via Stage 2 single-card sideband probe or factory D244 sample first.",
            "4. Planned Stage 3/4 stackup: 6-layer 1.2 mm controlled 85 Ohm differential (e.g. JLCPCB JLC06121H-3313) with VIPPO, inner NFP removal, antipads, 10 deg weave mitigation.",
            "5. Same-Gerber BOM strategy: Avoid Y-branch 0 Ohm stubs on 25G lanes; vary 0201 inline 100 nF vs 0 Ohm and U50 populated vs DNP via BOM only.",
        ]
    else:
        c.drawString(18 * mm, ny + nh - 8 * mm, "4-GPU HIVE RING (0-1-2-3-0) PLANNING NOTES & OPEN BLOCKERS (DO NOT ROUTE/FAB YET)")
        notes = [
            "1. Logical Ring Topology: Each MI50 carries 2 xGMI links (Link 0 + Link 1) -> GPU0<->GPU1, GPU1<->GPU2, GPU2<->GPU3, and GPU3<->GPU0 (wrap-around).",
            "2. Critical spacing geometry: At standard 2-slot (40.64 mm) spacing, the GPU0<->GPU3 wrap-around trace is 121.92 mm (severe FR-4 insertion loss at 25G).",
            "   At ultra-slim water-cooled 1-slot (20.32 mm) spacing, the GPU0<->GPU3 wrap-around shrinks to 60.96 mm — identical to a factory 3-slot D245 bridge!",
            "3. Layer stackup requirement: Wrap-around pairs must pass beneath J2/J3 -> requires 6 to 8 layers with dedicated inner stripline differential layers and dense GND stitching.",
            "4. Open Blocker #1: Exact physical split between Link 0 and Link 1 inside the 68 candidate pairs (21 Long + 13 Short) is STILL UNVERIFIED.",
            "5. Open Blocker #2: Per-card refclk / sideband topology (U50 4-output NB3N51054 / 841S104 vs. multi-card distribution + U60 identity + k=1..12 protocol).",
            "6. Rigid mechanical fixturing: Always lock all 4 cards at exact 20.32 mm spacing with rigid brass standoffs before mating any multi-card rigid bridge.",
        ]
    c.setFillColor(th["fg"])
    c.setFont("Helvetica", 8.6)
    for idx, ln in enumerate(notes):
        c.drawString(18 * mm, ny + nh - 18 * mm - idx * 8.2 * mm, ln)
    c.showPage()
    c.save()


def render_pdf_page_png(pdf_path: Path, page_idx: int, out_png: Path, dpi: int = 160) -> None:
    doc = pymupdf.open(str(pdf_path))
    page = doc.load_page(page_idx)
    pix = page.get_pixmap(dpi=dpi, alpha=False)
    pix.save(str(out_png))
    doc.close()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(65536), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    rows = load_pinout()
    pairs = load_pairs()
    RELEASE_DIR.mkdir(parents=True, exist_ok=True)

    # 1. Build offline Excel workbook (kept in repo + copied to release staging)
    xlsx_path = build_workbook(rows, pairs)

    # 2. Build 5 crisp vector PDFs into release staging
    pdfs = {
        "MI50-1GPU-Connector-Print.pdf": lambda p: build_1gpu_pdf(rows, "print", p),
        "MI50-1GPU-Connector-Dark.pdf": lambda p: build_1gpu_pdf(rows, "dark", p),
        "MI50-2GPU-Bridge-Skeleton-Print.pdf": lambda p: build_multigpu_pdf(2, p),
        "MI50-4GPU-Ring-Skeleton-Print.pdf": lambda p: build_multigpu_pdf(4, p),
        "MI50-SET023023101011-Footprint-Rev6.pdf": lambda p: build_footprint_only_pdf(p),
    }
    pdf_paths: list[Path] = []
    for fname, fn in pdfs.items():
        out_p = RELEASE_DIR / fname
        fn(out_p)
        pdf_paths.append(out_p)

    # 3. Render crisp preview PNGs into docs/images/ for README & GitHub Pages
    IMG_DIR.mkdir(parents=True, exist_ok=True)
    render_pdf_page_png(RELEASE_DIR / "MI50-SET023023101011-Footprint-Rev6.pdf", 0, IMG_DIR / "mi50-set0230-footprint-rev6.png", dpi=150)
    render_pdf_page_png(RELEASE_DIR / "MI50-1GPU-Connector-Print.pdf", 2, IMG_DIR / "mi50-kicad-starter-preview.png", dpi=150)

    # 4. Copy workbook to release staging & build all-in-one Reference Release ZIP
    rel_xlsx = RELEASE_DIR / xlsx_path.name
    shutil.copy2(xlsx_path, rel_xlsx)

    zip_path = RELEASE_DIR / f"MI50-xGMI-Reference-{REV_TAG}.zip"
    root_prefix = f"MI50-xGMI-Reference-{REV_TAG}"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        # Include entire kicad/ directory
        for p in sorted((REPO / "kicad").rglob("*")):
            if p.is_file():
                zf.write(p, f"{root_prefix}/{p.relative_to(REPO).as_posix()}")
        # Include workbook + public datasets & core reference docs
        for rel in [
            "workbook/MI50-xGMI-230P-Reference.xlsx",
            "pinout_230.csv",
            "docs/pairs.csv",
            "docs/CONNECTOR.md",
            "docs/SIDEBAND.md",
            "docs/NETS.md",
            "docs/HYPOTHESES.md",
            "README.md",
            "README.zh-CN.md",
            "LICENSE",
            "CITATION.cff",
            "CHANGELOG.md",
        ]:
            src = REPO / rel
            if src.is_file():
                zf.write(src, f"{root_prefix}/{rel}")
        # Include all 5 vector PDFs inside pdf/
        for pdf in pdf_paths:
            zf.write(pdf, f"{root_prefix}/pdf/{pdf.name}")

    # 5. Write SHA256SUMS.txt covering every standalone release asset
    release_assets = sorted([zip_path, rel_xlsx, *pdf_paths], key=lambda p: p.name)
    sums_lines = [f"{sha256_file(p)}  {p.name}" for p in release_assets]
    sums_path = RELEASE_DIR / "SHA256SUMS.txt"
    sums_path.write_text("\n".join(sums_lines) + "\n", encoding="utf-8")

    print("OK build_release_assets:")
    for p in release_assets + [sums_path]:
        print(f"  {p.name:44s} {p.stat().st_size:>10,d} B")


if __name__ == "__main__":
    main()

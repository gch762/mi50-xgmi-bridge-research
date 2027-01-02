#!/usr/bin/env python3
"""
MI50-R45-CLAMP-V1.3 x Dual Identical Watercooled AMD Instinct MI50 (2x 80x40x12 mm Blocks)
Photorealistic Full-Size GPU Exterior Gallery (4 Views) + 6-Step Visual Installation SOP Renderer.

Calibrated directly from the user's real hardware & steel-ruler photos:
  - Full MI50 PCB (109-D16387-10_02): 267.0 x 111.15 x 1.60 mm (X[-215, +52], Y[-111.15, 0.0])
  - Dual stacked 8-pin EPS power sockets, R56/1R0/R82/L514 inductors, SPK1030 buzzer, PCIe x16 & xGMI gold fingers
  - Stock copper vapor chamber plate (Z=+5.4..+7.8 mm, Y[-94.0, -11.8]) + milled fin stub (Z=+7.8..+9.3 mm)
  - 2x side-by-side 80.0 x 40.0 x 12.0 mm brushed aluminum waterblocks (X[-68, +12], Y[-93.7, -13.5], Z=+9.3..+21.3)
    + 4 machined stepped aluminum hose barbs per card (X[-86, -68]) — IDENTICAL on both Card 0 & Card 1!
  - Card-to-card pitch P = 24.00 mm (+1.90 mm gap above Card 0 waterblock to Card 1 bare PCB underside,
    +0.80 mm Y-clearance to copper plate, +2.50 mm Y-clearance to aluminum waterblocks).
"""

import math
import sys
import time
from pathlib import Path
import numpy as np
import cadquery as cq
import vtk
from vtk.util import numpy_support
from PIL import Image, ImageDraw, ImageFont

SCRIPT_DIR = Path(__file__).resolve().parent
OUT_ROOT = SCRIPT_DIR.parent
RENDER_DIR = OUT_ROOT / "renders"
RENDER_DIR.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(SCRIPT_DIR))

from clamp_v13_config import (
    FLEX_B_Z, FLEX_Z0_C0, FLEX_Z0_C1, P_CARD_PITCH, TUNE_XS_ALL,
    WEDGE_SCREW_X, WEDGE_SCREW_Z, X_BOLT_L, X_BOLT_R, Y_MID, Y_PIN_CARD_ONLY, Y_PIN_COAX,
    Z_C0, Z_C1, Z_JAW0_OUT, Z_JAW1_OUT, box_bounds, cyl_z,
)
from build_mi50_clamp_v13 import (
    make_01_outer_jaw_beam, make_02_floating_shoe, make_04_dualcard_centercore,
    make_04b_end_datum_spacer, make_05_zif_pa_pb_cradle, make_06_card_pitch_standoff,
    make_ref_fpc_ubend, make_ref_pa_board_42deg,
)
from clamp_v13_xstages import (
    make_04f_wedge_tower_cap, make_08a_flexure_xstage_outer, make_08b_gripper_arm,
    make_09a_inner_wedge_actuator, make_09b_inner_fpc_gripper_slider,
)
from cinema_studio_v13 import (
    cq_solid_to_polydata, make_3d_arrow_actor, make_din912_screw_polydata,
    make_pbr_actor, make_studio_floor_grid, make_studio_hdri_cubemap,
)

FONT_CN_BOLD = Path(r"C:\Windows\Fonts\msyhbd.ttc")
FONT_CN = Path(r"C:\Windows\Fonts\msyh.ttc")
FONT_EN = Path(r"C:\Windows\Fonts\bahnschrift.ttf")
FONT_MONO = Path(r"C:\Windows\Fonts\consolab.ttf")


def load_font(path: Path, size: int):
    for p in (path, FONT_CN, FONT_EN, Path(r"C:\Windows\Fonts\arial.ttf")):
        if p.exists():
            try:
                return ImageFont.truetype(str(p), size)
            except Exception:
                pass
    return ImageFont.load_default()


def flip_c1(wp: cq.Workplane) -> cq.Workplane:
    return wp.rotate((0.0, Y_MID, P_CARD_PITCH / 2.0), (1.0, Y_MID, P_CARD_PITCH / 2.0), 180.0)


def world_to_screen(ren: vtk.vtkRenderer, pt3, width: int, height: int):
    coord = vtk.vtkCoordinate()
    coord.SetCoordinateSystemToWorld()
    coord.SetValue(*pt3)
    dx, dy = coord.GetComputedDisplayValue(ren)
    return int(dx), int(height - dy)


# ==============================================================================
# FULL-SCALE WATERCOOLED MI50 GPU CAD BUILDER (PHOTO-CALIBRATED)
# ==============================================================================
def make_full_mi50_watercooled_parts(z_center: float):
    """
    Returns dict of CadQuery solids for one complete watercooled AMD Instinct MI50 GPU centered at Z = z_center:
      - pcb_black: 267 x 111.15 x 1.60 mm full PCB outline with exact xGMI & PCIe x16 contours
      - gold_fingers: xGMI (top) + PCIe x16 (bottom) + mounting pad brass rings
      - smd_dark: dual 8-pin EPS connectors, SPK1030 buzzer, solid caps, service headers, GPU die interposer
      - smd_grey: R56 2042, 1R0, R82, L514 (R15 2046) inductors & VRM thermal pads
      - copper_vc: stock copper vapor chamber plate (Z +5.4 .. +7.8 mm, Y[-94.0, -11.8])
      - fin_stub: milled aluminum fin-stub base with visible left/right machined fin grooves (Z +7.8 .. +9.3 mm)
      - waterblocks: 2x side-by-side 80.0 x 40.0 x 12.0 mm brushed aluminum waterblocks (Z +9.3 .. +21.3 mm)
      - barbs: 4x machined stepped aluminum hose barb fittings protruding -X (X[-86, -68])
    """
    z0, z1 = z_center - 0.80, z_center + 0.80

    # 1. Full MI50 PCB Outline (267.0 mm long x 111.15 mm tall, Datum A = 0, xGMI top = Y=0)
    # Main rectangular body X[-215, +40], Y[-103.5, -3.8], plus xGMI top zone, MT31 ear, and PCIe x16 edge
    pcb_main = box_bounds(-215.0, 40.0, -103.5, -3.8, z0, z1)
    # Upper xGMI finger bridge zone (X[-50.9, +28.4], Y[-6.8, 0.0]) minus center slot X[-1.6, +1.6]
    xgmi_l = box_bounds(-50.8, -1.5, -6.8, 0.0, z0, z1)
    xgmi_r = box_bounds(1.5, 28.2, -6.8, 0.0, z0, z1)
    # Right I/O edge & MT31/MT8 mounting tab
    io_body = box_bounds(39.8, 50.5, -103.5, -12.0, z0, z1)
    mt_ear = box_bounds(40.0, 52.0, -12.5, -1.5, z0, z1)
    # Bottom PCIe x16 gold-finger tongue (with x1 key notch and left retention tab)
    pcie_long = box_bounds(-76.0, -3.0, -111.15, -103.2, z0, z1)
    pcie_short = box_bounds(0.5, 13.5, -111.15, -103.2, z0, z1)
    pcie_hook = box_bounds(-92.0, -80.0, -110.2, -103.2, z0, z1)

    pcb = (pcb_main.union(xgmi_l).union(xgmi_r).union(io_body).union(mt_ear)
           .union(pcie_long).union(pcie_short).union(pcie_hook))
    # Cut left/right real xGMI clamp tie-bolt cutouts & MT31/MT8/key holes
    pcb = pcb.cut(box_bounds(-58.3, -50.9, -6.8, 1.0, z0 - 1.0, z1 + 1.0))
    pcb = pcb.cut(box_bounds(28.4, 39.8, -6.8, 1.0, z0 - 1.0, z1 + 1.0))
    pcb = pcb.cut(cyl_z(0.0, -2.60, 1.35, z0 - 1.0, z1 + 1.0))
    pcb = pcb.cut(cyl_z(46.2, -6.0, 3.20, z0 - 1.0, z1 + 1.0))
    pcb = pcb.cut(cyl_z(46.2, -10.5, 3.20, z0 - 1.0, z1 + 1.0))

    # 2. Gold Fingers (xGMI top + PCIe x16 bottom + brass pad rings) — fast Compound!
    gold_solids = [
        box_bounds(-50.5, -1.6, -4.0, -0.4, z0 - 0.04, z1 + 0.04).val(),
        box_bounds(1.6, 28.0, -4.0, -0.4, z0 - 0.04, z1 + 0.04).val(),
        box_bounds(-75.2, -3.5, -110.6, -104.2, z0 - 0.04, z1 + 0.04).val(),
        box_bounds(1.0, 13.0, -110.6, -104.2, z0 - 0.04, z1 + 0.04).val(),
        cyl_z(46.2, -6.0, 5.4, z1 - 0.02, z1 + 0.12).cut(cyl_z(46.2, -6.0, 3.2, z1 - 0.2, z1 + 0.3)).val(),
        cyl_z(46.2, -10.5, 5.4, z1 - 0.02, z1 + 0.12).cut(cyl_z(46.2, -10.5, 3.2, z1 - 0.2, z1 + 0.3)).val(),
        cyl_z(-165.0, -12.0, 5.6, z1 - 0.02, z1 + 0.12).cut(cyl_z(-165.0, -12.0, 3.2, z1 - 0.2, z1 + 0.3)).val(),
    ]
    gold = cq.Workplane("XY").newObject([cq.Compound.makeCompound(gold_solids)])

    # 3. Real Surface Electronics (Dual 8-pin EPS plugs, SPK1030 buzzer, GPU package, caps, I/O headers)
    dark_solids = [
        box_bounds(-217.5, -201.0, -45.0, -29.0, z1, z1 + 10.5).val(),
        box_bounds(-217.5, -201.0, -64.0, -48.0, z1, z1 + 10.5).val(),
        cyl_z(-152.0, -14.5, 11.8, z1, z1 + 6.2).val(),
        box_bounds(-62.0, -10.0, -76.0, -28.0, z1, z1 + 4.6).val(),
        box_bounds(38.0, 46.5, -62.0, -44.0, z1, z1 + 5.8).val(),
        box_bounds(40.0, 51.5, -94.0, -83.0, z1, z1 + 6.5).val(),
    ] + [box_bounds(-106.0, -98.5, cy_cap - 3.6, cy_cap + 3.6, z1, z1 + 4.0).val() for cy_cap in (-26.0, -39.0, -52.0, -65.0, -78.0)]
    smd_dark = cq.Workplane("XY").newObject([cq.Compound.makeCompound(dark_solids)])

    # Grey square power chokes (R56 x2, 1R0, R82, L514 R15 + VRM thermal pad + 4 standoffs)
    grey_solids = [
        box_bounds(-193.0, -180.0, -44.0, -31.0, z1, z1 + 6.4).val(),
        box_bounds(-193.0, -180.0, -62.0, -49.0, z1, z1 + 6.4).val(),
        box_bounds(-125.0, -118.0, -62.0, -55.0, z1, z1 + 5.2).val(),
        box_bounds(-116.5, -108.0, -64.0, -55.0, z1, z1 + 5.5).val(),
        box_bounds(26.5, 34.5, -21.0, -12.6, z1, z1 + 5.6).val(),
        box_bounds(35.0, 43.0, -21.0, -12.8, z1, z1 + 4.2).val(),
        cyl_z(-86.0, -18.0, 4.2, z1, z1 + 4.7).val(),
        cyl_z(-86.0, -88.0, 4.2, z1, z1 + 4.7).val(),
        cyl_z(16.0, -18.0, 4.2, z1, z1 + 4.7).val(),
        cyl_z(16.0, -88.0, 4.2, z1, z1 + 4.7).val(),
    ]
    smd_grey = cq.Workplane("XY").newObject([cq.Compound.makeCompound(grey_solids)])

    # 4. Stock Copper Vapor Chamber Plate (Z = z_center + 5.4 .. +7.8 mm, Y[-94.0, -11.8])
    vc_main = box_bounds(-58.0, 24.0, -94.0, -11.8, z_center + 5.4, z_center + 7.8).val()
    vc_wing = box_bounds(-94.0, -57.5, -94.0, -11.8, z_center + 4.6, z_center + 7.0).val()
    copper_vc = cq.Workplane("XY").newObject([cq.Compound.makeCompound([vc_main, vc_wing])])

    # 5. Milled Stock Aluminum Fin-Stub Base (Z = z_center + 7.8 .. +9.3 mm) — fast Compound (zero heavy boolean!)
    fin_solids = [box_bounds(-93.5, 22.0, -93.0, -12.5, z_center + 7.0, z_center + 9.3).val()]
    for yr in np.arange(-90.0, -14.0, 4.2):
        fin_solids.append(box_bounds(-93.5, -68.0, float(yr), float(yr) + 1.4, z_center + 9.2, z_center + 9.85).val())
        fin_solids.append(box_bounds(12.0, 22.0, float(yr), float(yr) + 1.4, z_center + 9.2, z_center + 9.85).val())
    fin_ribs = cq.Workplane("XY").newObject([cq.Compound.makeCompound(fin_solids)])

    # 6. TWO IDENTICAL 80.0 x 40.0 x 12.0 mm Brushed Aluminum Waterblocks (Z = z_center + 9.3 .. +21.3 mm)
    wb_hi = box_bounds(-68.0, 12.0, -53.5, -13.5, z_center + 9.3, z_center + 21.3)
    wb_lo = box_bounds(-68.0, 12.0, -93.7, -53.7, z_center + 9.3, z_center + 21.3)
    try:
        wb_hi = wb_hi.edges().chamfer(0.35)
        wb_lo = wb_lo.edges().chamfer(0.35)
    except Exception:
        pass
    waterblocks = cq.Workplane("XY").newObject([cq.Compound.makeCompound([wb_hi.val(), wb_lo.val()])])

    # 7. Four Machined Stepped Aluminum Barb Fittings (X[-86.0, -68.0], centered at Z = z_center + 15.3 mm)
    z_barb = z_center + 15.3
    barb_solids = []
    # Build one revolved stepped barb along -X, then translate to all 4 Y positions (10x faster than 4 lofts!)
    prof = [
        (0.0, 2.7), (0.0, 4.9), (4.0, 4.9), (4.0, 4.2), (9.2, 4.2),
        (9.2, 4.85), (13.4, 3.85), (13.4, 4.65), (18.0, 3.55), (18.0, 2.7), (0.0, 2.7),
    ]
    one_barb = (cq.Workplane("XY")
                .polyline(prof).close()
                .revolve(360.0, (0.0, 0.0, 0.0), (1.0, 0.0, 0.0))
                .rotate((0, 0, 0), (0, 0, 1), 180.0)
                .translate((-68.0, 0.0, z_barb)))
    for yb in (-23.5, -43.5, -63.7, -83.7):
        barb_solids.append(one_barb.translate((0.0, yb, 0.0)).val())
    barbs = cq.Workplane("XY").newObject([cq.Compound.makeCompound(barb_solids)])

    return {
        "pcb": pcb,
        "gold": gold,
        "smd_dark": smd_dark,
        "smd_grey": smd_grey,
        "copper": copper_vc,
        "fin_stub": fin_ribs,
        "waterblocks": waterblocks,
        "barbs": barbs,
    }


# ==============================================================================
# UNIFIED PBR + SSAO STUDIO SCENE FOR FULL DUAL WATERCOOLED MI50 + V1.3 CLAMP
# ==============================================================================
class DualWatercooledStudioScene:
    def __init__(self, width: int = 1240, height: int = 680):
        self.W = width
        self.H = height
        self.ren = vtk.vtkRenderer()
        self.ren.SetBackground(0.039, 0.049, 0.070)
        self.ren.SetBackground2(0.088, 0.110, 0.148)
        self.ren.GradientBackgroundOn()
        self.ren.UseImageBasedLightingOn()
        self.ren.SetEnvironmentTexture(make_studio_hdri_cubemap(128))
        self.ren.SetUseSSAO(True)
        self.ren.SetSSAORadius(18.0)
        self.ren.SetSSAOBias(0.22)
        self.ren.SetSSAOKernelSize(64)
        self.ren.SetSSAOBlur(True)
        self.ren.SetUseFXAA(True)

        # Studio 3-point softbox lighting scaled for full 267 mm GPU stack
        self._add_light((-240, 260, 280), (1.00, 0.99, 0.96), 1.45)
        self._add_light((280, 160, -240), (0.76, 0.90, 1.00), 0.78)
        self._add_light((120, -60, 260), (1.00, 0.86, 0.72), 0.45)

        floor_a, grid_a = make_studio_floor_grid(y_floor=-114.0, half_size=440.0, step=20.0)
        self.ren.AddActor(floor_a)
        self.ren.AddActor(grid_a)

        self.actors = {}
        self.groups = {}
        self.base_opacity = {}
        self.arrow_actors = []

        self._build_scene()

        self.rw = vtk.vtkRenderWindow()
        self.rw.SetOffScreenRendering(1)
        self.rw.SetSize(width, height)
        self.rw.SetMultiSamples(4)
        self.rw.AddRenderer(self.ren)

        self.w2i = vtk.vtkWindowToImageFilter()
        self.w2i.SetInput(self.rw)
        self.w2i.SetInputBufferTypeToRGB()
        self.w2i.ReadFrontBufferOff()

    def _add_light(self, pos, color, intensity):
        lt = vtk.vtkLight()
        lt.SetLightTypeToSceneLight()
        lt.SetPosition(*pos)
        lt.SetFocalPoint(-60.0, -35.0, 12.0)
        lt.SetColor(*color)
        lt.SetIntensity(intensity)
        self.ren.AddLight(lt)

    def _reg(self, name: str, solid, color, group: str, metallic=0.22, roughness=0.38, opacity=1.0, coat=0.0, tol=0.04):
        pd = cq_solid_to_polydata(solid, tol=tol)
        act = make_pbr_actor(pd, color, metallic=metallic, roughness=roughness, opacity=opacity, coat=coat)
        self.ren.AddActor(act)
        self.actors[name] = act
        self.base_opacity[name] = opacity
        self.groups.setdefault(group, []).append(name)
        return act

    def _reg_pd(self, name: str, pd: vtk.vtkPolyData, color, group: str, pos=(0, 0, 0), metallic=0.88, roughness=0.22):
        act = make_pbr_actor(pd, color, metallic=metallic, roughness=roughness, opacity=1.0)
        act.SetPosition(*pos)
        self.ren.AddActor(act)
        self.actors[name] = act
        self.base_opacity[name] = 1.0
        self.groups.setdefault(group, []).append((name, pos))
        return act

    def _build_scene(self):
        # 1. TWO IDENTICAL FULL-SIZE WATERCOOLED MI50 GPUs (Card 0 @ Z=0, Card 1 @ Z=+24.00)
        for ci, zc in ((0, Z_C0), (1, Z_C1)):
            grp = f"gpu_c{ci}"
            parts = make_full_mi50_watercooled_parts(zc)
            self._reg(f"GPU{ci}_PCB", parts["pcb"].val(), (0.075, 0.085, 0.105), grp, metallic=0.12, roughness=0.42, coat=0.15, tol=0.08)
            self._reg(f"GPU{ci}_Gold", parts["gold"].val(), (0.88, 0.72, 0.22), grp, metallic=0.92, roughness=0.20, tol=0.08)
            self._reg(f"GPU{ci}_SMDDark", parts["smd_dark"].val(), (0.11, 0.12, 0.14), grp, metallic=0.10, roughness=0.52, tol=0.08)
            self._reg(f"GPU{ci}_SMDGrey", parts["smd_grey"].val(), (0.44, 0.46, 0.50), grp, metallic=0.35, roughness=0.45, tol=0.08)
            self._reg(f"GPU{ci}_Copper", parts["copper"].val(), (0.78, 0.44, 0.26), grp, metallic=0.88, roughness=0.26, coat=0.10, tol=0.08)
            self._reg(f"GPU{ci}_FinStub", parts["fin_stub"].val(), (0.72, 0.75, 0.79), grp, metallic=0.82, roughness=0.34, tol=0.10)
            self._reg(f"GPU{ci}_Waterblock", parts["waterblocks"].val(), (0.84, 0.87, 0.91), grp, metallic=0.90, roughness=0.24, coat=0.20, tol=0.05)
            self._reg(f"GPU{ci}_Barbs", parts["barbs"].val(), (0.88, 0.90, 0.94), grp, metallic=0.94, roughness=0.18, tol=0.06)

        # 2. V1.3 CLAMP PARTS (Exact same palette as our cinema animation!)
        COL_JAW    = (0.20, 0.25, 0.32)
        COL_CORE   = (0.15, 0.19, 0.24)
        COL_CAP    = (0.38, 0.50, 0.64)
        COL_FLEX   = (0.09, 0.52, 0.59)
        COL_GRIP   = (0.76, 0.23, 0.42)
        COL_WEDGE  = (0.84, 0.63, 0.23)
        COL_SHOE   = (0.80, 0.40, 0.16)
        COL_SPACER = (0.22, 0.54, 0.43)
        COL_CRADLE = (0.34, 0.26, 0.52)
        COL_STEEL  = (0.84, 0.87, 0.91)
        COL_SIL    = (0.72, 0.20, 0.27)
        COL_PA     = (0.10, 0.36, 0.20)
        COL_FPC_O  = (0.90, 0.58, 0.14)
        COL_FPC_I  = (0.80, 0.46, 0.10)
        COL_PIN    = (0.94, 0.78, 0.30)

        p01_a, _ = make_01_outer_jaw_beam()
        p02a_a, _ = make_02_floating_shoe(True)
        p02b_a, _ = make_02_floating_shoe(False)
        p04_a, _ = make_04_dualcard_centercore()
        p04f_a, _ = make_04f_wedge_tower_cap()
        p04b_a, _ = make_04b_end_datum_spacer(True, False)
        p04c_a, _ = make_04b_end_datum_spacer(False, False)
        p04d_a, _ = make_04b_end_datum_spacer(True, True)
        p04e_a, _ = make_04b_end_datum_spacer(False, True)
        p05_a, _ = make_05_zif_pa_pb_cradle()
        p06_a, _ = make_06_card_pitch_standoff()
        p08a_a, _ = make_08a_flexure_xstage_outer()
        p08b_a, _ = make_08b_gripper_arm(False)
        p08c_a, _ = make_08b_gripper_arm(True)
        p09a_a, _ = make_09a_inner_wedge_actuator()
        p09b_a, _ = make_09b_inner_fpc_gripper_slider()

        p01_c1 = flip_c1(p01_a)
        p02a_c1 = flip_c1(p02a_a)
        p02b_c1 = flip_c1(p02b_a)
        p08a_c1 = p08a_a.translate((0.0, 0.0, FLEX_Z0_C1 - FLEX_Z0_C0))

        # Group by installation step!
        self._reg("04_CenterCore", p04_a.val(), COL_CORE, "step1_core", metallic=0.20, roughness=0.42, coat=0.10)
        self._reg("04B_Spacer_C0L", p04b_a.val(), COL_SPACER, "step1_core", metallic=0.24, roughness=0.36)
        self._reg("04C_Spacer_C0R", p04c_a.val(), COL_SPACER, "step1_core", metallic=0.24, roughness=0.36)
        self._reg("Sil_L_C0F", box_bounds(-50.5, -1.6, -4.40, -0.80, +1.00, +2.60).val(), COL_SIL, "step1_core", metallic=0.04, roughness=0.68)
        self._reg("Sil_S_C0F", box_bounds(1.6, 27.8, -4.40, -0.80, +1.00, +2.60).val(), COL_SIL, "step1_core", metallic=0.04, roughness=0.68)
        self._reg("Sil_L_C1B", box_bounds(-50.5, -1.6, -4.40, -0.80, P_CARD_PITCH - 2.60, P_CARD_PITCH - 1.00).val(), COL_SIL, "step1_core", metallic=0.04, roughness=0.68)
        self._reg("Sil_S_C1B", box_bounds(1.6, 27.8, -4.40, -0.80, P_CARD_PITCH - 2.60, P_CARD_PITCH - 1.00).val(), COL_SIL, "step1_core", metallic=0.04, roughness=0.68)

        self._reg("FPC_Inner", make_ref_fpc_ubend(False).val(), COL_FPC_I, "step2_inner", metallic=0.26, roughness=0.34, coat=0.20)
        self._reg("09B_Slider", p09b_a.val(), COL_GRIP, "step2_inner", metallic=0.28, roughness=0.34)
        self._reg("09A_Wedge", p09a_a.val(), COL_WEDGE, "step2_inner", metallic=0.72, roughness=0.26, coat=0.25)
        self._reg("04F_TowerCap", p04f_a.val(), COL_CAP, "step2_inner", metallic=0.45, roughness=0.30)

        self._reg("04D_Spacer_C1L", p04d_a.val(), COL_SPACER, "step3_card1", metallic=0.24, roughness=0.36)
        self._reg("04E_Spacer_C1R", p04e_a.val(), COL_SPACER, "step3_card1", metallic=0.24, roughness=0.36)
        self._reg("06_Standoff_MT31", p06_a.val(), COL_SPACER, "step3_card1", metallic=0.32, roughness=0.35)
        self._reg("KeyPin_C0", cyl_z(0.0, Y_PIN_CARD_ONLY, 1.30, Z_JAW0_OUT - 3.5, 4.0).val(), COL_PIN, "step3_pins", metallic=0.92, roughness=0.18)
        self._reg("KeyPin_C1", cyl_z(0.0, Y_PIN_CARD_ONLY, 1.30, P_CARD_PITCH - 4.0, Z_JAW1_OUT + 3.5).val(), COL_PIN, "step3_pins", metallic=0.92, roughness=0.18)

        self._reg("FPC_Outer", make_ref_fpc_ubend(True).val(), COL_FPC_O, "step4_outer", metallic=0.28, roughness=0.30, coat=0.25)
        self._reg("Sil_L_C0B", box_bounds(-50.5, -1.6, -4.40, -0.80, -2.60, -1.00).val(), COL_SIL, "step4_outer", metallic=0.04, roughness=0.68)
        self._reg("Sil_S_C0B", box_bounds(1.6, 27.8, -4.40, -0.80, -2.60, -1.00).val(), COL_SIL, "step4_outer", metallic=0.04, roughness=0.68)
        self._reg("Sil_L_C1F", box_bounds(-50.5, -1.6, -4.40, -0.80, P_CARD_PITCH + 1.00, P_CARD_PITCH + 2.60).val(), COL_SIL, "step4_outer", metallic=0.04, roughness=0.68)
        self._reg("Sil_S_C1F", box_bounds(1.6, 27.8, -4.40, -0.80, P_CARD_PITCH + 1.00, P_CARD_PITCH + 2.60).val(), COL_SIL, "step4_outer", metallic=0.04, roughness=0.68)
        self._reg("02A_Shoe_C0", p02a_a.val(), COL_SHOE, "step4_outer", metallic=0.24, roughness=0.36)
        self._reg("02B_Shoe_C0", p02b_a.val(), COL_SHOE, "step4_outer", metallic=0.24, roughness=0.36)
        self._reg("02A_Shoe_C1", p02a_c1.val(), COL_SHOE, "step4_outer", metallic=0.24, roughness=0.36)
        self._reg("02B_Shoe_C1", p02b_c1.val(), COL_SHOE, "step4_outer", metallic=0.24, roughness=0.36)
        self._reg("01A_Jaw_C0", p01_a.val(), COL_JAW, "step4_outer", metallic=0.22, roughness=0.40, coat=0.15)
        self._reg("01B_Jaw_C1", p01_c1.val(), COL_JAW, "step4_outer", metallic=0.22, roughness=0.40, coat=0.15)
        self._reg("05_PA_Cradle", p05_a.val(), COL_CRADLE, "step4_outer", metallic=0.18, roughness=0.42)
        self._reg("PA_Board", make_ref_pa_board_42deg().val(), COL_PA, "step4_outer", metallic=0.12, roughness=0.44)

        steel_hi_c0 = box_bounds(-57.0, 43.0, 1.70, 4.70, -18.20, -8.20)
        steel_lo_c0 = box_bounds(-57.0, 43.0, -9.90, -6.90, -18.20, -8.20)
        self._reg("Steel_C0_Hi", steel_hi_c0.val(), COL_STEEL, "step4_outer", metallic=0.92, roughness=0.22)
        self._reg("Steel_C0_Lo", steel_lo_c0.val(), COL_STEEL, "step4_outer", metallic=0.92, roughness=0.22)
        self._reg("Steel_C1_Hi", flip_c1(steel_hi_c0).val(), COL_STEEL, "step4_outer", metallic=0.92, roughness=0.22)
        self._reg("Steel_C1_Lo", flip_c1(steel_lo_c0).val(), COL_STEEL, "step4_outer", metallic=0.92, roughness=0.22)

        self._reg("08A_Flex_C0", p08a_a.val(), COL_FLEX, "step5_xstage", metallic=0.28, roughness=0.34, coat=0.20)
        self._reg("08A_Flex_C1", p08a_c1.val(), COL_FLEX, "step5_xstage", metallic=0.28, roughness=0.34, coat=0.20)
        self._reg("08B_Gripper_C0", p08b_a.val(), COL_GRIP, "step5_xstage", metallic=0.28, roughness=0.34)
        self._reg("08C_Gripper_C1", p08c_a.val(), COL_GRIP, "step5_xstage", metallic=0.28, roughness=0.34)

        # Screws
        pd_m3_60 = make_din912_screw_polydata(68.0, "z", +1.0)
        pd_m3_16_p = make_din912_screw_polydata(16.0, "z", +1.0)
        pd_m3_16_n = make_din912_screw_polydata(16.0, "z", -1.0)
        pd_m3_20_y = make_din912_screw_polydata(20.0, "y", -1.0)

        self.screw_origins = {}
        for nm, pd, grp, pos in [
            ("TieBolt_L", pd_m3_60, "step4_outer", (X_BOLT_L, Y_MID, Z_JAW0_OUT - 1.5)),
            ("TieBolt_R", pd_m3_60, "step4_outer", (X_BOLT_R, Y_MID, Z_JAW0_OUT - 1.5)),
            ("WScrew_In", pd_m3_20_y, "step2_inner", (WEDGE_SCREW_X, 28.5, WEDGE_SCREW_Z)),
            ("XScrew_C0", pd_m3_20_y, "step5_xstage", (-36.0, 41.2, FLEX_Z0_C0 + FLEX_B_Z / 2.0)),
            ("XScrew_C1", pd_m3_20_y, "step5_xstage", (-36.0, 41.2, FLEX_Z0_C1 + FLEX_B_Z / 2.0)),
        ]:
            act = make_pbr_actor(pd, COL_STEEL, metallic=0.88, roughness=0.22)
            act.SetPosition(*pos)
            self.ren.AddActor(act)
            self.actors[nm] = act
            self.base_opacity[nm] = 1.0
            self.screw_origins[nm] = pos
            self.groups.setdefault(grp, []).append(nm)

        for i, tx in enumerate(TUNE_XS_ALL):
            for nm, pd, pos in [
                (f"ZScrew_C0_{i}", pd_m3_16_p, (tx, Y_MID, Z_JAW0_OUT - 2.0)),
                (f"ZScrew_C1_{i}", pd_m3_16_n, (tx, Y_MID, Z_JAW1_OUT + 2.0)),
            ]:
                act = make_pbr_actor(pd, COL_STEEL, metallic=0.88, roughness=0.22)
                act.SetPosition(*pos)
                self.ren.AddActor(act)
                self.actors[nm] = act
                self.base_opacity[nm] = 1.0
                self.screw_origins[nm] = pos
                self.groups.setdefault("step6_zlock", []).append(nm)

    def clear_arrows(self):
        for a in self.arrow_actors:
            self.ren.RemoveActor(a)
        self.arrow_actors.clear()

    def add_arrow(self, p0, p1, color_rgb, radius=1.1, opacity=0.94):
        a = make_3d_arrow_actor(p0, p1, color_rgb, radius=radius, opacity=opacity)
        self.ren.AddActor(a)
        self.arrow_actors.append(a)

    def reset_all(self, visible_groups=None):
        self.clear_arrows()
        for nm, act in self.actors.items():
            if nm in self.screw_origins:
                act.SetPosition(*self.screw_origins[nm])
            else:
                act.SetPosition(0.0, 0.0, 0.0)
            act.SetVisibility(1 if visible_groups is None else 0)
            act.GetProperty().SetOpacity(self.base_opacity[nm])
        if visible_groups is not None:
            for g in visible_groups:
                for nm in self.groups.get(g, []):
                    self.actors[nm].SetVisibility(1)

    def shift_group(self, group: str, dx=0.0, dy=0.0, dz=0.0):
        for nm in self.groups.get(group, []):
            act = self.actors[nm]
            ox, oy, oz = self.screw_origins.get(nm, (0.0, 0.0, 0.0))
            act.SetPosition(ox + dx, oy + dy, oz + dz)

    def render(self, cam_pos, focal, fov=30.0, parallel=False, parallel_scale=95.0, size=None) -> Image.Image:
        if size is not None and (size[0] != self.W or size[1] != self.H):
            self.W, self.H = size
            self.rw.SetSize(self.W, self.H)
        cam = self.ren.GetActiveCamera()
        cam.SetParallelProjection(1 if parallel else 0)
        if parallel:
            cam.SetParallelScale(parallel_scale)
        cam.SetPosition(*cam_pos)
        cam.SetFocalPoint(*focal)
        cam.SetViewUp(0, 1, 0)
        cam.SetViewAngle(fov)
        self.ren.ResetCameraClippingRange()
        self.rw.Render()
        self.w2i.Modified()
        self.w2i.Update()
        vimg = self.w2i.GetOutput()
        w, h, _ = vimg.GetDimensions()
        arr = numpy_support.vtk_to_numpy(vimg.GetPointData().GetScalars())
        rgb = np.flipud(arr.reshape(h, w, 3))
        return Image.fromarray(rgb)


def draw_callout_on_panel(im: Image.Image, ren: vtk.vtkRenderer, wpt, offset, label: str, accent=(56, 189, 248)):
    sx, sy = world_to_screen(ren, wpt, im.width, im.height)
    tx, ty = sx + offset[0], sy + offset[1]
    dr = ImageDraw.Draw(im, "RGBA")
    f = load_font(FONT_MONO, 15)
    bb = dr.textbbox((0, 0), label, font=f)
    tw, th = bb[2] - bb[0], bb[3] - bb[1]
    tx = max(18, min(im.width - tw - 24, tx))
    ty = max(48, min(im.height - th - 54, ty))
    # Elbow leader line
    mid_x = tx + (tw + 14 if tx + tw / 2 < sx else -6)
    dr.line([(sx, sy), (mid_x, ty + th // 2 + 4)], fill=(*accent, 215), width=2)
    dr.ellipse([(sx - 5, sy - 5), (sx + 5, sy + 5)], fill=(*accent, 255), outline=(255, 255, 255, 230), width=1)
    bx0, by0 = tx - 6, ty - 2
    bx1, by1 = tx + tw + 10, ty + th + 9
    dr.rounded_rectangle([(bx0, by0), (bx1, by1)], radius=4, fill=(8, 12, 20, 230), outline=(*accent, 210), width=1)
    dr.text((tx + 2, ty + 2), label, font=f, fill=(238, 244, 252, 255))


def render_exterior_hero_board(scene: DualWatercooledStudioScene):
    """Renders 2560 x 1540 4-view studio exterior gallery of the dual identical watercooled MI50s + V1.3 clamp."""
    W_P, H_P = 1240, 680
    scene.reset_all(None)

    # View 1: Hero 3/4 from waterblock + 4-barb + xGMI clamp front-left (+Z, -X, +Y) — full 267 mm card framed cleanly!
    im1 = scene.render((-285.0, 108.0, 345.0), (-78.0, -24.0, 16.0), fov=28.0, size=(W_P, H_P))
    draw_callout_on_panel(im1, scene.ren, (-24.0, -52.0, 45.3), (120, 55), "2x 80x40x12 AL WATERBLOCK", (56, 189, 248))
    draw_callout_on_panel(im1, scene.ren, (-80.0, -43.5, 39.3), (-290, 85), "4x MACHINED BARBS (EACH)", (251, 146, 60))
    draw_callout_on_panel(im1, scene.ren, (18.0, 45.0, 48.0), (85, -55), "V1.3 4:1 FLEXURE CLAMP", (45, 212, 191))

    # View 2: Front-Right 3/4 showing X-stages, 04F+09A/B cam tower, MT31 standoff & +2.5 mm waterblock clearance
    im2 = scene.render((268.0, 88.0, 270.0), (-48.0, -18.0, 14.0), fov=27.0, size=(W_P, H_P))
    draw_callout_on_panel(im2, scene.ren, (41.9, 28.0, 12.0), (75, -80), "04F + 09A 5:1 OBLIQUE CAM", (234, 179, 8))
    draw_callout_on_panel(im2, scene.ren, (12.0, -12.0, 38.0), (110, 65), "+2.5 mm GAP TO WATERBLOCK", (56, 189, 248))
    draw_callout_on_panel(im2, scene.ren, (46.2, -6.0, 12.0), (105, 5), "06 MT31 PITCH STANDOFF", (45, 212, 191))

    # View 3: Exact Side Z-Stack Profile (looking along -X -> +X from right side, proving P=24.0 mm stack!)
    im3 = scene.render((310.0, -24.0, 12.0), (-20.0, -24.0, 12.0), parallel=True, parallel_scale=112.0, size=(W_P, H_P))
    draw_callout_on_panel(im3, scene.ren, (12.0, -44.0, 15.3), (-380, -10), "CARD 0: 12mm BLOCK (Z=21.3)", (56, 189, 248))
    draw_callout_on_panel(im3, scene.ren, (12.0, -44.0, 39.3), (125, -10), "CARD 1: IDENTICAL (Z=45.3)", (56, 189, 248))
    draw_callout_on_panel(im3, scene.ren, (12.0, -82.0, 22.3), (120, 48), "P = 24.0 mm (+1.9 mm GAP)", (45, 212, 191))
    draw_callout_on_panel(im3, scene.ren, (0.0, 32.0, 12.0), (-360, -45), "V1.3 DUAL-CARD CLAMP", (251, 146, 60))

    # View 4: Rear-Left 3/4 (Card 0 bare back + 01A jaw + 05 PA cradle + dual 8-pin power plugs)
    im4 = scene.render((-305.0, 108.0, -305.0), (-78.0, -24.0, 10.0), fov=28.0, size=(W_P, H_P))
    draw_callout_on_panel(im4, scene.ren, (-208.0, -45.0, 6.0), (-230, -120), "DUAL 8-PIN EPS POWER", (251, 146, 60))
    draw_callout_on_panel(im4, scene.ren, (-62.0, -5.0, -14.0), (110, 45), "05 42-DEG PA/PB CRADLE", (192, 132, 252))
    draw_callout_on_panel(im4, scene.ren, (0.0, 24.0, -2.0), (105, -75), "REV 4.5 DUAL FPC ARCH", (234, 179, 8))

    # Compose luxury 2560 x 1540 obsidian studio presentation sheet
    BW, BH = 2560, 1540
    board = Image.new("RGB", (BW, BH), (8, 11, 17))
    dr = ImageDraw.Draw(board)
    f_title = load_font(FONT_EN, 34)
    f_cn_sub = load_font(FONT_CN_BOLD, 22)
    f_tag = load_font(FONT_MONO, 17)
    f_cap = load_font(FONT_CN, 17)

    # Top header bar
    dr.rectangle([(0, 0), (BW, 104)], fill=(12, 17, 26))
    dr.line([(0, 104), (BW, 104)], fill=(42, 62, 88), width=2)
    dr.rectangle([(28, 22), (34, 82)], fill=(56, 189, 248))
    dr.text((48, 20), "MI50-R45-CLAMP V1.3  ×  DUAL IDENTICAL WATERCOOLED MI50", font=f_title, fill=(242, 246, 252))
    dr.text((48, 62), "双水冷 AMD Instinct MI50 实机装配外观（上下双卡均装 2× 80×40×12 mm 铝水冷头 · P = 24.0 mm · 零干涉实测）", font=f_cn_sub, fill=(148, 176, 204))
    dr.text((BW - 450, 38), "267×111 MM PCB · 0.4 MM ZERO-SUPPORT FDM", font=f_tag, fill=(118, 148, 178))

    panels = [
        (im1, 26, 124, "VIEW 01  ·  HERO 3/4 (WATERBLOCK & BARBS)", "正面左侧 3/4 视：上下双卡同款 2×80×40×12 mm 铝水冷头 + 4 水嘴 + 顶部 V1.3 压具总成"),
        (im2, 1294, 124, "VIEW 02  ·  X-STAGE & WATERBLOCK CLEARANCE", "正面右侧 3/4 视：压具底沿 Y=-11.0 距铜均热板 +0.8 mm、距铝水冷头 +2.5 mm，全行程零干涉"),
        (im3, 26, 832, "VIEW 03  ·  TRUE SIDE Z-STACK ELEVATION", "正侧面 Z 叠层投影：下卡水冷头顶 Z=21.3 mm，距上卡裸板底 Z=23.2 mm 留有 +1.9 mm 安全间隙"),
        (im4, 1294, 832, "VIEW 04  ·  REAR 3/4 (CARD 0 BACK & PA CRADLE)", "背面 3/4 视：01A 钢脊外夹、08A 4:1 柔性铰链、05 42° 探针支架与双层 FPC 拱桥走线"),
    ]
    for pim, x0, y0, tag, cn in panels:
        board.paste(pim, (x0, y0))
        dr.rectangle([(x0, y0), (x0 + W_P, y0 + H_P)], outline=(44, 64, 90), width=2)
        # Sleek semi-opaque label strip inside panel top-left & bottom-left
        ov = Image.new("RGBA", (W_P, H_P), (0, 0, 0, 0))
        odr = ImageDraw.Draw(ov)
        odr.rectangle([(0, 0), (W_P, 38)], fill=(8, 12, 20, 185))
        odr.rectangle([(0, H_P - 36), (W_P, H_P)], fill=(8, 12, 20, 195))
        odr.rectangle([(12, 10), (16, 28)], fill=(56, 189, 248, 255))
        odr.text((26, 10), tag, font=f_tag, fill=(230, 240, 250, 255))
        odr.text((16, H_P - 29), cn, font=f_cap, fill=(208, 222, 238, 255))
        comp = Image.alpha_composite(board.crop((x0, y0, x0 + W_P, y0 + H_P)).convert("RGBA"), ov).convert("RGB")
        board.paste(comp, (x0, y0))

    out_p = RENDER_DIR / "MI50_V13_DualWatercooled_Exterior_Hero.png"
    board.save(str(out_p), compress_level=3)
    print(f"Saved Exterior 4-View Hero Board: {out_p} ({out_p.stat().st_size/1024/1024:.2f} MB)")


def render_install_steps_board(scene: DualWatercooledStudioScene):
    """Renders 2560 x 1580 6-step visual installation SOP board directly on the full dual watercooled MI50 GPUs."""
    W_P, H_P = 820, 620
    steps_imgs = []

    # STEP 01: Lower Watercooled Card 0 + drop in 04 CenterCore & 04B/04C Datum Spacers + inner silicone
    scene.reset_all(["gpu_c0", "step1_core"])
    scene.shift_group("step1_core", 0, +16.0, 0)
    scene.add_arrow((-48.0, 34.0, 12.0), (-48.0, 12.0, 12.0), (0.18, 0.88, 0.78), radius=1.2)
    scene.add_arrow((26.0, 34.0, 12.0), (26.0, 12.0, 12.0), (0.18, 0.88, 0.78), radius=1.2)
    im_s1 = scene.render((-235.0, 102.0, 260.0), (-42.0, -16.0, 10.0), fov=28.0, size=(W_P, H_P))
    steps_imgs.append((im_s1, "STEP 01  ·  LOWER GPU & 04 CORE",
                       "下卡就位 + 落座 04 中心核与 04B/C 基准块",
                       "确认 04 中心核贴合 GPU 顶沿 Y=0，距 80×40×12 水冷头保留 +2.5 mm 净空"))

    # STEP 02: Seat Inner FPC + slide 09B Slider, 09A Wedge & 04F 45-deg Dovetail Cap into U-Tower
    scene.reset_all(["gpu_c0", "step1_core", "step2_inner"])
    scene.actors["04F_TowerCap"].SetPosition(0.0, +18.0, 0.0)
    scene.actors["09A_Wedge"].SetPosition(0.0, +9.0, 0.0)
    wx, wy, wz = scene.screw_origins["WScrew_In"]
    scene.actors["WScrew_In"].SetPosition(wx, wy + 24.0, wz)
    scene.add_arrow((41.9, 64.0, 12.0), (41.9, 44.0, 12.0), (0.95, 0.74, 0.18), radius=1.0)
    scene.add_arrow((-10.0, 36.0, 12.0), (-10.0, 20.0, 12.0), (0.95, 0.56, 0.16), radius=1.0)
    im_s2 = scene.render((205.0, 86.0, 205.0), (-4.0, 4.0, 12.0), fov=27.0, size=(W_P, H_P))
    steps_imgs.append((im_s2, "STEP 02  ·  INNER FPC & 04F/09A CAM",
                       "装内片 FPC + 塞入 09B/09A 与 04F 燕尾盖",
                       "内片 FPC 塞入 09B 1.8 mm 硅胶楔槽，45° 燕尾盖 04F 滑入锁死 M3×20 丝杠"))

    # STEP 03: Stack Identical Watercooled Upper Card 1 (P=24.0 mm) + 04D/04E + Insert Key-Pins (Coaxial)
    scene.reset_all(["gpu_c0", "step1_core", "step2_inner", "gpu_c1", "step3_card1", "step3_pins"])
    scene.shift_group("gpu_c1", 0.0, 0.0, +24.0)
    scene.shift_group("step3_card1", 0.0, 0.0, +16.0)
    # Show golden key-pins aligning at coaxial Y=-2.60 (+2.65 from lower bore)
    scene.actors["KeyPin_C0"].SetPosition(0.0, +2.65, -18.0)
    scene.actors["KeyPin_C1"].SetPosition(0.0, +2.65, +34.0)
    scene.add_arrow((-100.0, -15.0, 92.0), (-100.0, -15.0, 62.0), (0.22, 0.74, 0.98), radius=1.6)
    scene.add_arrow((0.0, -2.6, 86.0), (0.0, -2.6, 62.0), (0.98, 0.80, 0.25), radius=1.0)
    im_s3 = scene.render((-255.0, 106.0, 298.0), (-50.0, -22.0, 22.0), fov=29.0, size=(W_P, H_P))
    steps_imgs.append((im_s3, "STEP 03  ·  STACK UPPER WATERCOOLED GPU",
                       "叠装同款水冷上卡 + 插双 Ø1.30 同轴定位销",
                       "上卡落座 P=24.0 mm 间距（装 04D/E 与 06 MT31 支柱），同轴销初定位"))

    # STEP 04: Wrap Outer FPC + Close 02A/B Floating Shoes + 01A/B Stainless-Spine Jaws + M3x70 Tie-Bolts
    scene.reset_all(["gpu_c0", "step1_core", "step2_inner", "gpu_c1", "step3_card1", "step3_pins", "step4_outer"])
    for nm in ("01A_Jaw_C0", "Steel_C0_Hi", "Steel_C0_Lo", "02A_Shoe_C0", "02B_Shoe_C0", "05_PA_Cradle", "PA_Board"):
        scene.actors[nm].SetPosition(0.0, 0.0, -20.0)
    for nm in ("01B_Jaw_C1", "Steel_C1_Hi", "Steel_C1_Lo", "02A_Shoe_C1", "02B_Shoe_C1"):
        scene.actors[nm].SetPosition(0.0, 0.0, +20.0)
    scene.actors["FPC_Outer"].SetPosition(0.0, +16.0, 0.0)
    for nm in ("TieBolt_L", "TieBolt_R"):
        ox, oy, oz = scene.screw_origins[nm]
        scene.actors[nm].SetPosition(ox, oy, oz - 24.0)
    scene.add_arrow((-12.0, 48.0, 12.0), (-12.0, 28.0, 12.0), (0.95, 0.62, 0.16), radius=1.2)
    scene.add_arrow((-12.0, 2.0, 82.0), (-12.0, 2.0, 62.0), (0.38, 0.72, 0.98), radius=1.3)
    scene.add_arrow((-12.0, 2.0, -56.0), (-12.0, 2.0, -36.0), (0.38, 0.72, 0.98), radius=1.3)
    im_s4 = scene.render((-255.0, 108.0, 300.0), (-45.0, -14.0, 12.0), fov=29.0, size=(W_P, H_P))
    steps_imgs.append((im_s4, "STEP 04  ·  OUTER FPC & STEEL-SPINE JAWS",
                       "包覆外片 FPC + 合拢 02 压块与 01 钢脊主夹",
                       "外片 FPC 跨双卡，插入 4 条 304 扁钢，双 M3×70 拉杆轻带并挂 05 探针架"))

    # STEP 05: Mount 08A/B/C Flexures + Shift Key-Pin to Lower Bore (Y=-5.25) + Tune Outer & Inner X
    scene.reset_all(["gpu_c0", "step1_core", "step2_inner", "gpu_c1", "step3_card1", "step3_pins", "step4_outer", "step5_xstage"])
    # Highlight X tuning arrows on Card 1 outer flexure & center 5:1 inner cam
    scene.add_arrow((-36.0, 58.0, FLEX_Z0_C1 + 4.0), (-36.0, 44.0, FLEX_Z0_C1 + 4.0), (0.95, 0.97, 1.0), radius=0.9)
    scene.add_arrow((46.0, 35.0, FLEX_Z0_C1 + 9.0), (24.0, 35.0, FLEX_Z0_C1 + 9.0), (0.06, 0.86, 0.94), radius=0.9)
    scene.add_arrow((41.9, 44.0, 12.0), (41.9, 31.0, 12.0), (0.96, 0.76, 0.18), radius=0.9)
    im_s5 = scene.render((205.0, 88.0, 215.0), (-4.0, 14.0, 18.0), fov=27.0, size=(W_P, H_P))
    steps_imgs.append((im_s5, "STEP 05  ·  SWITCH PIN & TUNE X-AXIS",
                       "装 08A 微调架 + 移销至下孔 + 精调内外 X 轴",
                       "定位销移至 Y=-5.25 释放 FPC（换 Ø1.25）；外 4:1（0.029 mm/¼圈）与内 5:1（0.025 mm/¼圈）归零"))

    # STEP 06: 5-Point Pure-Z Center-Outward Jackscrew Tightening (Complete!)
    scene.reset_all(None)
    for tx in TUNE_XS_ALL:
        scene.add_arrow((tx, Y_MID, Z_JAW1_OUT + 22.0), (tx, Y_MID, Z_JAW1_OUT + 7.5), (0.98, 0.56, 0.22), radius=0.85)
    im_s6 = scene.render((-245.0, 98.0, 290.0), (-42.0, -14.0, 16.0), fov=28.0, size=(W_P, H_P))
    steps_imgs.append((im_s6, "STEP 06  ·  5-POINT PURE-Z TORQUE LOCK",
                       "5 点纯 Z 由中向边渐进锁紧（装夹完成）",
                       "每侧 5 颗 M3×16 顶丝由中向两端每次 1/8 圈（0.0625 mm），钢脊挠度仅 5.3 µm"))

    # Compose 2560 x 1580 3x2 Visual SOP Board
    BW, BH = 2560, 1580
    board = Image.new("RGB", (BW, BH), (8, 11, 17))
    dr = ImageDraw.Draw(board)
    f_title = load_font(FONT_EN, 34)
    f_cn_sub = load_font(FONT_CN_BOLD, 22)
    f_step = load_font(FONT_MONO, 16)
    f_h = load_font(FONT_CN_BOLD, 19)
    f_d = load_font(FONT_CN, 15)

    dr.rectangle([(0, 0), (BW, 104)], fill=(12, 17, 26))
    dr.line([(0, 104), (BW, 104)], fill=(42, 62, 88), width=2)
    dr.rectangle([(28, 22), (34, 82)], fill=(45, 212, 191))
    dr.text((48, 20), "INSTALLATION SOP  ·  DUAL WATERCOOLED MI50 × V1.3 CLAMP", font=f_title, fill=(242, 246, 252))
    dr.text((48, 62), "双水冷 MI50（2× 80×40×12 mm 铝头）装夹六步可视化教程 — 零热熔螺母 · 全标准 M3 五金 · 0.025 mm 精度", font=f_cn_sub, fill=(148, 176, 204))

    accents = [
        (45, 212, 191), (234, 179, 8), (56, 189, 248),
        (129, 140, 248), (6, 182, 212), (251, 146, 60),
    ]
    xs = [28, 870, 1712]
    ys = [124, 856]
    for idx, (pim, tag, h_cn, d_cn) in enumerate(steps_imgs):
        col, row = idx % 3, idx // 3
        x0, y0 = xs[col], ys[row]
        acc = accents[idx]
        board.paste(pim, (x0, y0))
        # Caption box directly below image
        cap_h = 90
        dr.rectangle([(x0, y0 + H_P), (x0 + W_P, y0 + H_P + cap_h)], fill=(13, 18, 28))
        dr.rectangle([(x0, y0), (x0 + W_P, y0 + H_P + cap_h)], outline=(44, 64, 90), width=2)
        # Top badge pill inside panel
        ov = Image.new("RGBA", (W_P, 42), (8, 12, 20, 190))
        odr = ImageDraw.Draw(ov)
        odr.rectangle([(0, 0), (6, 42)], fill=(*acc, 255))
        odr.text((16, 11), tag, font=f_step, fill=(*acc, 255))
        top_strip = Image.alpha_composite(board.crop((x0, y0, x0 + W_P, y0 + 42)).convert("RGBA"), ov).convert("RGB")
        board.paste(top_strip, (x0, y0))
        # Bilingual caption in footer
        dr.rectangle([(x0, y0 + H_P), (x0 + W_P, y0 + H_P + 2)], fill=acc)
        dr.text((x0 + 16, y0 + H_P + 14), h_cn, font=f_h, fill=(242, 246, 252))
        dr.text((x0 + 16, y0 + H_P + 48), d_cn, font=f_d, fill=(176, 194, 214))

    out_p = RENDER_DIR / "MI50_V13_DualWatercooled_Install_Steps.png"
    board.save(str(out_p), compress_level=3)
    print(f"Saved 6-Step Installation Board: {out_p} ({out_p.stat().st_size/1024/1024:.2f} MB)")


def verify_waterblock_clearances():
    """Exact OpenCASCADE clearance check between V1.3 clamp assembly & real dual 80x40x12 watercooled GPUs."""
    from OCP.BRepExtrema import BRepExtrema_DistShapeShape
    p01_a, _ = make_01_outer_jaw_beam()
    p01_c1 = flip_c1(p01_a)
    p04_a, _ = make_04_dualcard_centercore()
    p08a_a, _ = make_08a_flexure_xstage_outer()
    p08a_c1 = p08a_a.translate((0.0, 0.0, FLEX_Z0_C1 - FLEX_Z0_C0))

    g0 = make_full_mi50_watercooled_parts(Z_C0)
    g1 = make_full_mi50_watercooled_parts(Z_C1)

    checks = [
        ("04_CenterCore vs Card0_CopperVC", p04_a.val(), g0["copper"].val()),
        ("04_CenterCore vs Card0_80x40x12_Blocks", p04_a.val(), g0["waterblocks"].val()),
        ("01B_Jaw_C1 vs Card1_CopperVC", p01_c1.val(), g1["copper"].val()),
        ("01B_Jaw_C1 vs Card1_80x40x12_Blocks", p01_c1.val(), g1["waterblocks"].val()),
        ("08A_Flex_C1 vs Card1_80x40x12_Blocks", p08a_c1.val(), g1["waterblocks"].val()),
        ("Card0_80x40x12_Blocks vs Card1_PCB", g0["waterblocks"].val(), g1["pcb"].val()),
        ("Card0_Barbs vs 04_CenterCore", g0["barbs"].val(), p04_a.val()),
    ]
    print("\n=== REAL WATERCOOLED DUAL-MI50 x V1.3 CLEARANCE AUDIT (P = 24.00 mm) ===")
    for label, s1, s2 in checks:
        ext = BRepExtrema_DistShapeShape(s1.wrapped, s2.wrapped)
        ext.Perform()
        d = float(ext.Value())
        print(f"  {label:42s}: min_gap = {d:+.3f} mm  {'PASS' if d > 0.05 else 'CHECK!'}")


def main():
    t0 = time.time()
    verify_waterblock_clearances()
    print("Building unified VTK 9.6 PBR+SSAO scene (one pass for both boards)...", flush=True)
    scene = DualWatercooledStudioScene(1240, 680)
    print(f"Scene built in {time.time() - t0:.1f}s. Rendering boards...", flush=True)
    render_exterior_hero_board(scene)
    render_install_steps_board(scene)
    print(f"All dual-watercooled GPU exterior & installation renders done in {time.time() - t0:.1f}s!", flush=True)


if __name__ == "__main__":
    main()

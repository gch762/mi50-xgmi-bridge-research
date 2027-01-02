#!/usr/bin/env python3
"""
MI50-R45-CLAMP-V1.3 — VTK 9.6 PBR + SSAO Studio Lighting, Procedural HDRI Softbox,
Animated DIN 912 Screws, 08A Real Compliant Flexure Deformer & Cinema Subtitle/HUD Compositor.
"""

import math
from pathlib import Path
import numpy as np
import cadquery as cq
import vtk
from vtk.util import numpy_support
from PIL import Image, ImageDraw, ImageFont

FONT_SANS = Path(r"C:\Windows\Fonts\bahnschrift.ttf")
FONT_MONO = Path(r"C:\Windows\Fonts\consola.ttf")
FONT_MONO_BOLD = Path(r"C:\Windows\Fonts\consolab.ttf")


def smoothstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * (3.0 - 2.0 * t)


def smootherstep(t: float) -> float:
    t = max(0.0, min(1.0, t))
    return t * t * t * (t * (t * 6.0 - 15.0) + 10.0)


def lerp(a, b, t: float):
    return a + (b - a) * t


def vlerp(a, b, t: float):
    return [a[i] + (b[i] - a[i]) * t for i in range(len(a))]


# ==============================================================================
# PROCEDURAL STUDIO SOFTBOX HDRI (EQUIRECTANGULAR -> FAST SH + SILKY PBR!)
# ==============================================================================
def make_studio_hdri_cubemap(size: int = 128) -> vtk.vtkTexture:
    """Builds an equirectangular studio softbox + cool rim + warm bounce HDRI texture for VTK 9.6 PBR."""
    vtk.vtkObject.GlobalWarningDisplayOff()
    w, h = size * 2, size
    phi = np.linspace(-math.pi, math.pi, w, dtype=np.float32)
    theta = np.linspace(0.0, math.pi, h, dtype=np.float32)  # 0 = +Y zenith, pi = -Y nadir
    pp, tt = np.meshgrid(phi, theta)

    dx = np.sin(tt) * np.cos(pp)
    dy = np.cos(tt)
    dz = np.sin(tt) * np.sin(pp)

    # Dark obsidian studio ambient
    r = np.full_like(dx, 0.09)
    g = np.full_like(dx, 0.11)
    b = np.full_like(dx, 0.15)

    # 1. Overhead studio key softbox
    key = np.clip((dy - 0.50) / 0.50, 0.0, 1.0) ** 1.5
    r += key * 1.55; g += key * 1.60; b += key * 1.70

    # 2. Cool cyan-silver studio rim strip
    dot_rim = np.clip((-0.72 * dx + 0.35 * dy + 0.58 * dz), 0.0, 1.0) ** 7.0
    r += dot_rim * 0.85; g += dot_rim * 1.15; b += dot_rim * 1.45

    # 3. Warm champagne fill strip
    dot_warm = np.clip((0.78 * dx + 0.28 * dy - 0.56 * dz), 0.0, 1.0) ** 6.0
    r += dot_warm * 1.15; g += dot_warm * 0.90; b += dot_warm * 0.62

    # 4. Architectural horizon sheen band
    horiz = np.exp(-((dy - 0.06) / 0.15) ** 2) * 0.32
    r += horiz * 0.92; g += horiz * 0.98; b += horiz * 1.10

    # 5. Subtle cool ground bounce
    gnd = np.clip(-dy, 0.0, 1.0) * 0.12
    r += gnd * 0.45; g += gnd * 0.55; b += gnd * 0.75

    rgb = np.stack([r, g, b], axis=-1)
    rgb = rgb / (1.0 + rgb * 0.42)
    img_u8 = np.clip(rgb * 255.0, 0, 255).astype(np.uint8)
    img_u8 = np.flipud(img_u8)

    vimg = vtk.vtkImageData()
    vimg.SetDimensions(w, h, 1)
    arr = numpy_support.numpy_to_vtk(img_u8.reshape(-1, 3), deep=True, array_type=vtk.VTK_UNSIGNED_CHAR)
    arr.SetNumberOfComponents(3)
    vimg.GetPointData().SetScalars(arr)

    tex = vtk.vtkTexture()
    tex.SetInputData(vimg)
    tex.MipmapOn()
    tex.InterpolateOn()
    return tex


# ==============================================================================
# CAD SOLID -> SMOOTH-CREASED VTK POLYDATA & PBR ACTOR FACTORY
# ==============================================================================
def cq_solid_to_polydata(solid, tol: float = 0.03) -> vtk.vtkPolyData:
    verts, tris = solid.tessellate(tol)
    pts_np = np.array([[p.x, p.y, p.z] for p in verts], dtype=np.float32)
    tris_np = np.array(tris, dtype=np.int64)

    vtk_pts = vtk.vtkPoints()
    vtk_pts.SetData(numpy_support.numpy_to_vtk(pts_np, deep=True))

    cells_np = np.hstack([np.full((len(tris_np), 1), 3, dtype=np.int64), tris_np]).ravel()
    vtk_cells = vtk.vtkCellArray()
    vtk_cells.SetCells(len(tris_np), numpy_support.numpy_to_vtkIdTypeArray(cells_np, deep=True))

    pd = vtk.vtkPolyData()
    pd.SetPoints(vtk_pts)
    pd.SetPolys(vtk_cells)

    # Smooth-creased normals: razor-sharp machined edges + silky curved arcs!
    norm = vtk.vtkPolyDataNormals()
    norm.SetInputData(pd)
    norm.ComputePointNormalsOn()
    norm.ComputeCellNormalsOff()
    norm.SplittingOn()
    norm.SetFeatureAngle(34.0)
    norm.ConsistencyOn()
    norm.AutoOrientNormalsOn()
    norm.Update()
    return norm.GetOutput()


def make_pbr_actor(polydata: vtk.vtkPolyData, color_rgb, metallic=0.2, roughness=0.4, opacity=1.0, coat=0.0):
    mapper = vtk.vtkPolyDataMapper()
    mapper.SetInputData(polydata)
    actor = vtk.vtkActor()
    actor.SetMapper(mapper)
    prop = actor.GetProperty()
    prop.SetInterpolationToPBR()
    prop.SetColor(*color_rgb)
    prop.SetMetallic(metallic)
    prop.SetRoughness(roughness)
    prop.SetOpacity(opacity)
    if coat > 0.0 and hasattr(prop, "SetCoatStrength"):
        prop.SetCoatStrength(coat)
        prop.SetCoatRoughness(0.15)
    return actor


def make_din912_screw_polydata(length: float, axis: str = "z", sign: float = 1.0) -> vtk.vtkPolyData:
    """Builds a real DIN 912 M3 socket-head cap screw with recessed 2.5 mm hex socket (head at origin, shank along axis*sign)."""
    head_r, head_h, shank_r = 2.75, 3.00, 1.48
    # Build along +Z first: head in Z=[-head_h, 0], shank in Z=[0, length]
    head = cq.Workplane("XY").workplane(offset=-head_h).circle(head_r).extrude(head_h)
    # Recessed 2.5 mm hex socket in head top
    R_hex = 2.55 / math.sqrt(3.0)
    hpts = [(R_hex * math.cos(math.radians(60 * k)), R_hex * math.sin(math.radians(60 * k))) for k in range(6)]
    sock = cq.Workplane("XY").workplane(offset=-head_h - 0.1).polyline(hpts).close().extrude(1.80)
    shank = cq.Workplane("XY").workplane(offset=-0.2).circle(shank_r).extrude(length + 0.2)
    wp = head.cut(sock).union(shank)
    # Subtle head chamfer ring
    if axis == "z" and sign < 0:
        wp = wp.rotate((0, 0, 0), (1, 0, 0), 180)
    elif axis == "y" and sign < 0:
        wp = wp.rotate((0, 0, 0), (1, 0, 0), 90)
    elif axis == "y" and sign > 0:
        wp = wp.rotate((0, 0, 0), (1, 0, 0), -90)
    return cq_solid_to_polydata(wp.val(), tol=0.04)


def make_3d_arrow_actor(p0, p1, color_rgb, radius=0.55, opacity=0.92):
    """Creates a sleek glowing 3D cylindrical+conical engineering vector arrow from p0 to p1."""
    p0 = np.array(p0, dtype=float)
    p1 = np.array(p1, dtype=float)
    vec = p1 - p0
    L = float(np.linalg.norm(vec))
    if L < 1e-3:
        L = 1.0
    arrow = vtk.vtkArrowSource()
    arrow.SetTipResolution(28)
    arrow.SetShaftResolution(24)
    arrow.SetShaftRadius(radius / L)
    arrow.SetTipRadius((radius * 2.3) / L)
    arrow.SetTipLength(min(0.32, (radius * 5.2) / L))
    arrow.Update()

    # Align default +X arrow to vec
    d = vec / L
    ref = np.array([1.0, 0.0, 0.0])
    cross = np.cross(ref, d)
    cn = np.linalg.norm(cross)
    dot = float(np.clip(np.dot(ref, d), -1.0, 1.0))
    tf = vtk.vtkTransform()
    tf.Translate(*p0)
    if cn > 1e-6:
        tf.RotateWXYZ(math.degrees(math.acos(dot)), *(cross / cn))
    elif dot < 0:
        tf.RotateWXYZ(180.0, 0.0, 1.0, 0.0)
    tf.Scale(L, L, L)

    tpf = vtk.vtkTransformPolyDataFilter()
    tpf.SetInputData(arrow.GetOutput())
    tpf.SetTransform(tf)
    tpf.Update()

    actor = make_pbr_actor(tpf.GetOutput(), color_rgb, metallic=0.1, roughness=0.25, opacity=opacity)
    actor.GetProperty().SetEmissiveFactor(color_rgb[0] * 0.65, color_rgb[1] * 0.65, color_rgb[2] * 0.65)
    return actor


def make_studio_floor_grid(y_floor: float = -30.0, half_size: float = 240.0, step: float = 15.0):
    """Dark satin studio floor + delicate receding architectural hairline grid."""
    # Solid dark obsidian floor plane
    plane = vtk.vtkPlaneSource()
    plane.SetOrigin(-half_size, y_floor, -half_size)
    plane.SetPoint1(half_size, y_floor, -half_size)
    plane.SetPoint2(-half_size, y_floor, half_size)
    plane.Update()
    floor_actor = make_pbr_actor(plane.GetOutput(), (0.045, 0.055, 0.075), metallic=0.15, roughness=0.62, opacity=1.0)

    # Subtle wireframe precision grid lines 0.15 mm above floor
    pts = vtk.vtkPoints()
    lines = vtk.vtkCellArray()
    idx = 0
    coords = np.arange(-half_size, half_size + 0.1, step)
    for c in coords:
        pts.InsertNextPoint(c, y_floor + 0.15, -half_size)
        pts.InsertNextPoint(c, y_floor + 0.15, half_size)
        ln = vtk.vtkLine()
        ln.GetPointIds().SetId(0, idx); ln.GetPointIds().SetId(1, idx + 1)
        lines.InsertNextCell(ln)
        idx += 2
        pts.InsertNextPoint(-half_size, y_floor + 0.15, c)
        pts.InsertNextPoint(half_size, y_floor + 0.15, c)
        ln = vtk.vtkLine()
        ln.GetPointIds().SetId(0, idx); ln.GetPointIds().SetId(1, idx + 1)
        lines.InsertNextCell(ln)
        idx += 2
    gpd = vtk.vtkPolyData()
    gpd.SetPoints(pts); gpd.SetLines(lines)
    gmap = vtk.vtkPolyDataMapper(); gmap.SetInputData(gpd)
    gact = vtk.vtkActor(); gact.SetMapper(gmap)
    gact.GetProperty().SetColor(0.18, 0.24, 0.34)
    gact.GetProperty().SetOpacity(0.24)
    gact.GetProperty().SetLineWidth(1.0)
    return floor_actor, gact


# ==============================================================================
# REAL COMPLIANT FLEXURE MESH DEFORMER FOR 08A (TRUE CUBIC HERMITE BENDING!)
# ==============================================================================
class Flexure08ADeformer:
    """Deforms 08A_Flexure_XStage_Outer vertices smoothly with exact 4:1 kinematics during X-tuning."""
    def __init__(self, polydata: vtk.vtkPolyData):
        self.pd = polydata
        self.base_pts = numpy_support.vtk_to_numpy(polydata.GetPoints().GetData()).copy()
        self.work_pts = self.base_pts.copy()

        x = self.base_pts[:, 0]
        y = self.base_pts[:, 1]
        # Masks matching V1.3 08A exact coordinates:
        # Carriage + upper witness pointer: X in [31.2, 41.5], Y in [26.8, 37.8]
        self.m_car = (x >= 31.2) & (x <= 41.5) & (y >= 26.8) & (y <= 37.8)
        # Parallelogram blades: X in [31.2, 41.5], Y in (37.6, 53.6)
        self.m_para = (x >= 31.2) & (x <= 41.5) & (y > 37.6) & (y < 53.6)
        # Coupling tension link: X in (20.75, 31.65), Y in [32.3, 33.7]
        self.m_link = (x > 20.75) & (x < 31.65) & (y >= 32.3) & (y <= 33.7)
        # Bell-crank lever + hub: (lever_in X[-38..19.4] Y[13.5..22.2]) OR (lever_out+hub X[17.4..20.85] Y[18.2..35.2])
        self.m_lever = (
            ((x >= -38.0) & (x <= 19.5) & (y >= 13.5) & (y <= 22.3)) |
            ((x >= 17.4) & (x <= 20.85) & (y >= 18.2) & (y <= 35.2))
        )
        # Vertical V-pivot blade: X in [19.4, 20.6], Y in (6.2, 18.25)
        self.m_piv_v = (x >= 19.4) & (x <= 20.6) & (y > 6.2) & (y < 18.25)
        # Horizontal V-pivot blade: X in (20.75, 32.8), Y in [18.4, 19.6]
        self.m_piv_h = (x > 20.75) & (x < 32.8) & (y >= 18.4) & (y <= 19.6)

    def apply_deflection(self, dx_left_mm: float):
        """dx_left_mm >= 0 moves carriage LEFT (-X) by dx_left_mm from relaxed (+0.40 -> -0.40 is dx=0..0.80)."""
        p = self.work_pts
        p[:] = self.base_pts
        if abs(dx_left_mm) < 1e-6:
            self._commit()
            return

        ox, oy = 20.0, 19.0
        L_out = 14.0
        theta = dx_left_mm / L_out   # CCW positive rotation (rad)
        ct, st = math.cos(theta), math.sin(theta)
        dy_para = -0.6 * (dx_left_mm ** 2) / 16.0

        # 1. Rigid carriage & moving zero-witness pointer
        p[self.m_car, 0] -= dx_left_mm
        p[self.m_car, 1] += dy_para

        # 2. Parallelogram blades (cubic S-bend from header Y=53.6 fixed to carriage Y=37.6)
        if np.any(self.m_para):
            u = np.clip((53.6 - self.base_pts[self.m_para, 1]) / 16.0, 0.0, 1.0)
            s = u * u * (3.0 - 2.0 * u)
            p[self.m_para, 0] -= dx_left_mm * s
            p[self.m_para, 1] += dy_para * s

        # 3. Rigid bell-crank lever rotating CCW about O=(20.0, 19.0)
        if np.any(self.m_lever):
            rx = self.base_pts[self.m_lever, 0] - ox
            ry = self.base_pts[self.m_lever, 1] - oy
            p[self.m_lever, 0] = ox + rx * ct - ry * st
            p[self.m_lever, 1] = oy + rx * st + ry * ct

        # 4. Coupling link (smoothly connects rotated lever_out @ X=20.75 to translated carriage @ X=31.65)
        if np.any(self.m_link):
            u = np.clip((self.base_pts[self.m_link, 0] - 20.75) / 10.90, 0.0, 1.0)
            p[self.m_link, 0] -= dx_left_mm
            # Smooth slope transition from rotated lever end to horizontal carriage end
            rx0 = 20.75 - ox
            ry0 = self.base_pts[self.m_link, 1] - oy
            dy_left = (rx0 * st + ry0 * ct) - ry0
            p[self.m_link, 1] += dy_left * ((1.0 - u) ** 2) + dy_para * (u ** 2)

        # 5. V-Pivot blades (smooth clamped-rotated cubic deflection)
        if np.any(self.m_piv_v):
            u = np.clip((self.base_pts[self.m_piv_v, 1] - 6.2) / 12.05, 0.0, 1.0)
            # Tip at Y=18.25 moves right by +0.75*theta while tilting left by -theta
            p[self.m_piv_v, 0] += (0.75 * theta) * (u ** 2) * (3.0 - 2.0 * u) - 12.05 * theta * (u ** 2) * (1.0 - u) * 0.35

        if np.any(self.m_piv_h):
            u = np.clip((32.8 - self.base_pts[self.m_piv_h, 0]) / 12.05, 0.0, 1.0)
            p[self.m_piv_h, 1] += (0.75 * theta) * (u ** 2) * (3.0 - 2.0 * u) - 12.05 * theta * (u ** 2) * (1.0 - u) * 0.35

        self._commit()

    def _commit(self):
        arr = numpy_support.numpy_to_vtk(self.work_pts, deep=True)
        self.pd.GetPoints().SetData(arr)
        self.pd.GetPoints().Modified()
        self.pd.Modified()


# ==============================================================================
# LUXURY CINEMA SUBTITLE + MINIMALIST ENGINEERING HUD COMPOSITOR (1920x1080)
# ==============================================================================
class CinemaHUDCompositor:
    def __init__(self, width: int = 1920, height: int = 1080):
        self.W = width
        self.H = height
        self.f_title_big = ImageFont.truetype(str(FONT_SANS), 58)
        self.f_title_sub = ImageFont.truetype(str(FONT_SANS), 24)
        self.f_chapter = ImageFont.truetype(str(FONT_SANS), 23)
        self.f_chapter_small = ImageFont.truetype(str(FONT_MONO), 15)
        self.f_subtitle = ImageFont.truetype(str(FONT_SANS), 29)
        self.f_hud_hdr = ImageFont.truetype(str(FONT_MONO_BOLD), 16)
        self.f_hud_val = ImageFont.truetype(str(FONT_MONO), 18)
        self.f_callout = ImageFont.truetype(str(FONT_SANS), 18)

        # Precompute subtle cinematic radial vignette overlay (RGBA)
        yy, xx = np.mgrid[0:height, 0:width].astype(np.float32)
        nx = (xx / width - 0.5) * 2.0
        ny = (yy / height - 0.5) * 2.0
        r2 = nx * nx * 0.85 + ny * ny * 1.15
        vig = np.clip((r2 - 0.55) / 1.15, 0.0, 1.0) ** 1.5
        alpha = np.clip(vig * 130.0, 0, 140).astype(np.uint8)
        vig_rgba = np.zeros((height, width, 4), dtype=np.uint8)
        vig_rgba[:, :, 0] = 6
        vig_rgba[:, :, 1] = 8
        vig_rgba[:, :, 2] = 12
        vig_rgba[:, :, 3] = alpha
        self.vignette_img = Image.fromarray(vig_rgba, mode="RGBA")

    def composite(
        self,
        rgb_np: np.ndarray,
        progress: float,
        chapter_tag: str = "",
        chapter_title: str = "",
        subtitle: str = "",
        subtitle_alpha: float = 1.0,
        telemetry_title: str = "",
        telemetry_lines=None,
        accent_rgb=(56, 189, 248),
        hero_title_alpha: float = 0.0,
        end_slate_alpha: float = 0.0,
        callouts=None,
    ) -> np.ndarray:
        base = Image.fromarray(rgb_np, mode="RGB").convert("RGBA")
        base = Image.alpha_composite(base, self.vignette_img)

        overlay = Image.new("RGBA", (self.W, self.H), (0, 0, 0, 0))
        d = ImageDraw.Draw(overlay)

        # Subtle cinema top/bottom thin framing gradient bars
        bar_h = 54
        d.rectangle([0, 0, self.W, bar_h], fill=(7, 9, 14, 155))
        d.rectangle([0, self.H - 118, self.W, self.H], fill=(7, 9, 14, 175))
        d.line([0, bar_h, self.W, bar_h], fill=(255, 255, 255, 26), width=1)
        d.line([0, self.H - 118, self.W, self.H - 118], fill=(255, 255, 255, 24), width=1)

        # Top bar brand mark (left) + spec signature (right)
        d.text((48, 17), "MI50-R45-CLAMP  V1.3", font=self.f_hud_hdr, fill=(228, 234, 242, 225))
        d.text((self.W - 48, 18), "0.65 MM PITCH  ·  TRUE 0.4 MM ZERO-SUPPORT FDM", font=self.f_chapter_small, fill=(148, 163, 184, 200), anchor="ra")

        # Chapter badge (top-left below top bar)
        if chapter_title:
            x0, y0 = 48, 78
            d.rectangle([x0, y0 + 2, x0 + 4, y0 + 46], fill=(*accent_rgb, 240))
            d.text((x0 + 18, y0), chapter_tag, font=self.f_chapter_small, fill=(*accent_rgb, 235))
            d.text((x0 + 18, y0 + 20), chapter_title, font=self.f_chapter, fill=(244, 247, 252, 245))

        # Minimalist frosted telemetry card (top-right below top bar — generous 476 px width!)
        if telemetry_lines:
            card_w = 476
            card_h = 40 + len(telemetry_lines) * 30 + 14
            cx1 = self.W - 48
            cx0 = cx1 - card_w
            cy0 = 78
            cy1 = cy0 + card_h
            d.rounded_rectangle([cx0, cy0, cx1, cy1], radius=8, fill=(10, 14, 22, 198), outline=(255, 255, 255, 42), width=1)
            d.line([cx0 + 18, cy0 + 36, cx1 - 18, cy0 + 36], fill=(*accent_rgb, 120), width=1)
            d.text((cx0 + 18, cy0 + 11), telemetry_title, font=self.f_hud_hdr, fill=(*accent_rgb, 245))
            for i, (k, v) in enumerate(telemetry_lines):
                yy = cy0 + 47 + i * 30
                d.text((cx0 + 18, yy), k, font=self.f_chapter_small, fill=(148, 163, 184, 235))
                d.text((cx1 - 18, yy - 1), v, font=self.f_hud_val, fill=(246, 248, 252, 250), anchor="ra")

        # Optional minimalist 2D leader callouts (clean pill backdrop so labels never clash with geometry!)
        if callouts:
            for (px, py, tx, ty, label, a) in callouts:
                al = int(240 * max(0.0, min(1.0, a)))
                if al < 8:
                    continue
                d.ellipse([px - 4, py - 4, px + 4, py + 4], fill=(*accent_rgb, al))
                d.line([(px, py), (tx, ty)], fill=(220, 230, 245, int(al * 0.78)), width=1)
                anchor = "la" if tx >= px else "ra"
                dx_t = 10 if tx >= px else -10
                bbox = d.textbbox((tx + dx_t, ty - 10), label, font=self.f_callout, anchor=anchor)
                d.rounded_rectangle([bbox[0] - 8, bbox[1] - 4, bbox[2] + 8, bbox[3] + 5], radius=4, fill=(10, 14, 22, int(al * 0.78)), outline=(*accent_rgb, int(al * 0.55)), width=1)
                d.text((tx + dx_t, ty - 10), label, font=self.f_callout, fill=(242, 246, 252, al), anchor=anchor)

        # Opening hero title overlay (positioned cleanly in upper obsidian studio sky!)
        if hero_title_alpha > 0.01:
            al = int(255 * smoothstep(hero_title_alpha))
            cy = 148
            d.text((self.W // 2, cy), "MI50-R45-CLAMP  V1.3", font=self.f_title_big, fill=(248, 250, 252, al), anchor="mm")
            d.line([self.W // 2 - 220, cy + 38, self.W // 2 + 220, cy + 38], fill=(*accent_rgb, int(al * 0.88)), width=2)
            d.text((self.W // 2, cy + 64), "PRECISION 230-PIN xGMI ALIGNMENT & CLAMPING ARCHITECTURE", font=self.f_title_sub, fill=(203, 213, 225, int(al * 0.94)), anchor="mm")

        # End slate overlay
        if end_slate_alpha > 0.01:
            al = int(255 * smoothstep(end_slate_alpha))
            d.rectangle([0, 0, self.W, self.H], fill=(6, 8, 13, int(al * 0.58)))
            cy = self.H // 2 - 25
            d.text((self.W // 2, cy), "MI50-R45-CLAMP  V1.3", font=self.f_title_big, fill=(248, 250, 252, al), anchor="mm")
            d.line([self.W // 2 - 260, cy + 44, self.W // 2 + 260, cy + 44], fill=(*accent_rgb, int(al * 0.85)), width=2)
            d.text((self.W // 2, cy + 78), "18 ZERO-SUPPORT FDM PARTS  ·  4× 304 STEEL SPINES  ·  0.025 MM X / 0.0625 MM Z RESOLUTION", font=self.f_title_sub, fill=(203, 213, 225, int(al * 0.92)), anchor="mm")

        # English Cinema Subtitle (clean centered typography in bottom safe bar)
        if subtitle and subtitle_alpha > 0.02:
            al = int(250 * smoothstep(subtitle_alpha))
            sy = self.H - 62
            # Subtle soft shadow for broadcast-grade legibility
            d.text((self.W // 2 + 1, sy + 2), subtitle, font=self.f_subtitle, fill=(0, 0, 0, int(al * 0.85)), anchor="mm")
            d.text((self.W // 2, sy), subtitle, font=self.f_subtitle, fill=(246, 248, 252, al), anchor="mm")

        # Ultra-thin bottom progress hairline
        pw = int(self.W * max(0.0, min(1.0, progress)))
        d.rectangle([0, self.H - 3, self.W, self.H], fill=(255, 255, 255, 22))
        if pw > 0:
            d.rectangle([0, self.H - 3, pw, self.H], fill=(*accent_rgb, 230))

        out = Image.alpha_composite(base, overlay).convert("RGB")
        return np.asarray(out, dtype=np.uint8)

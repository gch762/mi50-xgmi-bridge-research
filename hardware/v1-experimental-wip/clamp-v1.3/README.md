# MI50 Rev 4.5 Dual-Mode FPC Clamp (`MI50-R45-CLAMP-V1.3` — True 0.4 mm Zero-Support FDM)

[English](#english) | [简体中文](#简体中文) · [Why FPC & Reliability Analysis](../../../docs/FPC_RATIONALE_AND_RELIABILITY.md) · [Back to V1 WIP README](../README.md)

> **Status (`2027-01-02`): `CAD & Slicer Verified · Print Pending · Unpowered / Untested`.**  
> Zero SLA, zero CNC machining, zero slicer supports — designed purely for a `0.4 mm` FDM nozzle (`~188.2 g` PETG) plus ~¥27–30 of commodity DIN M3 hardware & `3 × 10 × 100 mm` 304 stainless steel flat bars. **Do NOT use this clamped fixture for permanent 25 Gbps production builds** — see [`docs/FPC_RATIONALE_AND_RELIABILITY.md`](../../../docs/FPC_RATIONALE_AND_RELIABILITY.md).

---

## Downloads & Assets

- **Pre-release (`v0.2.0-clamp-v1.3-wip`):** [STL 18-part ZIP + Dual/Single-Card STEP Assemblies + 1080p Exploded Demo MP4 + `SHA256SUMS.txt`](https://github.com/gch762/mi50-xgmi-bridge-research/releases/tag/v0.2.0-clamp-v1.3-wip)
- **In this directory:**
  - [`BOM_V13.csv`](BOM_V13.csv) — generic commodity hardware BOM (single-card & dual-card `P = 24.0 mm` modes)
  - [`engineering_audit_v13.json`](engineering_audit_v13.json) — exact Euler-Bernoulli flexure, 5:1 wedge, steel-spine bow, U-bend, and contact-stub checks
  - [`brep_and_fdm_audit_v13.json`](brep_and_fdm_audit_v13.json) — OpenCASCADE `48/26`-solid interference, `4/4` full-stroke kinematic checks, and strict 18-STL layer-by-layer slicer audit
  - [`clamp_manifest_v13.json`](clamp_manifest_v13.json) — part-level dimensions, masses, and bounding boxes
  - [`scripts/`](scripts/) — parametric CadQuery source (`P_CARD_PITCH` / `T_CARD` single source of truth), verification scripts, and renderers (`CERN-OHL-W-2.0`)

---

## English

### Verified Metrics (`V1.3`, CAD & Slicer Audit Only — Print Pending)

- **Dual-card assembly (`MI50_R45_DualCard_Clamp_V13_P24.step`):** `48/48` valid solids, **`0` static clashes**, **`4/4` full-stroke kinematic checks `0.0000 mm³` PASS** (`09A/09B` `dy = ±2.5 / dx = ∓0.5 mm`, `08B/08C` `dx = -0.4 / -0.8 mm`). Clearances: VRM `+0.5000 mm`, SMD `+1.2369 mm`, `MT31` `+3.5249 mm`, inner/outer FPC arch gap `+1.4888 mm`.
- **Single-card assembly (`MI50_R45_SingleCard_Clamp_V13.step`):** `26/26` valid solids, **`0` static clashes**, VRM `+0.5000 mm`, SMD `+1.4000 mm`.
- **18 pre-oriented STLs (strict slicer audit):** **`18/18` watertight**, `0` floating islands, `0` mid-air holes, `0` unsupported cantilevers; `11/18` parts `0.00%` overhang `>48°` (remaining 7: `0.40%–1.57%` short enclosed sacrificial bridges). Total dual-mode kit ≈ **`188.2 g` PETG** (single-card ≈ `92 g`).
- **Outer 4:1 true-vertex V-pivot flexure (`08A`, exact Euler-Bernoulli):** `0.0290 mm` per `1/4` turn (`0.0145 mm` per `1/8` turn), `±0.40 mm` stroke; max strains `0.797%` (parallel) / `0.881%` (V-pivot) / **`0.891%` (coupling link)** vs. `2.2%` PETG yield → **`SF = 2.47×`**.
- **Inner 5:1 oblique-cam wedge (`09A + 09B + 04F`):** `11.31°` self-locking oblique cam, `0.025 mm` per `1/4` turn, `±0.50 mm` stroke; `1.80 mm` open FPC slot grips `0.20 mm` FPC via two `2.0 × 2.0 × 4.0 mm` solid silicone strips (~20% compression).
- **Anti-bow steel spines:** dual `3 × 10 × 100 mm` 304 flat bars per side limit center bow at `57.5 N/side` to **`5.29 µm`** (`128.5×` stiffer than plain PETG).

### Key Print Rules (`0.4 mm` Nozzle, Supports = OFF)

- **Print `07_FDM_Fit_Calibration_Coupon.stl` FIRST** (15 min) before committing to the full set.
- **Line width & walls:** `0.425 mm` outer/inner wall + **Arachne** generator so all `0.85 mm` flexure blades print as exactly 2 gap-free continuous perimeters; `4` walls, `35–40% Gyroid` infill.
- **Layer height:** `0.16 mm` for structural parts; **`0.12 mm`** for precision small parts (`02A/02B`, `04B–F`, `08B/C`, `09A/09B`).
- **Bed adhesion:** add a `5 mm` outer Brim on tall narrow `06_Card_Pitch_Standoff_P24.stl`; enable `0.15 mm` elephant-foot compensation.
- **Material:** **PETG** for cold-bench bring-up; switch structural load-bearing parts (`01/04/06`) to **ABS / ASA / PETG-CF** for sustained warm runs (never brittle PLA).
- **Consistent fastener specs corrected in this public edition:** `5× M3×16` Z-axis jackscrews per jaw (`14.4 mm` thickened beam; `10` dual / `5` single), `2× M3×70` main dual-card tie-bolts (`64.0 mm` stack), `Ø1.30 mm` drill-shank coaxial pin (`Y = -2.60`) and `Ø1.25 mm` card-only lock pin (`Y = -5.25`).

### Post-Print Prep & Safety Notes

1. Poke out the **`0.20 mm` single-layer sacrificial bridge membranes** inside the bottom hex nut pockets of `01` (×2), `03` (×2), and `08A` (×1).
2. Hand-ream pin holes on `01`/`03`/`04` with `Ø1.30 / Ø1.35 mm` twist drills; **always insert the smooth drill shank — never the fluted cutting tip — into GPU card notches**.
3. **Zero-point alignment (`08A`):** turn the top `M3×20` screw ~`3.2` turns CW from relaxed print state until the opposing triangular witness tips line up (`0.00 mm` nominal, `±0.40 mm` zero-backlash stroke).
4. **Tightening & continuity:** tighten the 5× `M3×16` Z-jackscrews center-outward (`1/8` turn = `0.0625 mm`/step). Check continuity in **`Ω` mode (`≤ 2.0 Ω`, never buzzer mode!)**. After locking Z-screws, **back off `08B/C` pinch screws and `08A` X-screw** to relieve long-term polymer creep.

---

## 简体中文

### 一、通用五金 BOM 摘要（五金约 **¥27–30** + PETG/ABS `188.2 g`）

机读明细见 [`BOM_V13.csv`](BOM_V13.csv)（已去除平台搜词与本地路径，全部为 DIN / 工业通用标准件）：

- **304 不锈钢扁钢** `3 × 10 × 100 mm` ×4 根（插入 `01/03` `45°` 尖顶防弯槽，中拱 `5.29 µm`；6061 铝条可替但挠度 `14.81 µm`）
- **HSS 麻花钻头（取光滑柄端）**：`Ø1.30 mm` ×2（同轴锁 + 铰通孔）、`Ø1.25 mm` ×1（`Y = -5.25` 副孔锁卡调 FPC）、`Ø1.35 mm` ×1（备选铰孔）
- **实心工业硅胶板（禁海绵！）**：厚 `2.0 mm`、Shore `65A–70A`、`100 × 100 mm` ×1 张（裁压条 `2.9 × 49.0 / 26.4 mm` + 2 条 `2.0 × 2.0 × 4.0 mm` 塞入 `09B` 夹内片 + `08B/C` 螺丝尖垫片）
- **304 内六角杯头螺丝（DIN 912）**：`M3×10`（单 2 / 双 4）、`M3×12`（单 1 / 双 2）、**`M3×16`**（单 7 / 双 14：每侧 5 颗 Z 顶丝 + `08A` 安装）、`M3×20`（单 1 / 双 3：`08A` 与 `09A` 丝杠）、`M3×30`（双 2：`MT31`）、`M3×45`（单 2）、**`M3×70`**（双 2：双卡 `P = 24.0 mm` 总厚 `64.0 mm`）
- **M3 六角螺母（DIN 934, `AF 5.5`）** 单 13 / 双 28 + **M3 平垫片（DIN 125）** 单 4 / 双 9 + `2.5 mm` 内六角扳手

### 二、18 份零支撑预摆位 STL 清单（Pre-release 下载）

全部 18 份 `.stl` 经逐层切片核验：**`18/18` 水密、`0` 浮空岛、`0` 空中画圆、`0` 无支撑悬臂、`Z_min = 0.00 mm`，Supports = OFF**：

| STL 文件 | 打印量 | 打印尺寸 (mm) | 单件 PETG | `>48°` 悬垂 | 切片/装配提示 |
|---|---:|---|---:|---:|---|
| **`07_FDM_Fit_Calibration_Coupon.stl`** | **先打 ×1** | `76.0 × 30.0 × 5.2` | 12.14 g | `1.38%` | **首发 15 分钟测试片**（销孔/牺牲桥/扁钢槽/`0.85 mm` 弹片/`1.8`/`1.2 mm` 槽） |
| `01_Outer_Jaw_Beam.stl` | 单×1 / 双×2 | `110.9 × 16.8 × 14.4` | 16.39 g | `1.49%` | `0.16 mm`；捅穿底部 2 处 `0.20 mm` 牺牲桥膜 |
| `02A_Floating_Shoe_Long75.stl` | 单×1 / 双×2 | `49.85 × 5.3 × 6.8` | 2.11 g | `1.18%` | `0.12 mm`；`1.10 mm` 开口 U 槽 + `45°` 锥坑 |
| `02B_Floating_Shoe_Short40.stl` | 单×1 / 双×2 | `27.2 × 5.3 × 6.8` | 1.14 g | `1.22%` | `0.12 mm`；同上 |
| `03_SingleCard_Anvil_Backplate.stl` | 单×1 | `101.6 × 23.0 × 15.6` | 31.10 g | `1.57%` | `0.16 mm`；捅穿底部 2 处 `0.20 mm` 牺牲桥膜 |
| `04_DualCard_CenterCore_P24.stl` | 双×1 | `104.1 × 21.4 × 33.7` | 55.61 g | `0.00%` | `0.16 mm`；开口 U 塔 + `45°` 斜面 |
| `04F_Wedge_Tower_Cap.stl` | 双×1 | `13.7 × 12.8 × 9.1` | 0.77 g | `0.00%` | `0.12 mm`；`45°` 滑入燕尾盖 + `09B` 上导轨 |
| `04B_End_Datum_Spacer_C0_Left.stl` | ×1 | `11.7 × 10.0 × 6.9` | 0.35 g | `0.00%` | `0.12 mm`；1 刻槽，水滴 M3 孔 |
| `04C_End_Datum_Spacer_C0_Right.stl` | ×1 | `13.5 × 10.0 × 6.9` | 0.41 g | `0.00%` | `0.12 mm`；1 刻槽，水滴 M3 孔 |
| `04D_End_Datum_Spacer_C1_Left.stl` | 双×1 | `11.7 × 10.0 × 6.9` | 0.34 g | `0.00%` | `0.12 mm`；2 刻槽，水滴 M3 孔 |
| `04E_End_Datum_Spacer_C1_Right.stl` | 双×1 | `13.5 × 10.0 × 6.9` | 0.40 g | `0.00%` | `0.12 mm`；2 刻槽，水滴 M3 孔 |
| `05_ZIF_PA_PB_Cradle_42deg.stl` | 单×1 / 双×1–2 | `24.49 × 21.6 × 35.0` | 4.66 g | `0.00%` | `0.16 mm`；42° `PA`/`PB` 探针托架 |
| `06_Card_Pitch_Standoff_P24.stl` | 双×2 | `8.66 × 7.5 × 22.4` | 1.13 g | `0.00%` | `0.16 mm`；**加 `5 mm` 外裙边 Brim 防倒** |
| `08A_Flexure_XStage_Outer.stl` | 单×1 / 双×2 | `88.5 × 63.0 × 8.0` | 17.31 g | `0.40%` | `0.16 mm` + **Arachne `0.425 mm`**；捅穿滑块底牺牲桥 |
| `08B_Gripper_Arm_C0.stl` | 单/双×1 | `23.35 × 33.6 × 14.3` | 2.37 g | `1.14%` | `0.12 mm`；`1.20 mm` 大开口 C 槽 |
| `08C_Gripper_Arm_C1.stl` | 双×1 | `23.35 × 33.6 × 14.3` | 2.37 g | `1.14%` | `0.12 mm`；`08B` Z 向镜像 |
| `09A_Inner_Wedge_Actuator.stl` | 双×1 | `13.45 × 9.8 × 10.0` | 1.12 g | `0.00%` | `0.12 mm`；顶开口螺母槽（`1.225 mm` 壁） |
| `09B_Inner_FPC_Gripper_Slider.stl` | 双×1 | `8.55 × 24.7 × 4.2` | 0.36 g | `0.00%` | `0.12 mm`；`1.80 mm` 硅胶楔夹槽 |

### 三、关键参数与许可说明

- **装夹顺序与关键核验**：① 先捅穿 `01/03/08A` 的 `0.20 mm` 牺牲桥；② 用 `Ø1.30/1.35` 光滑柄轻铰通孔（严禁刃端插显卡缺口）；③ 模式 B 时 `Ø1.25` 插 `Y = -5.25` 副孔释放 FPC → 调 `08A` 对尖归零（顺时针约 `3.2` 圈，`1/4` 圈 = `0.0290 mm`）及 `09A` 5:1 斜凸轮（`1/4` 圈 = `0.025 mm`）→ ④ 由中间向两边每步 `1/8` 圈（`0.0625 mm`）拧紧 5 颗 `M3×16` Z 顶丝 → ⑤ 用万用表 **`Ω` 档（≤ 2.0 Ω，禁蜂鸣档）**测通断与相邻绝缘；⑥ 锁定后轻退 `08B/C` 与 `08A` X 丝杠卸除蠕变应力。
- **本公开版已统一修正的细节**：Z 顶丝统一 `M3×16`、`08A` 真实最低安全系数统一 `0.891% / SF = 2.47×`、双卡端头拉杆统一 `M3×70`、同轴定位销标明 `Ø1.30` / 卡专用释放销标明 `Ø1.25`。
- **许可协议**：文档与 BOM 表 **`CC-BY-SA-4.0`**；CAD/STL/STEP 与 `scripts/` **`CERN-OHL-W-2.0`**。

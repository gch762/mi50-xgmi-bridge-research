# MI50 xGMI (230-Pin) KiCad 9 Reference Starter Kit

[English](#english) | [简体中文](#简体中文) · [Back to README](../README.md) · [Connector Spec](../docs/CONNECTOR.md)

> **Status: Stage 0 Reference Pre-Release (`v0.1.0-reference`) — UNWIRED Skeletons, DO NOT Blind-Fab.**
> Every contact number, electrical class, and Rev. 6 footprint dimension comes from first-hand measurements on one owned MI50 (`215-0914174`) and an audit of Amphenol drawing `C SET02302310101X` rev. 6 against the official AP214 STEP model ([Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4)). High-speed inter-GPU lanes are **intentionally unwired** until factory `102-D24403` / `102-D24401` continuity and `U40`/`U50`/`U60`/`Y40` identities are verified.

---

## English

### Choose a KiCad Starter

Keep the entire `kicad/` folder together when copying any project: all three projects reference the shared symbol library (`MI50_xGMI_Reference.kicad_sym`) and audited Rev. 6 footprint library (`MI50_xGMI.pretty`) via relative `${KIPRJMOD}` paths.

| I need… | Open this project | Included |
| :--- | :--- | :--- |
| Reusable 230-pin symbol + Rev. 6 footprint (1 GPU) | [`1-MI50/MI50_Connector_Starter.kicad_pro`](1-MI50/MI50_Connector_Starter.kicad_pro) | 1× `SET023023101011` (`J1`), all 230 contacts labelled across 6 logical units (`A–F`) |
| Dual-GPU bridge schematic skeleton (2 GPUs) | [`2-MI50/MI50_2GPU_Bridge_Skeleton.kicad_pro`](2-MI50/MI50_2GPU_Bridge_Skeleton.kicad_pro) | 2× `SET023023101011` (`J1`, `J2`), 460 labelled contacts, `40.64 mm` / `20.32 mm` pitch notes & `U40–Y40` placeholder box (**unwired**) |
| 4-GPU Hive Ring planning skeleton (4 GPUs) | [`4-MI50/MI50_4GPU_Ring_Skeleton.kicad_pro`](4-MI50/MI50_4GPU_Ring_Skeleton.kicad_pro) | 4× `SET023023101011` (`J1–J4`), 920 labelled contacts, `0-1-2-3-0` ring & `20.32 mm` (`60.96 mm` wrap) planning notes (**unwired**) |

### Included Shared Libraries

- **Symbol library:** [`MI50_xGMI_Reference.kicad_sym`](MI50_xGMI_Reference.kicad_sym)
  - **`MI50_xGMI_SET023023101011_6Unit`** *(default in starters)* — splits all 230 contacts cleanly across 6 units:
    - **Unit A:** Sideband & isolation zone `k = 1–12` (24 pins: 12 Front odd + 12 Back even)
    - **Unit B / C:** Front Main Array `Class A` — Long `L1–L21` (21 pairs) & Short `S1–S13` (13 pairs)
    - **Unit D / E:** Back Main Array `Class B` — Long `L1–L21` (21 pairs) & Short `S1–S13` (13 pairs)
    - **Unit F:** Remaining 70 Main-Array GND contacts (+12 GND in Unit A = **82 GND total**)
  - **`MI50_xGMI_SET023023101011_SingleUnit`** — compact single-block 230-pin alternative (Front odd `1–229` left, Back even `2–230` right, visual notch gap between `149/150` and `151/152`).
- **Footprint library:** [`MI50_xGMI.pretty/Amphenol_SET023023101011_230P_Rev6.kicad_mod`](MI50_xGMI.pretty/Amphenol_SET023023101011_230P_Rev6.kicad_mod)
  - Audited against `C SET02302310101X` rev. 6 Sheet 2 (`RECOMMENDED CONNECTOR FOOTPRINT LAYOUT`) & official AP214 STEP:
    - `230 × 0.40 × 1.50 mm` SMD pads, `0.65 mm` pitch, `0.325 mm` front/back stagger, `4.92 mm` outer span (`3.42 mm` row center spacing, `Y = ±1.710 mm`).
    - Same-face key gap `3.925 mm` (`Pin 149 = +1.800`, `Pin 151 = -2.125`; `Pin 150 = +2.125`, `Pin 152 = -1.800`).
    - Three round NPTH locating pegs: Center Datum A `Ø1.25 mm` `(0, 0)`, Left `Ø2.15 mm` `(-34.05, 0)`, Right `Ø1.35 mm` `(+52.50, +1.00)`.
    - Right mechanical hold-down SMD pad: `2.70 × 3.60 mm` at `(+55.35, 0)` (`X = 54.00–56.70 mm`).
    - *(Check whether a post-rev. 6 production drawing exists before final manufacturing fab.)*

### Open Blockers Before Routing a High-Speed Bridge

1. **Lane order / swizzle & `68 vs. 64` pairs:** Candidate pairs are labelled `SIG_A`/`SIG_B` (polarity `P/N` and Link 0/1 boundary unverified).
2. **Series AC coupling:** Location of `0201` series caps (bridge backside vs. DC direct) is unverified.
3. **Active bridge circuitry (`U40`/`U50`/`U60`/`Y40`):** Factory black `102-D24401` carries a populated left-side IC cluster beside `k = 1–12` (top unverified `U50` hypothesis: `NB3N51054` / `841S104` 100 MHz clock generator, I²C `0x69`). Do **not** assume a passive 25 Gbps bridge will train.

### Offline Reading & Reproducibility

- Standalone Excel workbook: [`workbook/MI50-xGMI-230P-Reference.xlsx`](../workbook/MI50-xGMI-230P-Reference.xlsx)
- Print/Dark vector PDFs & packaged Release ZIP (`SHA256SUMS.txt`): see [GitHub Releases](https://github.com/gch762/mi50-xgmi-bridge-research/releases)
- Regenerate all KiCad starter files deterministically from `pinout_230.csv`: `python tools/build_kicad_starter.py`

### License

All KiCad libraries, schematics, and starter projects under `kicad/` are licensed under **CERN-OHL-W-2.0**. Underlying Stage 0 measurement CSVs (`pinout_230.csv`, `docs/pairs.csv`) remain under **CC-BY-SA-4.0**.

---

## 简体中文

### 选择 KiCad 9 起步工程

复制任意子工程时请**保留整个 `kicad/` 目录结构**：三个工程均通过相对路径 `${KIPRJMOD}` 共享同一套符号库（`MI50_xGMI_Reference.kicad_sym`）和 Rev. 6 核定封装库（`MI50_xGMI.pretty`）。

| 我需要…… | 打开这个工程 | 包含内容 |
| :--- | :--- | :--- |
| 单卡 230 脚复用符号 + Rev. 6 精确封装 | [`1-MI50/MI50_Connector_Starter.kicad_pro`](1-MI50/MI50_Connector_Starter.kicad_pro) | 1 颗 `SET023023101011`（`J1`），全 230 脚按 6 个逻辑单元（`A–F`）清晰标注 |
| 双卡桥接原理图空骨架（2 卡） | [`2-MI50/MI50_2GPU_Bridge_Skeleton.kicad_pro`](2-MI50/MI50_2GPU_Bridge_Skeleton.kicad_pro) | 2 颗 `SET023023101011`（`J1`/`J2`），460 脚已标号，含 `40.64 / 20.32 mm` 卡距说明与 `U40–Y40` 占位框（**故意未连线**） |
| 4 卡 Hive Ring 拓扑规划空骨架（4 卡） | [`4-MI50/MI50_4GPU_Ring_Skeleton.kicad_pro`](4-MI50/MI50_4GPU_Ring_Skeleton.kicad_pro) | 4 颗 `SET023023101011`（`J1–J4`），920 脚已标号，含 `0-1-2-3-0` 环形与 `20.32 mm`（回环 `60.96 mm`）规划标注（**故意未连线**） |

### 核定封装关键参数（`Amphenol_SET023023101011_230P_Rev6`）

依据 `C SET02302310101X` Rev. 6 第 2 页并与官方 STEP 交叉核对（[Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4)）：
- `230` 信号焊盘：`0.40 × 1.50 mm`、`0.65 mm` 间距、正反错位 `0.325 mm`、外跨 `4.92 mm`（行中心距 `3.42 mm`，`Y = ±1.710 mm`）；跨缺口同面中心距 `3.925 mm`。
- `3` 个圆形 NPTH 定位孔：中心基准 A `Ø1.25 mm` `(0, 0)`、左孔 `Ø2.15 mm` `(-34.05, 0)`、右孔 `Ø1.35 mm` `(+52.50, +1.00)`。
- 右侧机械固定焊盘：`2.70 × 3.60 mm` 位于 `(+55.35, 0)`（`X = 54.00–56.70 mm`）。
- **切勿直接投产**：高速线序/`68 vs 64`、串联 AC 电容位置及 `U40/U50/U60/Y40`（`NB3N51054` / `0x69` 待验证假设）尚未实测闭环，本套件为 **Stage 0 参考骨架**。

### 离线文档与许可

- 离线 Excel 总表：[`workbook/MI50-xGMI-230P-Reference.xlsx`](../workbook/MI50-xGMI-230P-Reference.xlsx)
- 离线矢量 PDF（浅色打印版 / 暗色阅读版 / 封装尺寸图）与一键下载压缩包见 [GitHub Releases](https://github.com/gch762/mi50-xgmi-bridge-research/releases)。
- `kicad/` 目录下全部 KiCad 库与原理图采用 **CERN-OHL-W-2.0** 开源硬件许可。

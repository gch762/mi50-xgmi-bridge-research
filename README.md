# AMD Instinct MI50 xGMI (230-pin) Bridge Research

[English](README.md) | [简体中文](README.zh-CN.md) · **`Stage 0 Complete · WIP`** · **`230 pins`** · **`82 GND / 68 candidate pairs`** · **`CC-BY-SA-4.0`** · [**`Help Wanted`**](https://github.com/gch762/mi50-xgmi-bridge-research/issues)

Open, measurement-based reverse-engineering notes and a full 230-pin power-off electrical map for the AMD Instinct MI50 (`Vega 20`, `gfx906`, PCB `109-D16387-10_02`) top-edge xGMI / Infinity Fabric Link connector — aiming at an open 6-layer KiCad bridge replacing the rare factory `102-D24403` / `102-D24401`.

![Schematic overview of MI50 edge contact classes](docs/images/mi50-230p-overview.svg)

*Power-off electrical classification from [`pinout_230.csv`](pinout_230.csv). Illustrative index axis only (not a fabrication drawing); signal functions, lane ordering, and polarity remain unverified.*

---

## Start With What You Need

| I want to… | Start here |
| :--- | :--- |
| **Read a 1-page engineering summary (completed vs. open)** | [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md) · [`docs/TEST_PLAN.md`](docs/TEST_PLAN.md) |
| **Download the `v0.1.0-reference` KiCad 9 starter kit + offline PDFs** | [**GitHub Releases**](https://github.com/gch762/mi50-xgmi-bridge-research/releases) · [`kicad/README.md`](kicad/README.md) · [`workbook/MI50-xGMI-230P-Reference.xlsx`](workbook/MI50-xGMI-230P-Reference.xlsx) |
| Download raw 230-pin diode & resistance readings | [`pinout_230.csv`](pinout_230.csv) (231 rows) |
| Capture a schematic symbol for the 68 candidate pairs | [`docs/pairs.csv`](docs/pairs.csv) · [`docs/NETS.md`](docs/NETS.md) |
| Inspect the 12 sideband pins (`k = 1–12`, measured only) | [`docs/SIDEBAND.md`](docs/SIDEBAND.md) |
| Browse `Ctrl+F` searchable vector pin maps | [Pins 1–58](docs/pinmap-001-058.svg) · [59–116](docs/pinmap-059-116.svg) · [117–174](docs/pinmap-117-174.svg) · [175–230](docs/pinmap-175-230.svg) · [GitHub Pages](https://gch762.github.io/mi50-xgmi-bridge-research/#pinmaps) |
| Check `SET023023101011` connector & rev. 6 footprint specs | [`docs/CONNECTOR.md`](docs/CONNECTOR.md) |
| Read unverified `U40`/`U50`/`U60`/`Y40` hypotheses & blockers | [`docs/HYPOTHESES.md`](docs/HYPOTHESES.md) |
| Review the WIP V1 test rig, **why FPC**, reliability & V1.3 clamp *(do not fab)* | [`docs/FPC_RATIONALE_AND_RELIABILITY.md`](docs/FPC_RATIONALE_AND_RELIABILITY.md) · [`hardware/v1-experimental-wip/clamp-v1.3/README.md`](hardware/v1-experimental-wip/clamp-v1.3/README.md) · [`hardware/v1-experimental-wip/README.md`](hardware/v1-experimental-wip/README.md) |
| Read the FAQ or revision history | [`docs/FAQ.md`](docs/FAQ.md) · [`CHANGELOG.md`](CHANGELOG.md) |
| Contribute a photo, continuity check, or correction | [`CONTRIBUTING.md`](CONTRIBUTING.md) · [Submit an Issue](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new/choose) |

---

## Project Status (Completed vs. Pending Verification)

| Phase | Status | Exact Scope |
| :--- | :--- | :--- |
| **Power-off 230-pin map & CAD audit** | **Completed** | 230-pin power-off multimeter readings ([`pinout_230.csv`](pinout_230.csv)), audited `SET023023101011` rev. 6 footprint ([Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4)), [`v0.1.0-reference`](https://github.com/gch762/mi50-xgmi-bridge-research/releases/tag/v0.1.0-reference) KiCad 9 unwired starter kit, ERC-clean `v1_ctrl_testrig` schematic. |
| **V1 test-fixture PCBs (4L FPC + 2L ctrl)** | **In transit** | Prototype probe boards fabricated / in transit — **not yet received, assembled, or powered**. Companion **V1.3** FDM clamp is **CAD & slicer verified (`print pending`)** ([rationale & reliability](docs/FPC_RATIONALE_AND_RELIABILITY.md)). |
| **Power-off bench checks** | **Pending** | Remaining `L8–L21` / `S4–S13` / `k = 1–12` resistance sweeps on card + incoming bare-board continuity (`Ω ≤ 2 Ω`) and mechanical fit verification. |
| **Powered low-speed validation** | **Pending** | Single-card live `V_DC` checks on `k = 1–12` & `Class A/B` bias + passive `I²C` logic-analyzer capture (`0x69` / `0x20–0x27` / `0x70–0x77` / `0x50–0x57` planned). |
| **High-speed 25G bridge & SI** | **Unverified** | Lane order / polarity, `68 vs. 64` pairs, AC coupling location, `U40`/`U50`/`U60`/`Y40` identities, and 25 Gbps link training remain **open**. |

---

## Key Stage 0 Observations (Power-Off Multimeter)

Every value in Stage 0 comes from power-off measurements on one owned MI50 (`215-0914174`). Unmeasured items are explicitly marked `TBD`; unverified hypotheses are kept separate in [`docs/HYPOTHESES.md`](docs/HYPOTHESES.md).

1. **230-pin inventory:** **82 GND** contacts (41 front + 41 back), **136 main-array contacts** grouped into **68 candidate pairs** (34 front + 34 back), and **12 sideband/special contacts** (`k = 1–12`).
2. **Asymmetric front vs. back arrays:** Front pairs (`Class A`) show asymmetric diode drops with a pair-private `~1.55 kΩ` branch; back pairs (`Class B`) show symmetric drops on a `~2.07 kΩ` common network — consistent with the cross-face mating hypothesis (`Card A Front ↔ Card B Back`), pending bridge continuity checks.
3. **Coupling & `68 vs. 64` remain open:** No series xGMI coupling capacitors have been identified on the MI50 card so far (finite power-off readings alone cannot rule out parallel paths), and the difference between `68` candidate pairs (split `21 + 13` by the key notch) and `64` pairs in a two-link, 16-lane hypothesis remains unexplained.

![Representative front and back array readings](docs/images/mi50-array-comparison.svg)

| Class | Pins (count) | Fwd / Rev (V) | Rep. R to GND | Intra-pair / Cross-pair R | Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A (Main Array)** | Front `L1–L21`, `S1–S13` (34 pairs) | `0.397–0.402` / `0.854–0.855` | Red GND: `4.71 kΩ`<br>Blk GND: `33.61 kΩ` | `S1`: `1.54–1.56 kΩ`; cross-pair: `OL` | High-speed bank #1; `L8–L21` / `S4–S13` sweep `TBD` |
| **B (Main Array)** | Back `L1–L21`, `S1–S13` (34 pairs) | `0.271–0.277` / `0.277–0.279` | `2.07 kΩ` (sym.) | Pair `4.69 kΩ`; adj `4.76 kΩ`; across notch `4.79 kΩ` | High-speed bank #2 on shared rail; full sweep `TBD` |
| **A' / A_iso / C / D / E** | Sideband `k = 1–12` (12 non-GND pins) | See [`docs/SIDEBAND.md`](docs/SIDEBAND.md) | Partial (`TBD`) | `A_iso` `40.81 kΩ`; `C` `6.63 kΩ`; `D` `OL/OL` | Measured values only; signal roles unverified |

![Sideband diode readings for k = 1 to 12](docs/images/mi50-sideband-detail.svg)

*Full 12-pin measured table: [`docs/SIDEBAND.md`](docs/SIDEBAND.md). Pin-numbering & probe-polarity conventions: [`docs/CONNECTOR.md`](docs/CONNECTOR.md#measurement-convention--pin-numbering).*

---

## For PCB Designers — KiCad 9 Starter Kit (`v0.1.0-reference`)

Open-and-edit **KiCad 9** connector starter projects (`1-MI50`, `2-MI50` bridge skeleton, `4-MI50` Hive Ring skeleton) with the audited **`SET023023101011` Rev. 6 footprint**, 6-unit & single-unit 230-pin symbols, standalone Excel workbook, and Print/Dark vector PDFs (`CERN-OHL-W-2.0`): [`kicad/README.md`](kicad/README.md) · [Download Release ZIP](https://github.com/gch762/mi50-xgmi-bridge-research/releases).

| Audited `SET023023101011` Rev. 6 Footprint (`0.65 mm`, `75+40`) | 6-Unit KiCad 9 Reference Symbol Preview (Class A Front) |
| :---: | :---: |
| ![Audited SET023023101011 Rev. 6 PCB footprint](docs/images/mi50-set0230-footprint-rev6.png) | ![KiCad 9 6-unit reference symbol preview](docs/images/mi50-kicad-starter-preview.png) |

| Usable now | Do not hard-wire yet |
| :--- | :--- |
| [`kicad/`](kicad/) & [`docs/pairs.csv`](docs/pairs.csv) — audited `SET023023101011` Rev. 6 footprint, 230-pin symbols & 68 candidate pairs (`SIG_A` / `SIG_B`) | Lane order, TX/RX direction, `P/N` polarity |
| [`pinout_230.csv`](pinout_230.csv), [`workbook/MI50-xGMI-230P-Reference.xlsx`](workbook/MI50-xGMI-230P-Reference.xlsx) & [`docs/SIDEBAND.md`](docs/SIDEBAND.md) — measured electrical classes | Link 0 / Link 1 split and sideband signal names |
| [`docs/CONNECTOR.md`](docs/CONNECTOR.md) — audited `SET023023101011` rev. 6 specs (`0.65 mm`, `75 + 40`, `1.60 mm`; `0.60 mm` OCP/NVLink parts do **not** fit) | AC-coupling cap placement and `U40`/`U50`/`U60`/`Y40` identities |

> **Current blockers before publishing a routed 6-layer KiCad bridge:** (1) lane order / swizzle and the `68 vs. 64` pair difference; (2) AC vs. DC coupling and the true roles of `U40` / `U50` / `U60` / `Y40`; (3) `k = 1–12` sideband voltages & protocol; (4) factory `D244` receptacle pitch and board outline.

---

## Original Photos

### Sibling MI100 Bridge Photos (2026-12-28)

Author's own photographs of a sibling **MI100** bridge PCB (`CC BY-SA 4.0`). These show the family mechanical layout and a faintly legible **`NB3N5 / 1054G`** marking on `U5`, which motivates the unverified `U50` clock-generator hypothesis in [`docs/HYPOTHESES.md`](docs/HYPOTHESES.md); they do **not** replace an MI50 `102-D24403` specimen.

| MI100 bridge underside (`U5`, `U6`, `U2`, mounting holes) | `U5` zoomed crop (`NB3N5 / 1054G` faintly legible) |
| :---: | :---: |
| ![MI100 bridge PCB underside](docs/images/mi100-bridge-board-mounting-holes.jpg) | ![MI100 bridge U5 macro showing NB3N5 / 1054G](docs/images/mi100-bridge-u5-macro-blurry.jpg) |

### Owned Modded MI50 Hardware Context (2027-01-02)

Real hardware context behind the non-standard slim water-cooled stack (`CC BY-SA 4.0`, cropped & EXIF/GPS-stripped). The photos below show the **PCIe x16 edge** and power end (not the top `xGMI_CON1` connector), and the stacked view mixes a bottom water-cooled card with a top air-cooled reference card as a clearance mockup.

| Slim aluminum waterblock (`4` barbs) & dual 8-pin EPS end | `109-D16387-10_02` silkscreen & PCIe x16 edge w/ ruler | Stacked clearance mockup (water bottom + air top, steel ruler) |
| :---: | :---: | :---: |
| ![Owned MI50 modded slim aluminum waterblock and dual 8-pin EPS power end](docs/images/mi50-waterblock-power-end.jpg) | ![MI50 109-D16387-10_02 silkscreen and PCIe x16 fingers with steel ruler](docs/images/mi50-pcb-pcie-ruler.jpg) | ![Stacked MI50 clearance mockup with water-cooled bottom card, air-cooled top card, and steel ruler](docs/images/mi50-waterblock-stack-clearance.jpg) |

*Note: Ruler ticks in the stacked mockup include camera perspective/parallax and are **not** a calipered reading — confirm exact PCB-to-PCB pitch with calipers once both cards carry identical slim blocks before printing `06_Card_Pitch_Standoff_P24.stl`.*

---

## WIP Experimental Test Rig (`V1` — Untested, Do Not Fab)

> **Do not blind-fab.** V1 is an untested exploration fixture (clamped passive 4-layer **Rev 4.5** FPC + `v1_ctrl_testrig` / `CTRL_V12B` 2-layer FR-4 debug board, KiCad `9.0.8` `ERC: 0 errors`, licensed separately under `CERN-OHL-W-2.0`). Production Gerbers are intentionally withheld until Stage 1 low-speed sideband capture is complete. Once lane order and sideband behavior are proven, the final 6-layer hard bridge plans to return to **`SET023023101011`**.

**Why a clamped 4L FPC + 3D-printed clamp instead of `SET023023101011` for V1?**
- **Avoid burning receptacles while 4 unknowns stay open:** lane order (`68 vs. 64`), AC/DC coupling, `U40`/`U50`/`U60`/`Y40`, and `k = 1–12` voltage/protocol. Unbolting a `0`-IC strip avoids spending `2× SET0230` (≈ ¥163–184) + 6L PCB + SMT on every speculative spin (`V1.3` hardware ≈ ¥27–30 reused).
- **Direct sideband debug access:** `12P` side tails plug straight into cheap `1.0 mm` bottom-contact ZIFs (`PA`/`PB` → logic analyzer, later `CTRL_V12B`) without tapping soldered `0.65 mm` pins.
- **Slim water-cooled clearance (`P = 24.0 mm`):** bridges custom dual `80×40×12 mm` aluminum blocks (`+2.5 mm` gap) vs. factory `40.64 mm` 2-slot `D244`. **Trade-off:** poor `12.5 GHz` SI & untested long-term contact — **Stage 1/2 probe only, NOT for permanent 25 Gbps builds** ([full rationale & reliability matrix](docs/FPC_RATIONALE_AND_RELIABILITY.md)).

![MI50-R45-CLAMP V1.3 exploded CAD render](docs/images/v1-clamp-v13-exploded.png)

*`MI50-R45-CLAMP V1.3` exploded CAD render (`48` valid solids, `0.0000 mm³` B-Rep clashes, `18` zero-support FDM STLs, `4×` 304 steel spines). **CAD & slicer verified only — print pending, unpowered / untested, not for permanent 25 Gbps builds.** Downloads: [`v0.2.0-clamp-v1.3-wip`](https://github.com/gch762/mi50-xgmi-bridge-research/releases/tag/v0.2.0-clamp-v1.3-wip).*

![MI50-R45-CLAMP V1.3 dual water-cooled MI50 assembly CAD render](docs/images/v1-clamp-v13-watercooled-hero.png)

*Dual identical water-cooled MI50 CAD mockup (`P = 24.0 mm`, `2× 80×40×12 mm` aluminum blocks modeled as clearance envelope; CAD B-Rep interference check only — **not yet printed, assembled, or powered**).*

| Rev 4.5 Warning Card & 5 Hard Pitfalls | Rev 4.5 4-Layer Passive Probe Overview (`90 × 80 × 0.20 mm`) |
| :---: | :---: |
| ![DO NOT BLIND-FAB warning card](docs/images/v1-rev45-do-not-fab-warning-en.png) | ![Rev 4.5 4-layer overview](docs/images/v1-fpc-rev45-layers-en.png) |

Full rationale (**why FPC**, reliability & future-build verdict), V1.3 zero-support FDM clamp (`v0.2.0-clamp-v1.3-wip`), all 6 EN/ZH reference diagrams, schematic previews, and safety instructions live in [`docs/FPC_RATIONALE_AND_RELIABILITY.md`](docs/FPC_RATIONALE_AND_RELIABILITY.md), [`hardware/v1-experimental-wip/clamp-v1.3/README.md`](hardware/v1-experimental-wip/clamp-v1.3/README.md), [`hardware/v1-experimental-wip/README.md`](hardware/v1-experimental-wip/README.md), and [`hardware/v1-experimental-wip/BUILD_TEST_GUIDE.md`](hardware/v1-experimental-wip/BUILD_TEST_GUIDE.md).

---

## How You Can Help

If you own a **`102-D24403`** or **`102-D24401`** (working **or broken**), you do not need to ship, loan, or disassemble it. Any **one** of these four items moves the project forward:

1. **Backside photo** of `102-D24403` (checking for `0201` series AC caps, clock buffer, or EEPROM) → [Submit bridge photo](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new?template=bridge-photo.yml)
2. **Oblique macro** of `U50` (`TSSOP-24`) and adjacent `U40`/`U60` laser markings → [Submit macro photo](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new?template=bridge-photo.yml)
3. **5-minute continuity check** on `L1`, `L16–L18`, `S1`, `S13`, and `k = 1–12` *(if series AC caps exist, probe pin → cap pad rather than straight across)* → [Submit measurement](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new?template=continuity-or-caliper.yml)
4. **Caliper measurement** of factory receptacle center pitch and PCB outline → [Submit dimensions](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new?template=continuity-or-caliper.yml)

See [`CONTRIBUTING.md`](CONTRIBUTING.md) for probe safety tips and the photo naming checklist.

---

## Roadmap

- **Stage 1 (`$0`):** Finish remaining `L8–L21` / `S4–S13` & `k = 1–12` resistance sweeps, capture `k = 1–12` PCB macros, and collect Linux dual-card baseline (`dmesg`, `amd-smi xgmi`).
- **Stage 2 (Low-cost probe — WIP):** Single-card passive probe + `v1_ctrl_testrig` (`PA`/`PB`) voltage checks and logic-analyzer I²C capture (`0x69` / `0x20–0x27` / `0x70–0x77` / `0x50–0x57` planned).
- **Stage 3 (6-layer rigid bridge):** Return to `SET023023101011` with verified coupling (`100 nF` vs. `0 Ω`) and confirmed `k = 1–12` sideband/clock circuitry.
- **Stage 4 (SI tuning & release):** Tune for 23–25 Gbps (taking layout inspiration from [`Open-NVHS-Bridge`](https://github.com/xrosslink-labs/Open-NVHS-Bridge) — controlled-impedance 1.2 mm 6L stackup, antipads, weave-skew mitigation, dense GND stitching), publish complete KiCad/BOM/fab files, and explore 3-slot / 4-GPU ring options.

---

## Scope, Disclaimer & License

- **Hardware scope only:** Covers the physical 230-pin xGMI interface, not ROCm/vLLM software stacks (for `gfx906` inference software, see [`nlzy/vllm-gfx906`](https://github.com/nlzy/vllm-gfx906)).
- **Independent research:** Based solely on legally owned hardware and public datasheets; no NDA schematics or proprietary firmware are included. Probing powered GPUs risks permanent damage — verify alignment in diode mode first.
- **Licenses:** Documentation & `pinout_230.csv` dataset under **CC-BY-SA-4.0** ([`LICENSE`](LICENSE)); KiCad hardware files in `hardware/` under **CERN-OHL-W-2.0**; future scripts intended under **MIT**. Please keep `SIG_A` / `SIG_B` labels and never cite `TBD` items as confirmed facts. Use GitHub's **Cite this repository** button ([`CITATION.cff`](CITATION.cff)) for attribution.

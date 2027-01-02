# Project Brief — AMD Instinct MI50 xGMI (230-Pin) Bridge Research

> **One-page technical summary** · Repository: [`gch762/mi50-xgmi-bridge-research`](https://github.com/gch762/mi50-xgmi-bridge-research) · Release: [`v0.1.0-reference`](https://github.com/gch762/mi50-xgmi-bridge-research/releases/tag/v0.1.0-reference) · Test Plan: [`docs/TEST_PLAN.md`](TEST_PLAN.md) · Pages: [`gch762.github.io/mi50-xgmi-bridge-research`](https://gch762.github.io/mi50-xgmi-bridge-research/)  
> **Scope:** Independent, measurement-based reverse engineering of the 230-pin top-edge xGMI / Infinity Fabric Link connector (`xGMI_CON1`) on the AMD Instinct MI50 (`Vega 20`, `gfx906`, `215-0914174`, PCB `109-D16387-10_02`), targeting an open 6-layer KiCad hard bridge to replace the rare factory `102-D24403` / `102-D24401` (`MODEL: D244`).

---

## 1. Engineering Status Matrix (Strict Evidence Boundary)

| Phase | Status | Verified Scope / Concrete Deliverables |
| :--- | :--- | :--- |
| **Power-off characterization & CAD audit** | **Completed** | All **230** edge contacts measured power-off on one owned MI50 ([`pinout_230.csv`](../pinout_230.csv)): **82 GND**, **136 main-array contacts (68 candidate pairs)**, **12 sideband contacts (`k = 1–12`)**. Audited **`SET023023101011`** rev. 6 footprint cross-checked against official AP214 STEP ([Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4)). Published [`v0.1.0-reference`](https://github.com/gch762/mi50-xgmi-bridge-research/releases/tag/v0.1.0-reference) KiCad 9 starter kit (1/2/4-GPU **unwired** skeletons, 5-sheet Excel workbook, Print/Dark vector PDFs) and ERC-clean `v1_ctrl_testrig` schematic (`0` errors). |
| **V1 test-fixture PCBs** | **In transit** | Experimental passive 4-layer FPC probe (`0` ICs, chosen temporarily over `SET023023101011` to avoid burning receptacles before the 4 blockers close, tap `12P` sidebands via ZIFs, and clear `P = 24.0 mm` water blocks; see [`FPC_RATIONALE_AND_RELIABILITY.md`](FPC_RATIONALE_AND_RELIABILITY.md)) + 2-layer FR-4 control/probe boards are fabricated / in transit. **Not yet received, assembled, or electrically tested.** Companion `V1.3` FDM clamp is **CAD & slicer verified (`print pending`)**; production Gerbers remain withheld. |
| **Power-off bench checks** | **Pending** | Complete remaining `L8–L21` / `S4–S13` and `k = 1–12` exact resistance sweeps on the MI50 card; perform incoming bare-board continuity/isolation (`Ω ≤ 2 Ω`, no buzzer mode) and 1:1 mechanical fit verification upon delivery. |
| **Powered low-speed validation** | **Pending** | Single-card live `V_DC` measurements on `k = 1–12` (`1.8 V` vs. `3.3 V` domains) and `Class A/B` DC bias; passive logic-analyzer `I²C` capture across planned candidate addresses (`0x69`, `0x20–0x27`, `0x70–0x77`, `0x50–0x57`) with `1–10 kΩ` current-limited probing. |
| **High-speed 25G bridge & SI** | **Unverified / Open** | **No** high-speed routing, link training, or SI measurement has been performed. Final 6-layer rigid bridge (`SET023023101011`, `JLC06121H-3313` class stackup) is blocked until the 4 open items below are closed. |

---

## 2. Key Verified Technical Findings

1. **Connector mechanical lock (`SET023023101011`):** Compatible criteria are **`0.65 mm` pitch · `75 + 40` keying · `230`-pin SMT · `1.60 mm` card thickness** (`7.00 mm` body/ear width; `0.40 × 1.50 mm` PCB pads; `4.92 mm` outer span / `3.42 mm` row center spacing; `3.925 mm` key gap; round NPTH pegs `Ø1.25 / Ø2.15 @ -34.05 / Ø1.35 @ (52.50, +1.00)`; right hold-down tab `2.70 × 3.60 mm`). **`0.60 mm`** `SFF-TA-1002`, common OCP/EDSFF, and NVIDIA 124-pin NVLink receptacles do **not** fit.
2. **Asymmetric Front vs. Back arrays:** Front contacts (`Class A`, odd `1–229`, 34 pairs) exhibit asymmetric diode drops (`0.397–0.402 / 0.854–0.855 V`) with a pair-private `~1.55 kΩ` branch (`OL` cross-pair). Back contacts (`Class B`, even `2–230`, 34 pairs) exhibit symmetric drops (`0.271–0.277 / 0.277–0.279 V`) on a shared `~2.07 kΩ` to-GND network (`~4.69–4.79 kΩ` intra-/cross-pair). This is consistent with cross-face mating (`Card A Front ↔ Card B Back`), pending bridge continuity verification.
3. **Active bridge evidence (unidentified ICs):** Inspection of factory black `102-D24401` photos ([Issue #3](https://github.com/gch762/mi50-xgmi-bridge-research/issues/3)) resolves four left-side designators beside `k = 1–12`: `U40` (`SOT-23-5`), `U50` (`TSSOP-24`), `U60` (`SC-70-5`, **confirmed populated**), and `Y40` (crystal/oscillator site). Author's own sibling **MI100** bridge photos show a faintly legible `NB3N5 / 1054G` marking on `U5`, motivating the **unverified** `U50 = NB3N51054 / 841S104` clock-generator hypothesis (`Pin 12 = 475 Ω`, `I²C 0x69`).
4. **Reproducible tooling & QA:** Measurement SVG figures (`tools/render_measurement_figures.py`), KiCad 9 symbol/footprint/project files (`tools/build_kicad_starter.py`), and offline workbook/PDF release packages (`tools/build_release_assets.py`) are deterministically generated and verified from `pinout_230.csv` and `docs/pairs.csv`.

---

## 3. Open Blockers & Unverified Hypotheses (Do Not Treat as Facts)

1. **Lane order, polarity & `68 vs. 64` pairs:** `SIG_A`/`SIG_B` labels reflect power-off pair grouping only; `P/N` polarity, TX/RX direction, Link 0 / Link 1 split, and why `68` pairs (`21 + 13` across notch) appear instead of `64` (2×16 lanes) remain unresolved.
2. **AC vs. DC coupling topology:** No series xGMI coupling capacitors have been identified on the MI50 card so far, but finite power-off readings alone cannot rule out parallel paths or determine whether series `0201` caps sit on the factory bridge backside.
3. **Sideband protocol & IC roles:** Exact voltage rails, `I²C` addresses, `U40`/`U50`/`U60`/`Y40` identities, and `k = 1–12` signal roles (`F-K6/K7` is the sole `OL/OL` pair) remain unverified.
4. **Factory bridge mechanical envelope:** Exact `102-D24403` / `102-D24401` receptacle center pitch and PCB outline still require direct caliper confirmation.

---

## 4. How Contributors Can Unblock Stage 3 (No Shipping Required)

Owners of a working **or broken** `102-D24403` / `102-D24401` can unblock the routed 6-layer bridge with any single contribution via [structured Issue templates](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new/choose):
**(1)** high-resolution backside photo · **(2)** oblique macro of `U50`/`U40`/`U60` laser markings · **(3)** 5-minute continuity check on `L1`, `L16–L18`, `S1`, `S13`, and `k = 1–12` *(probe pin → nearest 0201 pad if series caps exist)* · **(4)** caliper reading of receptacle center pitch & PCB outline.

---

*Licenses: Documentation, PDFs, workbook & Stage 0 dataset (`pinout_230.csv`, `docs/`) under **CC-BY-SA-4.0**; KiCad libraries & schematics (`kicad/`, `hardware/`) under **CERN-OHL-W-2.0**. No NDA material or proprietary firmware is included.*

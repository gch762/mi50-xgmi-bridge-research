# AMD Instinct MI50 xGMI (230-pin) Bridge Research

[English](README.md) | [简体中文](README.zh-CN.md) · **`Stage 0 Complete · WIP`** · **`230 pins`** · **`82 GND / 68 diff pairs`** · **`CC-BY-SA-4.0`** · [**`Help Wanted (4)`**](https://github.com/gch762/mi50-xgmi-bridge-research/issues)

> **Quick Nav:** [PCB Designers](#for-pcb-designers-start-here) · [Pinmap SVGs (Pages)](https://gch762.github.io/mi50-xgmi-bridge-research/#pinmaps) · [MI100 Photo](#original-photos-2026-12-28) · [Rev 4.5 Safety Guide](hardware/v1-experimental-wip/BUILD_TEST_GUIDE.md) · [How to Help](#how-you-can-help)

| Concept: dual-card `P=24 mm` xGMI test rig *(WIP)* | Concept: single-card sideband probe (`24M` LA) |
| :---: | :---: |
| ![Early concept visualization: dual-card xGMI FPC test rig](docs/images/v1-test-state2-dualcard-sweep-concept.jpg) | ![Early concept visualization: single-card low-speed sideband probe](docs/images/v1-test-state1-sideband-probe-concept.jpg) |

<p align="center"><em><strong>Concept visualizations only</strong> — AI-assisted renders, <strong>NOT</strong> real soldered hardware, <strong>NOT</strong> the final Rev 4.5 monolithic layout, and <strong>NOT</strong> official AMD CAD (IC tops intentionally blank). <strong>Do NOT blind-fab</strong> — read <a href="#wip-experimental-test-rig-v1--untested-do-not-fab">Rev 4.5 warnings</a> first.</em></p>

**Status: Stage 0 complete, WIP.** Every number below was measured on hardware I own (power-off diode/resistance sweep of all 230 edge fingers); anything not yet measured is explicitly marked `TBD`.

**Three confirmed facts (230 pins measured, no guesswork):**

1. **Pin inventory** — 230 pins = **82 GND** (41 front + 41 back) + **148 non-GND** (34 differential pairs on the front + 34 on the back + 6 special sideband pins per face).
2. **Two different high-speed circuits** — front pairs show an asymmetric diode drop with a **pair-private `~1.55 kΩ`** branch; back pairs show a symmetric drop on **one shared `~2.07 kΩ` rail**. This strongly supports **cross-face mating** (`Card A Front ↔ Card B Back`).
3. **No series AC-coupling caps on the MI50 card** for those 68 pairs — every finger reads a finite diode/resistance value, never `OL`. So the DC-blocking caps are either on the `102-D24403` bridge backside, or the link is DC-coupled.

**Current blockers (why the KiCad bridge is not released yet):** (a) lane order / swizzle and the extra 2 pairs per face (**68 vs. the 64** that 2 × 16-lane links need); (b) AC-coupling vs. DC and the true role of the **`U50`** TSSOP-24 on the factory bridge; (c) the **`k = 1–12`** sideband protocol; (d) exact receptacle pitch / PCB length for a 6-layer layout.

**Three ways to unblock this — nobody needs to ship a board:** ① one sharp photo of the `102-D24403` backside; ② one oblique macro of `U50`'s laser marking; ③ five minutes of continuity checks on a few pairs. Details and issue titles: [How You Can Help](#how-you-can-help).

---

## For PCB Designers (start here)

This is a **Stage 0 measurement set**, not a finished schematic.

| Usable now | Do not use yet |
|---|---|
| [`pairs.csv`](docs/pairs.csv) - all 68 differential pairs, P/N named `SIG_A` / `SIG_B` | lane order, TX/RX direction, polarity |
| [`pinout_230.csv`](pinout_230.csv) - per-pin class and diode drops | link 0 / link 1 split |
| [`NETS.md`](docs/NETS.md) - connection model and the list of unknowns | AC-coupling placement, `U50` / `U60` identity |
| [`SIDEBAND.md`](docs/SIDEBAND.md) - the 12 sideband pins, measured values only, no signal names | any functional name (presence, reset, clock, bus) |

**Visual pin maps (`Ctrl+F` searchable):** [Pins 1–58](docs/pinmap-001-058.svg) · [59–116](docs/pinmap-059-116.svg) · [117–174](docs/pinmap-117-174.svg) · [175–230](docs/pinmap-175-230.svg) (also rendered together on [GitHub Pages](https://gch762.github.io/mi50-xgmi-bridge-research/#pinmaps)).

Suggested workflow: build the 230P connector symbol from `pairs.csv`, leave
`link` / `lane` / polarity as `TODO` nets, and keep any AC-coupling footprint
unfitted until the V0 continuity measurements are done.

## Scope and Related Work

This repository covers the **hardware** side only: the 230-pin xGMI / Infinity Fabric interface on the MI50 (`102-D24403` bridge, `SET023023101011` receptacle) and its power-off diode map.

- **Software side (making models actually run):** see [`nlzy/vllm-gfx906`](https://github.com/nlzy/vllm-gfx906) — a vLLM fork pinned to ROCm 6.3, now **archived**, but still the most-cited `gfx906` inference path. Its README does not cover xGMI, `102-D24403`, or connector pinouts.
- **Not covered here:** drivers, ROCm versions, quantization, or inference performance. Nothing in this repository will make a model run faster.

---

## Open Hypotheses (unverified — `U50`, `U60`, `U40`, `Y40`)

Nothing in this section has been electrically confirmed on an MI50 `102-D24401` / `102-D24403` bridge. It is kept separate from the measured Stage 0 data so that no reader (human or model) mistakes a hypothesis for a fact.

- **Confirmed reference designators & populate state (from `D24401`/`D24403` photos, see [Issue #3](https://github.com/gch762/mi50-xgmi-bridge-research/issues/3)):** Left-side cluster contains **`U40`** (`SOT-23-5`), **`U50`** (`TSSOP-24`, laser marking unreadable), **`U60`** (`SC-70-5`, **physically populated — not DNP**), and **`Y40`** (crystal/oscillator footprint; **frequency unverified**).
- **`U50` (`TSSOP-24`) — inferred candidates (unverified on MI50):**
  - **Primary hypothesis (~80–90% family, ~50–70% exact part):** 4-output differential clock generator (`100 MHz` HCSL/LVDS) — **`NB3N51054DTR2G`** (onsemi, active, no encrypted firmware; preferred) or **`841S104EGILF`** (Renesas/IDT, active; `-02` variants EOL). **Basis:** `MI100` bridge `U5` capture (`mi100-bridge-u5-macro-blurry.jpg`), where `NB3N5 / 1054G` is faintly legible, and rotating it `180°` matches the MI50 `U50` / `Y40` placement. **Key checks to confirm/falsify:** `Pin 12 = IREF` (`475 Ω ±1%` to GND), `VDD = 4/10/17/22`, `VDDA = 14`, `VSS = 3/9/11/13/16`, `XTAL = 18/19`, `SCLK/SDATA = 20/21`, outputs `1/2, 5/6, 7/8, 23/24`, **7-bit I²C `0x69`** (`0xD2/0xD3`). *Open tension:* `F-K6/K7` (`P11/P13`, `Class D`) is the only DC-open pair in `k = 1–12` (1 pair per card = 2 outputs total, not 4), and the `7×2` passive bank sits near `Pins 12→~6` rather than right beside `1/2, 23/24`.
  - **Alternative unverified `U50` candidates** (kept until ruled out by `Pin 12` / I²C / macro): `TCA9535PWR` (I/O expander, `0x20–0x27`), `TCA9548APWR` (I²C mux, `0x70–0x77`), `SN74LVC8T245PW` (level shifter), `SN74CBT3384APW` (bus switch), or `LPC804M101JDH24` (MCU).
- **`U60` (`SC-70-5`) — populated, identity completely unknown:** There is **no measurement** behind any claim that `U60` is an EEPROM or a mandatory validation/auth device. The `0x50–0x57` I²C range appears in this project **strictly as a planned probe range**, not a detected response. Unverified package-compatible candidates only: **`24AA02T-I/LT`** (small I²C EEPROM, `0x50–0x57`), **`SN74LVC1G125DCKR`** (single bus buffer), or **`TPS3801`** (voltage supervisor/reset).
- **`U40` (`SOT-23-5`) — unverified:** Candidate is a 3.3 V LDO such as **`TLV70033DDCR`** (`1=IN, 2=GND, 3=EN, 4=NC, 5=OUT`) or a small load switch.
- **`68` differential pairs versus the `64` needed for two 16-lane links** — still unexplained. These 4 extra pairs are the largest open question in the Stage 0 data, and they are also what makes a 4-card topology electrically plausible.

---

## Target Hardware

| Item | Detail |
| :--- | :--- |
| GPU | AMD Instinct MI50 (Vega 20, `gfx906`, `215-0914174`) — `MI60` is **unverified**, do not assume pin compatibility |
| Main Card PCB | `109-D16387-10_02` (Model: `D163`), on-card connector designator `xGMI_CON1`, SerDes fanout under `U1` |
| Reference Bridge | `102-D24403` (blue shroud, Radeon Pro VII, `MODEL: D244`, `2007`) and `102-D24401` (black shroud, MI50/MI60, `P/N 102D2440100 000001`, `MODEL: D244`, `1910`; both share UL `E154871` and KC `R-R-ATI-102-D24401`, visually identical IC layout — subtle BOM/strap/firmware differences not yet ruled out electrically) |
| Matching Receptacle | **Amphenol ICC Slim Cool Edge `SET023023101011`** (0.65 mm pitch, 75+40 keyed, 230-pin SMT, 1.60 mm card thickness — verified against [rev. 6 proposal drawing](#connector-compatibility-read-this-before-buying-anything); `3.74 mm` is the hex guide-pin ref, **not** ear width `7.00 mm`) |
| Rated Link Bandwidth | `2 x 100 GB/s` bidirectional (~23–25 Gbps/lane theoretical) |
| Search aliases (same parts, other spellings) | `102-D24403`, `102D24403`, `102D2440300 000001`, `102-D24401`, `102D24401`, `102D2440100 000001`, `D24401`, `D24403`, `D244`, `109-D16387-10_02`, `D163`, `215-0914174`, `gfx906`, `MI50`, `MI60 (unverified)`, `SET023023101011`, `xGMI_CON1`, `U40`, `U50`, `U60`, `Y40`, `U101`, `R127`, `R128`, `R142`, `TP4004` |
| Reference designators seen | `U1` (main SerDes die/package), `U40`/`U50`/`U60`/`Y40` (`D24401` left-side cluster: `SOT-23-5`, `TSSOP-24`, populated `SC-70-5`, crystal/oscillator footprint), `U101`/`R142` (front `k=1–2`), `R127`/`R128` (back `k=1–12`), `TP4004` (near the `230`-pin end) |

### Connector compatibility (read this before buying anything)

- **Compatible:** any connector that is **0.65 mm pitch, 75 + 40 keyed, 230-pin** — the known-good part is **Amphenol ICC Slim Cool Edge `SET023023101011`** (1.60 mm card thickness, `7.00 mm` body/ear width; previously misread `3.74 mm` is the Detail A hex guide-pin reference, corrected via [Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4)).
- **NOT compatible:** **0.60 mm pitch** `SFF-TA-1002` and the common **0.60 mm OCP / EDSFF** connector family, and the **NVIDIA 0.60 mm 124-pin NVLink** bridge connector. The pitch mismatch accumulates to several millimetres across 115 pins per side, so these cannot be adapted on a multi-layer high-speed PCB.
- **Caveat on the word "EDSFF":** do not use "EDSFF is incompatible" as a blanket statement. Some distributor catalogue text for `SET023023101011` also mentions `SFF-TA-1034` / `EDSFF` wording. The hard incompatibility is the **0.60 mm pitch OCP / `SFF-TA-1002` family and the 0.60 mm 124-pin NVLink connector**; the deciding numbers are **0.65 mm pitch, 75 + 40 keying, 230 pins, 1.60 mm board**.
- **Public customer drawing (`C SET02302310101X`, rev. 6, April 2017 — marked `"PROPOSAL DRAWING"`, linked, not redistributed):** Huge thanks to [@CELIANVF](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4) for locating publicly hosted distributor copies **and** auditing sheet-2 footprint dimensions: [DigiKey](https://media.digikey.com/pdf/Data%20Sheets/Amphenol%20PDFs/SET02302310101X-6.pdf) · [Unikeyic](https://www.unikeyic.com/media/datasheet/e9/fb/a4af/e9/81c838e53b248b100947032f3625e30a.pdf) · [Suntronic](https://www.suntronic.org/datasheet/48/SET023023101011.pdf). *(Amphenol confidentiality notice forbids redistribution, so the PDF itself is not committed here.)* **Verified rev. 6 highlights (cross-checked against STEP; check whether a post-rev. 6 production drawing exists before final fab):**
  - **Keying & stagger:** `0.65 mm` pitch, `230` pins (`115/row`, `40+75`), `2.125 + 1.800 = 3.925 mm` same-face contact center gap across key (`0.325 mm` front/back half-pitch stagger), row face-to-face `4.32 mm`, total length `92.80 mm` (ref. `93.80`), mating-card finger width `0.40 ± 0.025 mm` & height `2.85 +0.03 mm`, `0.76 µm Au` (`-1` suffix), `0.5 A/pin`, `6` standoffs, `UL94-V0`.
  - **PCB footprint (sheet 2, resolved in Issue #4):** `230 × 0.40 ± 0.05 × 1.50 ± 0.05 mm` signal pads (`4.92 mm` outer span ⇒ **`3.42 mm` row center spacing**, derived); right solder tab **`2.70 × 3.60 mm`** (`X = 54.00–56.70 mm`).
  - **Slot walls vs. locating pegs (resolved in Issue #4):** **`51.45 ± 0.05 mm`** (key → right card-slot end wall; left wall `28.70 ± 0.05 mm`) vs. **`52.50 ± 0.05 mm`** (center peg → right peg, matching STEP `(52.5, -1.0)`). All pegs **round**: Center Datum A `Ø1.25 ± 0.025 mm`, Right `Ø1.35 ± 0.05 mm` (`0.10 | A`), Left `Ø2.15 ± 0.05 mm` (`34.05 mm` from center). **`3.74 mm`** is a Detail A hex guide-pin reference (with `4.55`), **not** ear width (`7.00 mm`) or PCB drill size.

---

## Key Findings So Far (Stage 0, Power-Off Multimeter)

- **Pin inventory (230 total):**
  - **82 GND pins** (41 front + 41 back)
  - **148 non-GND pins:** `34` differential pairs on the front + `34` differential pairs on the back (`68` pairs = `136` pins) + `6` special pins on each face (`12` pins).
- **Front vs. back high-speed arrays are two completely different circuits:**
  - **Front 34 pairs (`Class A`):** Asymmetric diode drop (`0.397–0.402 V` / `0.854–0.855 V`), `~1.54–1.56 kΩ` pair-private differential resistance (cross-pair = `OL`).
  - **Back 34 pairs (`Class B`):** Symmetric diode drop (`0.271–0.277 V` / `0.277–0.279 V`), `~2.07 kΩ` to GND, `~4.69–4.79 kΩ` both intra-pair and across distant pairs — consistent with all 68 pins sharing one common internal bias/termination rail.
  - This strongly supports **cross-face mating** (`Card A Front <-> Card B Back`, `Card A Back <-> Card B Front`).
- **No hidden AC-coupling caps on the main card's 68 high-speed pairs:**
  - Because every main-array finger shows finite DC diode/resistance readings (not `OL`), MI50 itself (including under `U1`) has **no series AC-coupling capacitors** on those 68 pairs.
  - No row of xGMI coupling caps was spotted on either side of the MI50 PCB (a diagonal 0201 array on the back near the PCIe edge is PCIe Gen4 TX coupling, not xGMI).
  - Therefore, series AC coupling caps are either **on the backside of `102-D24403`**, or the link is **DC-coupled**.
- **`68` vs. `64` pairs anomaly:**
  - Two 16-lane bidirectional links require `2 x (16 TX + 16 RX) = 64` pairs. We measured **`68` pairs** (`34` per side = **+2 extra pairs per face**), and the keying notch splits them `21 + 13` (not `16 + 16`). Whether the extra pairs are forwarded clock, redundancy/spare, or sideband is **TBD**.
- **Reference bridge `U40`/`U50`/`U60`/`Y40` observation (from `D24401`/`D24403` photos, see [Issue #3](https://github.com/gch762/mi50-xgmi-bridge-research/issues/3) & [source Bilibili post](https://m.bilibili.com/opus/1176695321174999048)):**
  - On both black `D24401` (`P/N 102D2440100 000001`, `1910`) and blue `D24403` (`2007`) — which share `MODEL: D244`, UL `E154871`, and KC `R-R-ATI-102-D24401` — both receptacles sit identically oriented (long bank left, notch + short bank right). The left-side IC cluster near `k=1..12` resolves four designators: **`U40`** (`SOT-23-5`), **`U50`** (`TSSOP-24`, `12+12`, laser marking still unreadable), **`U60`** (`SC-70-5`, **physically populated — not DNP**, identity unknown), and **`Y40`** (crystal/oscillator footprint, frequency unverified), flanked by dense passive arrays.
  - On the same post, a blue `D24403` mounted on `2× MI50 32G` (flashed/recognized as `Radeon Pro VII`, `Pro 25.Q4` Win11 driver) brings up `GPU 0 (Link 0)` / `GPU 1 (Link 0)` in Windows Task Manager (`GPU-Z CrossFire: Disabled (Available)`), confirming the physical `Link 0` handshake works — FurMark/3DMark/Windows LLM paths show no gain because xGMI is a GPU↔GPU P2P interconnect, not unified Windows VRAM pooling.
  - That footprint strongly favors a clock generator, level shifter, bus switch/buffer, I²C mux / I/O expander, power-sequencing glue, or small MCU over a 3–8 pin crypto auth IC (see [*Open Hypotheses*](#open-hypotheses-unverified--u50-u60-u40-y40) for inferred candidates and planned probe addresses `0x69`, `0x20–0x27`, `0x70–0x77`, `0x50–0x57`).
- **Note on prior assumptions ruled out:**
  - Back-side `~0.274 V` is a symmetric kΩ-level common network, **not** a low-Vf diode or a hard-wired 50 Ω DC termination.
  - Polarity (`P` vs `N`) inside each differential pair **cannot** be distinguished by power-off multimeter readings; `pinout_230.csv` labels them `SIG_A` / `SIG_B` instead of assuming `P/N`.
  - The "AC coupling" discussed everywhere in this repo means a **series DC-blocking capacitor in the differential line** — it is **not** a shunt decoupling capacitor to ground. Confusing the two leads to the wrong conclusion about where the caps live.

---

## Measurement Convention & Pin Numbering

Hold the MI50 with the **top xGMI edge fingers pointing UP**:

- **Front (GPU core side):** notch on **LEFT**, short bank on left, long bank on right (far-right finger silkscreen `1`). Assigned **odd pins `1–229`**.
- **Back (rear side):** notch on **RIGHT**, long bank on left (far-left finger silkscreen `2`), short bank on right (far-right finger silkscreen `230`). Assigned **even pins `2–230`**.
- Physical positions:
  - **Long bank:** `k = 1–75` (pins `1–150`, right-to-left on front, left-to-right on back)
  - **Short bank:** `m = 1–40` (pins `151–230`, starting next to the notch toward the outer corner)
- **Diode-mode definitions (card powered off, away from bare die):**
  - **Forward (`Fwd`):** Red probe on GND (plated mounting hole), Black probe on edge finger (V).
  - **Reverse (`Rev`):** Black probe on GND, Red probe on edge finger (V).
  - `OL` = Open loop.

---

## Electrical Classification Summary

| Class | Pins (count) | Fwd / Rev (V) | Rep. R to GND | Intra-pair / Cross-pair R | Hypothesis / Status |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A (Main Array)** | Front `L1–L21`, `S1–S13` (34 pairs) | `0.397–0.402` / `0.854–0.855` | Red GND: `4.71 kΩ`<br>Blk GND: `33.61 kΩ` | `S1` pair: `1.54–1.56 kΩ` (sym.); cross-pair: `OL` | High-speed SerDes bank #1; individual `SIG_A↔SIG_B` sweep on `L8–L21`, `S4–S13` **TBD** |
| **B (Main Array)** | Back `L1–L21`, `S1–S13` (34 pairs) | `0.271–0.277` / `0.277–0.279` | `2.07 kΩ` (sym.) | Pair: `4.69 kΩ`; adj: `4.76 kΩ`; short–long: `4.79 kΩ` | High-speed SerDes bank #2 on common internal rail; full sweep **TBD** |
| **A' (Aux Pair)** | Front `k=1–2` (`1, 3`) | `0.422` / `0.905–0.906` | **TBD** | **TBD** | Same silicon family as A (+22 / +50 mV); near `U101`/`R142` |
| **A (Isolated Pair)** | Back `k=9–10` (`18, 20`) | `0.392–0.394` / `0.856` | Red GND: `4.78 kΩ`<br>Blk GND: `33.61 kΩ` | Pair: `40.81 kΩ` (no `1.55 kΩ` branch) | GND-shielded; shares Class A rail but **not** a normal data lane |
| **C (HV Isolated Pair)** | Front `k=10–11` (`19, 21`) | `0.441–0.442` / `2.160` | `4.54 kΩ` (polarity **TBD**) | Pair: `6.63 kΩ` | GND-shielded; higher-voltage domain (possible REFCLK or sideband I/O) |
| **D (Open Pair)** | Front `k=6–7` (`11, 13`) | `OL` / `OL` | `20 MΩ` check **TBD** | **TBD** | GND-shielded; only DC-open pair (NC vs. series AC cap **TBD**) |
| **E (Single-ended)** | Back `k=3–6` (`6, 8, 10, 12`) | Fwd: `0.400 / 0.700 / 2.921 / 0.794`<br>Rev: `1.084 / 2.122 / OL / 1.193` | **TBD** (trace `R127`/`R128`) | N/A | Faces `U50` + R/C bank; likely power, Presence, I²C/SMBus, or Reset |

---

## Sideband & Isolation Zone (`k = 1–12`, Pins `1–24`)

| `k` | Front Pin | Front Fwd / Rev (V) | Back Pin | Back Fwd / Rev (V) | Notes |
| :---: | :---: | :---: | :---: | :---: | :--- |
| 1 | 1 | `0.422 / 0.906` | 2 | `0.002 / 0.002` | F: Class A' #1 (near `U101`); B: GND |
| 2 | 3 | `0.422 / 0.905` | 4 | `0.001 / 0.002` | F: Class A' #2; B: GND |
| 3 | 5 | `0.002 / 0.002` | 6 | `0.400 / 1.084` | F: GND; B: Class E #1 (faces `U50`) |
| 4 | 7 | `0.001 / 0.002` | 8 | `0.700 / 2.122` | F: GND; B: Class E #2 (logic I/O-like) |
| 5 | 9 | `0.001 / 0.002` | 10 | `2.921 / OL` | F: GND; B: Class E #3 (high-Z / sense / divider?) |
| 6 | 11 | `OL / OL` | 12 | `0.794 / 1.193` | F: Class D #1 (NC or AC cap); B: Class E #4 |
| 7 | 13 | `OL / OL` | 14 | `0.001 / 0.002` | F: Class D #2; B: GND |
| 8 | 15 | `0.001 / 0.002` | 16 | `0.001 / 0.002` | GND wall (both sides) |
| 9 | 17 | `0.001 / 0.002` | 18 | `0.392 / 0.856` | F: GND; B: Class A isolated #1 |
| 10 | 19 | `0.442 / 2.160` | 20 | `0.394 / 0.856` | F: Class C #1; B: Class A isolated #2 |
| 11 | 21 | `0.441 / 2.160` | 22 | `0.001 / 0.002` | F: Class C #2; B: GND |
| 12 | 23 | `0.001 / 0.002` | 24 | `0.001 / 0.002` | GND wall before main array |

Full 230-pin table (with summarized entries explicitly tagged `TBD`): see [`pinout_230.csv`](./pinout_230.csv) — 231 rows (1 header + 230 pins).

---

## FAQ

<details>
<summary><strong>Show 6 quick answers</strong> (public pinout, connector fit, AC caps, 68 vs 64 pairs, U50/U60, how to help)</summary>

### Does the AMD Instinct MI50 xGMI bridge (102-D24403) have a public pinout?

No. As of this writing there is no published pinout, schematic, or KiCad design for `102-D24403` (or the `102-D24403`/`102D24403`/`D244` variants) anywhere I could find, which is why this repository exists. What is public here is a **power-off multimeter map of all 230 edge fingers on the MI50 side** plus the electrical classification derived from it. The bridge-side net-to-net mapping (which finger lands on which receptacle pin, and in what order) is still **TBD**.

### Which connector fits the MI50 230-pin xGMI edge fingers?

The known-good mating part is the **Amphenol ICC Slim Cool Edge `SET023023101011`**: **0.65 mm pitch, 75 + 40 keyed, 230-pin SMT, 1.60 mm card thickness**, `7.00 mm` body/ear width (verified via rev. 6 drawing in [Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4); `3.74 mm` is the hex guide-pin ref, not ear width). **0.60 mm pitch** parts — `SFF-TA-1002`, the common OCP/EDSFF connector family, and NVIDIA's 0.60 mm 124-pin NVLink connector — do **not** fit; the pitch error accumulates to millimetres across 115 pins per side. Note that some distributor pages for `SET023023101011` mention `SFF-TA-1034`/`EDSFF` in their catalogue text, so verify **0.65 mm / 75+40 / 230-pin / 1.60 mm** rather than trusting a family name.

### Are the xGMI AC-coupling capacitors on the MI50 card or on the 102-D24403 bridge?

They are **not** on the MI50 card. Every one of the 68 high-speed fingers reads a finite DC diode/resistance value, never `OL`, so there is no series DC-blocking capacitor in those differential lines on the MI50 PCB itself (including under the `U1` package). That leaves two possibilities: the 0201 series caps sit on the **`102-D24403` bridge backside**, or the link is **DC-coupled** end to end. Distinguishing the two needs one backside photo of a factory bridge — that is the single highest-value contribution right now.

### Why does MI50 xGMI have 68 differential pairs instead of 64?

Two 16-lane bidirectional links need `2 × (16 TX + 16 RX) = 64` pairs, but the sweep found **34 pairs per face = 68 total**, and the keying notch splits the long/short banks `21 + 13` instead of `16 + 16`. The extra 2 pairs per face are **unidentified**: candidates are a forwarded clock, spare/redundancy lanes, or sideband signalling. There is no measurement yet that separates these hypotheses, so treat any claim about the extra pairs as **unverified**.

### Is 102-D24403 / 102-D24401 passive or active, and what are U50 / U60?

It is **not provably passive**. The sharper black `D24401` photo ([Issue #3](https://github.com/gch762/mi50-xgmi-bridge-research/issues/3)) shows four silkscreened positions near `k = 1–12`: **`U40`** (`SOT-23-5`), **`U50`** (`TSSOP-24`, laser marking unreadable), **`U60`** (`SC-70-5`, **populated — not DNP**), and **`Y40`** (crystal/oscillator footprint, frequency unverified). That cluster fits a clock generator, level shifter, bus buffer, I²C mux / I/O expander, power-sequencing glue, or small MCU far better than a 3–8 pin crypto/auth chip. Until someone photographs the laser markings or probes the bus, exact part numbers remain **TBD**; inferred candidates (leading: `U50` = `NB3N51054` / `841S104`; `U60` unidentified — `24AA02T` / `SN74LVC1G125` / `TPS3801` unverified) are listed under [*Open Hypotheses*](#open-hypotheses-unverified--u50-u60-u40-y40).

### How can I help if I own a 102-D24403 (working or broken)?

You do not need to ship it, loan it, or open it. Any **one** of these unblocks the layout: a high-resolution backside photo, an oblique macro of `U50` and the adjacent SOT, five minutes of continuity checks on a handful of pairs, or a caliper measurement of the receptacle pitch and PCB outline. Full instructions (including the correct probe points when series AC caps are present) are in [How You Can Help](#how-you-can-help), and each item has a ready-to-fill issue title.

</details>

---

## Photos Checklist (Add Your Own Original Captures)

<details>
<summary><strong>Show recommended capture filenames for contributors</strong></summary>

Do **not** commit watermarked marketplace photos. Recommended original captures to place in `photos/`:
- `mi50_front_xgmi.jpg` — front `xGMI_CON1` edge fingers & serpentine traces entering `U1`
- `mi50_back_full.jpg` — full rear overview (for orientation reference)
- `mi50_back_pin2_macro.jpg` — **TBD (priority):** rear long-bank `k=1–12` (pin `2` end), including `R127`/`R128` and nearby ICs
- `mi50_front_pin1_macro.jpg` — **TBD (priority):** front long-bank `k=1–12` (pin `1` end), including `U101`/`R142` markings
- `mi50_back_pin230_macro.jpg` — rear short-bank (pin `230` end) showing `G-P-N-G` dumbbell double-via fanout (note: this end is near power inductors / `TP4004`, **not** the `k=1–12` sideband end)

</details>

---

## Original Photos (2026-12-28)

Author's own captures of an **MI100** bridge board - not the MI50 bridge. They
establish the family relationship and the mechanical layout; they do not replace
an MI50 specimen.

![MI100 bridge PCB, underside: one large centre mounting hole plus two flanking holes, U5 TSSOP-24 at the right edge showing NB3N5 / 1054G, U6 above, U2 next to 4R7 inductor, small passive clusters](docs/images/mi100-bridge-board-mounting-holes.jpg)

- `docs/images/mi100-bridge-board-mounting-holes.jpg` - underside of the bridge PCB:
  one large centre mounting hole with two flanking holes, `U5` (`TSSOP-24`) at the
  right edge, `U6` near the top, `U2` beside the `4R7` inductor, and surrounding
  decoupling/passive arrays *(not confirmed as series xGMI AC-coupling caps — the
  card-to-bridge DC-coupling question remains open)*.
- `docs/images/mi100-bridge-u5-macro-blurry.jpg` - zoomed crop of the same `U5`:
  despite the historical filename, **`NB3N5 / 1054G`** (onsemi `NB3N51054G`) is
  faintly legible (bottom lot/date line remains soft).

Both images are the author's own and licensed `CC BY-SA 4.0`.

## Major Open Questions

1. **Lane mapping / swizzle / dual-link boundary:** Is the main array straight-through (`Card A Front(k) <-> Card B Back(k)`), or is there lane reversal, local swizzle, or Link 0/1 crossover? What are the extra 2 pairs per side (`68` vs. `64`)?
2. **TX / RX assignment & AC coupling:** Which face is TX vs. RX (confirmable by powered-on bias/scope probing, though passive cross-face straight-through wiring works symmetrically either way), and does `102-D24403` / `102-D24401` carry series AC-coupling caps on its back side?
3. **Sideband protocol, `U50`, `U60`, `U40`, `Y40`:** Exact part numbers and roles of `U50` (`TSSOP-24`, leading candidate `NB3N51054` / `841S104`), `U60` (`SC-70-5`, populated, unidentified), `U40` (`SOT-23-5`), and `Y40` frequency (see [*Open Hypotheses*](#open-hypotheses-unverified--u50-u60-u40-y40)); functions/voltages (1.8 V vs. 3.3 V) of `k=1–12`.
4. **Remaining Stage 0 measurements & post-rev. 6 drawing check:** Full per-pair `SIG_A↔SIG_B` resistance sweep across `L8–L21` and `S4–S13`; resistances on `A'`, `C` (fixed polarity), `D` (`20 MΩ`), and `E`; confirm whether a post-rev. 6 production drawing exists for `SET023023101011` (rev. 6 is marked `"PROPOSAL DRAWING"`, though sheet-2 pegs/pads are already resolved in [Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4)), plus factory `D244` receptacle pitch and PCB outline.

---

## How You Can Help

If you have access to a **`102-D24403`** (working **or broken/parts-only**!), any one of these helps hugely. Each item maps 1:1 to a `help wanted` issue in this repository:

1. **`[Help Wanted] High-res backside photo of 102-D24403 (checking for 0201 AC caps / clock buffer)`** — a sharp, evenly lit photo of the bridge PCB backside, so the 0201 series-cap banks, crystal/clock buffer, or EEPROM can be identified.
2. **`[Help Wanted] Oblique macro photo / laser markings of U50 (TSSOP-24) and adjacent SOT-5/6`** — angled macro so the laser-etched part number is readable; this alone can identify the sideband transceiver family.
3. **`[Help Wanted] 5-minute continuity check on L1, L16-L18, S1, S13, and k=1..12`** — a handful of beeps decides lane order and the extra-pair question.
   - **Important multimeter tip:** If there are **series AC-coupling caps** on the bridge, continuity mode across Connector A ↔ Connector B will read *open*! Probe from **Connector A pin → nearest side of the 0201 cap**, and from the other cap pad → Connector B pin.
4. **`[Help Wanted] Caliper measurement of 102-D24403 receptacle center pitch & PCB dimensions`** — locks the mechanical constraints for a 6-layer layout (receptacle pitch, board outline, mounting ears).

Please open an **Issue** (or a **PR** with data/photos) with anything you can share. If you would rather not publish photos, a text-only post is still useful: state the pin numbers and what you measured between them.

---

## Repository Contents & Publication Scope

| Path | What it is | Published? |
| :--- | :--- | :--- |
| `README.md` | This file — English research notes + FAQ | Yes |
| `README.zh-CN.md` | Chinese version, identical facts | Yes |
| `pinout_230.csv` | All 230 pins, 231 rows (1 header + 230 data) | Yes |
| `llms.txt` | Machine-readable project summary for AI crawlers | Yes |
| `docs/` | GitHub Pages single-page site, `robots.txt`, `sitemap.xml` | Yes |
| `LICENSE` | CC-BY-SA-4.0 for docs + dataset | Yes |
| `hardware/v1-experimental-wip/` | `BUILD_TEST_GUIDE.md` + retained `v1_ctrl_testrig` KiCad 9 `.kicad_sch` / `.svg` (**`CERN-OHL-W-2.0`**, **not** finalized; old Rev 4.1 `v1_fpc_bridge_wip` removed; no Gerbers) | Yes |
| `docs/images/v1-*` | 12 sanitized Rev 4.5 / `CTRL_V12B` diagrams (ZH + EN `-en.png`), `v1_ctrl_testrig` schematic preview, and 2 early conceptual renders | Yes |
| `HANDOFF.md`, `POSTS.md`, `ISSUES_DRAFT.md`, `OUTREACH.md` | Internal working notes and outreach drafts | **No — git-ignored, never published** |
| `raw_photos/` | Unedited/raw captures | **No** |

Only the whitelisted files above are pushed. Internal notes are excluded by `.gitignore`, and any marketplace photo carrying a watermark or a seller URL is never committed.

---

## WIP Experimental Test Rig (V1 — Untested, Do Not Fab)

> **Important disclaimer:** Nothing in this section is confirmed on a factory `102-D24403` or tested on powered GPUs. **Even as an experimental test bench, this V1 design is NOT finalized** — stackup dielectric height (`H1`), mechanical clamp clearances, connector/ZIF choices, and sideband wiring may all change after Stage 1 measurements and fab review. **Production Gerbers are intentionally withheld** until Stage 1 low-speed sideband capture is complete. The retained schematic (`v1_ctrl_testrig`) is published separately under **`CERN-OHL-W-2.0`** inside [`hardware/v1-experimental-wip/`](hardware/v1-experimental-wip/) (`0` KiCad `9.0.8` ERC errors/warnings).

### Why FPC + Clamp Instead of `SET023023101011` for V1 Testing?

Although Amphenol **`SET023023101011`** remains the confirmed compatible mating receptacle, V1 uses a passive clamped 4-layer FPC strictly as a **temporary exploration fixture** for three practical reasons:

1. **Multi-iteration trial cost:** While lane order (`straight` / `reversal` / `swizzle`), `U50`, and AC/DC coupling are still unverified, fitting every experimental PCB spin with `2× SET023023101011` plus SMT quickly approaches the cost of sourcing a used factory `102-D24403`. The current **Rev 4.5** passive `0`-IC **`90.0 × 80.0 × 0.20 mm`** monolithic straight-through FPC (0 cuts; supersedes the removed `99 × 99 mm` `R1+R2` multi-strip Rev 4.1 draft) keeps bare-board exploration low-cost.
2. **Modular swapping & staged debugging:** Unbolting the clamp lets you reposition or swap passive strips without desoldering receptacles, and the side `12P` soft tails plug straight into cheap `1.0 mm` bottom-contact ZIFs — starting on the `PA / PB` (`SUB-3/4`) logic-analyzer probe strips and moving to the `CTRL_V12B` (`SUB-1`) controller board via jumper wires once voltages/protocols are known.
3. **Non-standard slim water-cooled spacing (`P = 24.0 mm`):** The author's water-cooled stack sits at **`24.0 mm`** center-to-center (not the factory `40.64 mm` 2-slot `D244` pitch). A `0.20 mm` polyimide U-bend (**`38.0 mm`** orthogonal bend zone: inner-gap arc `34.87 mm < 38.0 mm`, outer-wrap arc `40.53 mm > 38.0 mm`) bridges `P = 24.0 mm` without receptacle body/ear height constraints.

**Honest trade-off:** Clamped FPC is **not** a production replacement — impedance tolerance is looser, contact consistency and high-speed reflections are worse than a commercial `SET023023101011` spring receptacle, and rigid corner standoffs are mandatory. **Once lane order and sideband behavior are proven, the final 6-layer hard bridge is still planned to return to `SET023023101011`.**

### Updated Rev 4.5 Reference Visuals & Simplified Safety Guide (Still WIP — Do Not Blind-Fab!)

> **Read before touching any fab button:** [`hardware/v1-experimental-wip/BUILD_TEST_GUIDE.md`](hardware/v1-experimental-wip/BUILD_TEST_GUIDE.md) — covers the `Rev 4.1 → Rev 4.5` changes, 5 hard pitfalls, `∩` U-bend chirality, `C19269355` bottom-contact ZIF orientation, and staged `CTRL_V12B` bring-up. **Reference visuals only — no production Gerbers are published.**

![DO NOT BLIND-FAB: Rev 4.1 superseded by Rev 4.5 WIP probe reference and 5 hard pitfalls](docs/images/v1-rev45-do-not-fab-warning-en.png)

| Rev 4.5 4-Layer Overview (`90×80×0.20 mm` monolithic straight) | Key Notch (`3.925 mm`), ZIF Tail PI & Bend Envelope |
| :---: | :---: |
| ![Rev 4.5 4-layer overview](docs/images/v1-fpc-rev45-layers-en.png) | ![Rev 4.5 notch, ZIF tail and bend details](docs/images/v1-fpc-rev45-details-bend-en.png) |

| Cross-Face U-Bend, Bottom-Contact ZIF & Safe Wiring | `CTRL_V12B` Cut-Lane & Staged Assembly Map |
| :---: | :---: |
| ![U-bend topology, ZIF orientation and safe bench wiring](docs/images/v1-fpc-rev45-mating-zif-guide-en.png) | ![CTRL_V12B assembly map](docs/images/v1-ctrl-v12b-assembly-map-en.png) |

<p align="center"><a href="docs/images/v1-fpc-rev45-fit-check-en.png"><img src="docs/images/v1-fpc-rev45-fit-check-en.png" width="540" alt="Rev 4.5 1:1 fit-check reference preview (not a production file)"></a><br><em>Rev 4.5 1:1 fit-check reference preview (click for full A4 resolution — not a production file). Chinese versions of all 6 diagrams are in <a href="README.zh-CN.md"><code>README.zh-CN.md</code></a>.</em></p>

### Retained KiCad 9 Schematic (`CERN-OHL-W-2.0`, `ERC: 0 errors`)

- *(The superseded **Rev 4.1** `v1_fpc_bridge_wip.kicad_sch` / `.svg` and its preview PNG have been removed from `main` to prevent accidental fabrication; recover from Git history if needed. See the **Rev 4.5** reference visuals above and [`BUILD_TEST_GUIDE.md`](hardware/v1-experimental-wip/BUILD_TEST_GUIDE.md).)*
- **2L FR-4 Control & Debug 4-in-1 Panel (`100 × 100 × 1.60 mm`):** [`.kicad_sch`](hardware/v1-experimental-wip/v1_ctrl_testrig.kicad_sch) · [`.svg`](hardware/v1-experimental-wip/v1_ctrl_testrig.svg) — `4× 12P` bottom-contact ZIFs, unconfirmed `U50` placeholder + universal clock terminations, `U40` 3.3 V LDO, safe `1 kΩ / 10 kΩ` `PRSNT#` header, `U60`/`SUB-2` (`DNP`), and `SUB-3/4` probe strips. *Naming note:* **`CTRL_V12B`** in the assembly map above refers to this same **`v1_ctrl_testrig`** board (`2026-12-30` schematic preview), where **`SUB-3 / SUB-4` = `PA / PB`**. **Do NOT twist both Rev 4.5 `3.1 mm` flex necks directly into the `MAIN` ZIF row.**

![V1-CTRL Test Rig WIP schematic preview](docs/images/v1-ctrl-testrig-schematic.png)

*(All `U50`, `CLK`, `I²C 0x69`, `PRSNT#`, lane-order, and analytical impedance estimates in these WIP references remain unverified: `w=0.080/s=0.120 mm` estimates `~66–93 Ω` across `h=25–50 µm` [`~78–91.5 Ω` across `h=36–50 µm`]. Rev 4.5 requires `1/3 oz` copper and separate `0.10 mm` back PI stiffener verification, and the outer-wrap bend arc `40.53 mm` exceeds the `38.0 mm` bend zone at `P = 24.0 mm`.)*

---

## Planned Roadmap

- **Stage 1 (`$0`):** Finish `L8–L21` / `S4–S13` intra-pair resistance sweep, photograph `k=1–12` pin-1/pin-2 ends + IC markings, collect Linux dual-card baseline (`dmesg`, `/sys/class/drm/card*/device/xgmi_*`, `amd-smi xgmi`, `amd-smi metric --xgmi-err`), and optionally X-ray a bare MI50 PCB to inspect fanout under `U1`.
- **Stage 2 (Low-cost probe — current WIP direction):** Temporary passive clamped 4-layer FPC (**Rev 4.5** `90 × 80 × 0.20 mm` monolithic straight-through, 0 cuts; superseded Rev 4.1 `R1+R2` multi-strip removed) paired with the external 2-layer FR-4 control/probe board (`CTRL_V12B` / `v1_ctrl_testrig`, using `PA/PB` = `SUB-3/4` `1.0 mm 12P` ZIF strips first) — supersedes the earlier staggered `P50` pogo-pin concept — for single-card `34`-pair / `k=1–12` resistance sweeps, powered-on voltage checks, and I²C capture (`0x69` / `0x20–0x27` / `0x70–0x77` / `0x50–0x57` planned). *(See [WIP Experimental Test Rig](#wip-experimental-test-rig-v1--untested-do-not-fab); not finalized even as a test rig.)*
- **Stage 3 (6-layer rigid bridge returning to `SET023023101011`):** Once Stage 1 settles lane order, `U50`, `U60`, and AC/DC coupling, double-check whether a production drawing supersedes `C SET02302310101X` rev. 6 (`"PROPOSAL DRAWING"`; Issue #4 footprint already locked to `0.40 × 1.50 mm` pads, `3.42 mm` row spacing, `Ø1.25 / Ø1.35 / Ø2.15` round pegs, `52.50 mm` peg span, `2.70 × 3.60 mm` right solder tab) and build a straight-through cross-face 6-layer hard bridge with `0201` series pads (populate `100 nF` or `0 Ω` as proven) and `k=1–12` breakout/clock support.
- **Stage 4 (Once verified):** Tune SI for 23–25 Gbps (taking layout inspiration from [`Open-NVHS-Bridge`](https://github.com/xrosslink-labs/Open-NVHS-Bridge) — thinner 1.2 mm 6-layer controlled-impedance stackup, VIPPO/antipads, glass-weave skew mitigation, dense GND stitching), publish complete KiCad project & BOM, and explore 3-slot / 4-GPU ring (`Link 0`/`Link 1` split) options.

---

## Disclaimer & License

This is an independent hardware interoperability research project based solely on measurements of legally owned hardware and publicly available connector datasheets / open-source `amdgpu` driver interfaces. No NDA schematics or proprietary firmware are included. Probing powered GPUs carries risk of permanent damage — always verify pin alignment with diode mode before applying power.

Documentation and the `pinout_230.csv` dataset are released under **CC-BY-SA-4.0** (see [`LICENSE`](./LICENSE)). Scripts and the KiCad hardware design, when published, are intended to be licensed separately under **MIT** and **CERN-OHL-W-2.0** respectively.

If you cite or reuse this data, please keep the `SIG_A` / `SIG_B` labels (a power-off multimeter cannot establish `P/N` polarity) and do not restate any `TBD` item as a confirmed fact.

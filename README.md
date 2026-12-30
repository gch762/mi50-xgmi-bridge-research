# AMD Instinct MI50 xGMI (230-pin) Bridge Research `[WIP]`

[English](README.md) | [简体中文](README.zh-CN.md)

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

Suggested workflow: build the 230P connector symbol from `pairs.csv`, leave
`link` / `lane` / polarity as `TODO` nets, and keep any AC-coupling footprint
unfitted until the V0 continuity measurements are done.

## Scope and Related Work

This repository covers the **hardware** side only: the 230-pin xGMI / Infinity Fabric interface on the MI50 (`102-D24403` bridge, `SET023023101011` receptacle) and its power-off diode map.

- **Software side (making models actually run):** see [`nlzy/vllm-gfx906`](https://github.com/nlzy/vllm-gfx906) — a vLLM fork pinned to ROCm 6.3, now **archived**, but still the most-cited `gfx906` inference path. Its README does not cover xGMI, `102-D24403`, or connector pinouts.
- **Not covered here:** drivers, ROCm versions, quantization, or inference performance. Nothing in this repository will make a model run faster.

---

## Open Hypotheses (unverified)

Nothing in this section has been confirmed on an MI50 `102-D24403` bridge. It is kept separate from the measured Stage 0 data so that no reader (human or model) mistakes a hypothesis for a fact.

- **`U50` (`TSSOP-24`) is most likely a 4-output differential clock generator** — onsemi `NB3N51054` / IDT `841S104` family: `~80–90%` on the family, based on package, position and the adjacent `25 MHz` can; `~50–70%` on it being exactly the `NB3N51054`. Evidence: the MI100 bridge carries an identically placed `U5` whose laser marking reads `NB3N51054G`, and rotating it `180°` matches the MI50 `U50` footprint. **Not yet confirmed on an MI50 bridge** — an I²C probe at `0x69`, plus a check for `~475 Ω` on `Pin 12` (`IREF`), would settle it.
- **`68` differential pairs versus the `64` needed for two 16-lane links** — still unexplained. These 4 extra pairs are the largest open question in the Stage 0 data, and they are also what makes a 4-card topology electrically plausible.
- **`U60` (`SC-70-5`) is unidentified.** Any claim that it is an EEPROM, or a mandatory validation device, is speculation. There is **no measurement behind it**: the `0x50–0x57` I²C range appears in this project only as a *planned* probe address.

---

## Target Hardware

| Item | Detail |
| :--- | :--- |
| GPU | AMD Instinct MI50 (Vega 20, `gfx906`, `215-0914174`) — `MI60` is **unverified**, do not assume pin compatibility |
| Main Card PCB | `109-D16387-10_02` (Model: `D163`), on-card connector designator `xGMI_CON1`, SerDes fanout under `U1` |
| Reference Bridge | `102-D24403` (P/N `102D2440300 000001`, Model `D244`, 2-slot) |
| Matching Receptacle | **Amphenol ICC Slim Cool Edge `SET023023101011`** (0.65 mm pitch, 75+40 keyed, 230-pin SMT, 1.60 mm card thickness, 3.74 mm mounting ears) |
| Rated Link Bandwidth | `2 x 100 GB/s` bidirectional (~23–25 Gbps/lane theoretical) |
| Search aliases (same parts, other spellings) | `102-D24403`, `102D24403`, `102D2440300 000001`, `D244`, `109-D16387-10_02`, `D163`, `215-0914174`, `gfx906`, `MI50`, `MI60 (unverified)`, `SET023023101011`, `xGMI_CON1`, `U50`, `U101`, `R127`, `R128`, `R142`, `TP4004` |
| Reference designators seen | `U1` (main SerDes die/package), `U50` (TSSOP-24 on `102-D24403`), `U101`/`R142` (front `k=1–2`), `R127`/`R128` (back `k=1–12`), `TP4004` (near the `230`-pin end) |

### Connector compatibility (read this before buying anything)

- **Compatible:** any connector that is **0.65 mm pitch, 75 + 40 keyed, 230-pin** — the known-good part is **Amphenol ICC Slim Cool Edge `SET023023101011`** (1.60 mm card thickness, 3.74 mm mounting ears).
- **NOT compatible:** **0.60 mm pitch** `SFF-TA-1002` and the common **0.60 mm OCP / EDSFF** connector family, and the **NVIDIA 0.60 mm 124-pin NVLink** bridge connector. The pitch mismatch accumulates to several millimetres across 115 pins per side, so these cannot be adapted on a multi-layer high-speed PCB.
- **Caveat on the word "EDSFF":** do not use "EDSFF is incompatible" as a blanket statement. Some distributor catalogue text for `SET023023101011` also mentions `SFF-TA-1034` / `EDSFF` wording. The hard incompatibility is the **0.60 mm pitch OCP / `SFF-TA-1002` family and the 0.60 mm 124-pin NVLink connector**; the deciding numbers are **0.65 mm pitch, 75 + 40 keying, 230 pins, 1.60 mm board**.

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
- **Reference bridge `U50` observation (from public listing photos):**
  - On `102-D24403` (both receptacles oriented identically: long bank left, notch + short bank right), the main IC on the left near `k=1..12` is a **24-pin TSSOP-24 / SSOP-24** (`12+12`, silkscreen appears to read `U50`, exact marking TBD) flanked by dense resistor/cap arrays and a 5/6-pin SOT package.
  - That footprint looks much more like a level shifter, bus switch/buffer, I²C mux / I/O expander (addresses to probe: `0x20–0x27`, `0x70–0x77`, plus `0x50`), power sequencing glue, or small MCU than a typical 3–8 pin crypto auth IC.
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

### Does the AMD Instinct MI50 xGMI bridge (102-D24403) have a public pinout?

No. As of this writing there is no published pinout, schematic, or KiCad design for `102-D24403` (or the `102-D24403`/`102D24403`/`D244` variants) anywhere I could find, which is why this repository exists. What is public here is a **power-off multimeter map of all 230 edge fingers on the MI50 side** plus the electrical classification derived from it. The bridge-side net-to-net mapping (which finger lands on which receptacle pin, and in what order) is still **TBD**.

### Which connector fits the MI50 230-pin xGMI edge fingers?

The known-good mating part is the **Amphenol ICC Slim Cool Edge `SET023023101011`**: **0.65 mm pitch, 75 + 40 keyed, 230-pin SMT, 1.60 mm card thickness**, with 3.74 mm mounting ears. **0.60 mm pitch** parts — `SFF-TA-1002`, the common OCP/EDSFF connector family, and NVIDIA's 0.60 mm 124-pin NVLink connector — do **not** fit; the pitch error accumulates to millimetres across 115 pins per side. Note that some distributor pages for `SET023023101011` mention `SFF-TA-1034`/`EDSFF` in their catalogue text, so verify **0.65 mm / 75+40 / 230-pin / 1.60 mm** rather than trusting a family name.

### Are the xGMI AC-coupling capacitors on the MI50 card or on the 102-D24403 bridge?

They are **not** on the MI50 card. Every one of the 68 high-speed fingers reads a finite DC diode/resistance value, never `OL`, so there is no series DC-blocking capacitor in those differential lines on the MI50 PCB itself (including under the `U1` package). That leaves two possibilities: the 0201 series caps sit on the **`102-D24403` bridge backside**, or the link is **DC-coupled** end to end. Distinguishing the two needs one backside photo of a factory bridge — that is the single highest-value contribution right now.

### Why does MI50 xGMI have 68 differential pairs instead of 64?

Two 16-lane bidirectional links need `2 × (16 TX + 16 RX) = 64` pairs, but the sweep found **34 pairs per face = 68 total**, and the keying notch splits the long/short banks `21 + 13` instead of `16 + 16`. The extra 2 pairs per face are **unidentified**: candidates are a forwarded clock, spare/redundancy lanes, or sideband signalling. There is no measurement yet that separates these hypotheses, so treat any claim about the extra pairs as **unverified**.

### Is 102-D24403 passive or active, and what is the U50 IC?

It is **not provably passive**. Public listing photos show a **24-pin TSSOP-24 / SSOP-24** device silkscreened `U50` (exact marking unread), flanked by dense resistor/capacitor arrays and a 5/6-pin SOT package, next to the `k = 1–12` sideband pins. That footprint fits a level shifter, bus buffer, I²C mux / I/O expander (probe candidates `0x20–0x27`, `0x70–0x77`, `0x50`), power-sequencing glue, or a small MCU far better than a 3–8 pin crypto/auth chip. Until someone photographs the laser marking, `U50`'s exact part number and function remain **TBD**; a stronger lead is recorded under *Open Hypotheses*.

### How can I help if I own a 102-D24403 (working or broken)?

You do not need to ship it, loan it, or open it. Any **one** of these unblocks the layout: a high-resolution backside photo, an oblique macro of `U50` and the adjacent SOT, five minutes of continuity checks on a handful of pairs, or a caliper measurement of the receptacle pitch and PCB outline. Full instructions (including the correct probe points when series AC caps are present) are in [How You Can Help](#how-you-can-help), and each item has a ready-to-fill issue title.

---

## Photos Checklist (Add Your Own Original Captures)

Do **not** commit watermarked marketplace photos. Recommended original captures to place in `photos/`:
- `mi50_front_xgmi.jpg` — front `xGMI_CON1` edge fingers & serpentine traces entering `U1`
- `mi50_back_full.jpg` — full rear overview (for orientation reference)
- `mi50_back_pin2_macro.jpg` — **TBD (priority):** rear long-bank `k=1–12` (pin `2` end), including `R127`/`R128` and nearby ICs
- `mi50_front_pin1_macro.jpg` — **TBD (priority):** front long-bank `k=1–12` (pin `1` end), including `U101`/`R142` markings
- `mi50_back_pin230_macro.jpg` — rear short-bank (pin `230` end) showing `G-P-N-G` dumbbell double-via fanout (note: this end is near power inductors / `TP4004`, **not** the `k=1–12` sideband end)

---

## Original Photos (2026-12-28)

Author's own captures of an **MI100** bridge board - not the MI50 bridge. They
establish the family relationship and the mechanical layout; they do not replace
an MI50 specimen.

![MI100 bridge PCB, underside: one large centre mounting hole plus two flanking holes, U5 TSSOP-24 at the right edge, U6 at the top, U2 marked 1.5T, dense 0201 arrays along both long edges](docs/images/mi100-bridge-board-mounting-holes.jpg)

- `docs/images/mi100-bridge-board-mounting-holes.jpg` - underside of the bridge PCB:
  one large centre mounting hole with two flanking holes, `U5` (`TSSOP-24`) at the
  right edge, `U6` near the top, `U2` marked `1.5T`, and dense `0201` arrays along
  both long edges.
- `docs/images/mi100-bridge-u5-macro-blurry.jpg` - the same `U5` at higher
  magnification; the laser marking is **not** legible in this capture.

Both images are the author's own and licensed `CC BY-SA 4.0`.

## Major Open Questions

1. **Lane mapping / swizzle / dual-link boundary:** Is the main array straight-through (`Card A Front(k) <-> Card B Back(k)`), or is there lane reversal, local swizzle, or Link 0/1 crossover? What are the extra 2 pairs per side (`68` vs. `64`)?
2. **TX / RX assignment & AC coupling:** Which face is TX vs. RX (confirmable by powered-on bias/scope probing, though passive cross-face straight-through wiring works symmetrically either way), and does `102-D24403` carry series AC-coupling caps on its back side?
3. **Sideband protocol & `U50`:** Exact part number and role of `U50` (TSSOP-24) and the adjacent SOT-5/6 part (leading candidate: a 4-output differential clock generator, `NB3N51054`; see *Open Hypotheses*); functions/voltages (1.8 V vs. 3.3 V) of `k=1–12`.
4. **Remaining Stage 0 measurements:** Full per-pair `SIG_A↔SIG_B` resistance sweep across `L8–L21` and `S4–S13`; resistances on `A'`, `C` (fixed polarity), `D` (`20 MΩ`), and `E`; exact dual-slot center-to-center pitch and total board length (with `SET023023101011` mounting ears vs. 100 mm budget-fab limit).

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
| `hardware/v1-experimental-wip/` | WIP KiCad 9 `.kicad_sch` / `.svg` test-rig schematics (**`CERN-OHL-W-2.0`**, **not** finalized even as a test rig; no Gerbers) | Yes |
| `docs/images/v1-*` | Conceptual photorealistic renders + schematic previews for WIP V1 | Yes |
| `HANDOFF.md`, `POSTS.md`, `ISSUES_DRAFT.md`, `OUTREACH.md` | Internal working notes and outreach drafts | **No — git-ignored, never published** |
| `raw_photos/` | Unedited/raw captures | **No** |

Only the whitelisted files above are pushed. Internal notes are excluded by `.gitignore`, and any marketplace photo carrying a watermark or a seller URL is never committed.

---

## WIP Experimental Test Rig (V1 — Untested, Do Not Fab)

> **Important disclaimer:** Nothing in this section is confirmed on a factory `102-D24403` or tested on powered GPUs. **Even as an experimental test bench, this V1 design is NOT finalized** — stackup dielectric height (`H1`), mechanical clamp clearances, connector/ZIF choices, and sideband wiring may all change after Stage 1 measurements and fab review. **Production Gerbers are intentionally withheld** until Stage 1 low-speed sideband capture is complete. Schematics are published separately under **`CERN-OHL-W-2.0`** inside [`hardware/v1-experimental-wip/`](hardware/v1-experimental-wip/) (`0` KiCad `9.0.8` ERC errors/warnings).

### Why FPC + Clamp Instead of `SET023023101011` for V1 Testing?

Although Amphenol **`SET023023101011`** remains the confirmed compatible mating receptacle, V1 uses a passive clamped 4-layer FPC strictly as a **temporary exploration fixture** for three practical reasons:

1. **Multi-iteration trial cost:** While lane order (`straight` / `reversal` / `swizzle`), `U50`, and AC/DC coupling are still unverified, fitting every experimental PCB spin with `2× SET023023101011` plus SMT quickly approaches the cost of sourcing a used factory `102-D24403`. A passive `0`-IC `99 × 99 mm` FPC panel yields both straight and reversed strips on one spin.
2. **Modular swapping & staged debugging:** Unbolting the clamp swaps lane-order strips without desoldering receptacles, and the side `12P` soft tails plug straight into cheap `1.0 mm` bottom-contact ZIFs — starting on the `SUB-3/4` logic-analyzer probe strips and moving to the `SUB-1` controller board once voltages/protocols are known.
3. **Non-standard slim water-cooled spacing (`P = 24.0 mm`):** The author's water-cooled stack sits at **`24.0 mm`** center-to-center (not the factory `40.64 mm` 2-slot `D244` pitch). A `0.20 mm` polyimide U-bend (`Row 1 = 51.5 mm`) bridges `P = 24.0 mm` tension-free without receptacle body/ear height constraints.

**Honest trade-off:** Clamped FPC is **not** a production replacement — impedance tolerance is looser, contact consistency and high-speed reflections are worse than a commercial `SET023023101011` spring receptacle, and rigid corner standoffs are mandatory. **Once lane order and sideband behavior are proven, the final 6-layer hard bridge is still planned to return to `SET023023101011`.**

### Conceptual Photorealistic Test-State Renders (NOT real photos)

*AI-assisted studio visualizations grounded in WIP V1 CAD geometry — **not** photographs of soldered hardware, **not** final design, and **not** official AMD CAD. Package tops are intentionally left blank so no unverified IC marking is implied.*

| State 1 — Low-speed sideband probe (`SUB-3` + `24M` LA) | State 2 — Dual-card `P=24 mm` sweep rig (`SUB-1` + dual U-bend) |
| :---: | :---: |
| ![Conceptual render: State 1 low-speed sideband probe setup](docs/images/v1-test-state1-sideband-probe-concept.jpg) | ![Conceptual render: State 2 dual-card active test rig](docs/images/v1-test-state2-dualcard-sweep-concept.jpg) |

### Wired KiCad 9 Schematics (`CERN-OHL-W-2.0`, `ERC: 0 errors`)

- **Passive 4L FPC Bridge Rev 4.1 (`99 × 99 × 0.20 mm`):** [`.kicad_sch`](hardware/v1-experimental-wip/v1_fpc_bridge_wip.kicad_sch) · [`.svg`](hardware/v1-experimental-wip/v1_fpc_bridge_wip.svg) — `Row 1` (`51.5 mm` straight) + `Row 2` (`46.0 mm` tight-coupled reversal), `12P` sideband soft tails (`Ø1.20 mm` tear-stop holes), `L2` anti-pad pullback.
- **2L FR-4 Control & Debug 4-in-1 Panel (`100 × 100 × 1.60 mm`):** [`.kicad_sch`](hardware/v1-experimental-wip/v1_ctrl_testrig.kicad_sch) · [`.svg`](hardware/v1-experimental-wip/v1_ctrl_testrig.svg) — `4× 12P` bottom-contact ZIFs, unconfirmed `U50` placeholder + universal clock terminations, `U40` 3.3 V LDO, safe `1 kΩ / 10 kΩ` `PRSNT#` header, `U60`/`SUB-2` (`DNP`), and `SUB-3/4` probe strips.

![V1-FPC Rev 4.1 WIP schematic preview](docs/images/v1-fpc-bridge-wip-schematic.png)
![V1-CTRL Test Rig WIP schematic preview](docs/images/v1-ctrl-testrig-schematic.png)

*(All `U50`, `CLK`, `I²C 0x69`, `PRSNT#`, lane-order, and Laplace `78–91.5 Ω` labels in these WIP schematics are unverified hypotheses / estimates.)*

---

## Planned Roadmap

- **Stage 1 (`$0`):** Finish `L8–L21` / `S4–S13` intra-pair resistance sweep, photograph `k=1–12` pin-1/pin-2 ends + IC markings, collect Linux dual-card baseline (`dmesg`, `/sys/class/drm/card*/device/xgmi_*`, `amd-smi xgmi`, `amd-smi metric --xgmi-err`), and optionally X-ray a bare MI50 PCB to inspect fanout under `U1`.
- **Stage 2 (Low-cost probe):** 2-layer staggered **P50 pogo-pin breakout** covering `k=1–15` (~9.1 mm span, 3 staggered rows at 1.95 mm pitch) + 3D-printed edge clamp; powered-on voltage, I²C/SMBus capture, and `L1` DC bias / scope checks.
- **Stage 3 (V1 Experimental 6-layer bridge):** Straight-through cross-face main array (`A_back <-> B_front` on connector-side outer layer, `A_front <-> B_back` on opposite outer layer to eliminate through-hole via stubs), **0201 series pads** on every differential pair (populate `100 nF` first, swap to `0 Ω` if needed), and **`k=1–12` broken out to 2.54 mm headers** for external jumper/MCU testing.
- **Stage 4 (Once verified):** Tune SI for 23–25 Gbps (taking layout inspiration from [`Open-NVHS-Bridge`](https://github.com/xrosslink-labs/Open-NVHS-Bridge) — thinner 1.2 mm 6-layer controlled-impedance stackup, VIPPO/antipads, glass-weave skew mitigation, dense GND stitching), publish complete KiCad project & BOM, and explore 3-slot / 4-GPU ring (`Link 0`/`Link 1` split) options.

---

## Disclaimer & License

This is an independent hardware interoperability research project based solely on measurements of legally owned hardware and publicly available connector datasheets / open-source `amdgpu` driver interfaces. No NDA schematics or proprietary firmware are included. Probing powered GPUs carries risk of permanent damage — always verify pin alignment with diode mode before applying power.

Documentation and the `pinout_230.csv` dataset are released under **CC-BY-SA-4.0** (see [`LICENSE`](./LICENSE)). Scripts and the KiCad hardware design, when published, are intended to be licensed separately under **MIT** and **CERN-OHL-W-2.0** respectively.

If you cite or reuse this data, please keep the `SIG_A` / `SIG_B` labels (a power-off multimeter cannot establish `P/N` polarity) and do not restate any `TBD` item as a confirmed fact.

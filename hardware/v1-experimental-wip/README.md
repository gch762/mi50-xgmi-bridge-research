# V1 Experimental Test Rig `[WIP / UNTESTED / DO NOT FAB]`

[English](#english) | [简体中文](#简体中文) · [Back to README](../../README.md)

---

## English

> **Status: Experimental work-in-progress — NOT tested on powered hardware, NOT confirmed against a factory `102-D24403`, NOT finalized even as a test rig, and NOT ready for fabrication.** Fab stackup (`H1`), mechanical clamps, ZIF/connector selection, and sideband routing may all still change before Stage 1 sign-off. Production Gerbers and EasyEDA import archives are intentionally **withheld** until Stage 1 low-speed sideband capture confirms `k=1–12` voltages, `I²C` addresses, and AC/DC coupling.

### Why Clamped 4L FPC Instead of `SET023023101011` for V1?

`SET023023101011` remains the drawing-matched candidate receptacle for a **final** 6-layer hard bridge. V1 temporarily uses a passive clamped FPC (`0` ICs) to:

1. **Control multi-iteration trial cost:** Avoid paying for `2× SET023023101011` + SMT on every speculative lane-order spin before Stage 1 is solved.
2. **Swap & debug modularly:** Unbolt clamps to swap passive strips without desoldering receptacles, and route the side `12P` soft tails into cheap `1.0 mm` bottom-contact ZIFs (`PA`/`PB` probe strips first, `CTRL_V12B` controller later).
3. **Fit non-standard slim water-cooled spacing (`P = 24.0 mm`):** Bridge a `24.0 mm` card stack (vs. factory `40.64 mm` 2-slot `D244`) without receptacle body/ear height clashes.

**Honest trade-off:** Clamped FPC has looser impedance control and worse contact consistency / high-speed reflections than a commercial `SET023023101011` spring receptacle; rigid corner standoffs are mandatory, and a production bridge should return to `SET023023101011`.

### What Is Included (`CERN-OHL-W-2.0`)

These hardware schematics and notes are licensed separately under **`CERN-OHL-W-2.0`** (the Stage 0 measurement dataset and Markdown docs remain **`CC-BY-SA-4.0`**).

| File | Description | KiCad 9.0.8 ERC |
| :--- | :--- | :--- |
| [`../../docs/FPC_RATIONALE_AND_RELIABILITY.md`](../../docs/FPC_RATIONALE_AND_RELIABILITY.md) | **Why clamped 4L FPC + honest reliability & future-build viability matrix (EN/ZH)**, with V1.3 water-cooled hero, exploded, SOP, slice-audit & X-stage renders. | Docs / PNGs |
| [`clamp-v1.3/README.md`](clamp-v1.3/README.md) | **`MI50-R45-CLAMP-V1.3`** true `0.4 mm` zero-support FDM clamp (`48/26` solids, `0` clash, `18/18` watertight STLs, **`print pending`**): sanitized BOM, print settings, parametric CadQuery scripts, audit JSONs & Pre-release link (`v0.2.0-clamp-v1.3-wip`). | CAD Verified |
| [`BUILD_TEST_GUIDE.md`](BUILD_TEST_GUIDE.md) | **START HERE — Simplified illustrated safety & test guide (ZH/EN)** for **Rev 4.5** monolithic passive probe (`90 × 80 × 0.20 mm`, `KEY_X = 60.00 mm`, `K75↔S1 = 3.925 mm`, balanced orthogonal `L4`, `2×` separate `5.30 × 13.00 mm` `0.10 mm` back PI stiffeners) + **`CTRL_V12B`** cut-lane / `C19269355` bottom-contact ZIF warnings. **Do NOT blind-fab expecting 25 Gbps xGMI.** | Docs / PNGs |
| [`v1_ctrl_testrig.kicad_sch`](v1_ctrl_testrig.kicad_sch) / [`v1_ctrl_testrig.svg`](v1_ctrl_testrig.svg) | 2-layer `1.60 mm` FR-4 4-in-1 bench control & debug rig (`100 × 100 mm`, referred to as **`CTRL_V12B`** in the assembly map / guide, where `SUB-3/4` = `PA/PB`): `4× 12P` bottom-contact flip-lock ZIF breakouts (`SUB-1`), unconfirmed `U50` clock-gen placeholder + `4×` universal termination banks (`0 Ω/33 Ω`, `DNP/49.9 Ω`, `100 nF/0 Ω`), `U40` 3.3 V LDO + safe `1 kΩ / 10 kΩ` `PRSNT#` pull-down header, `U60` (`DNP`), `SUB-2` universal `TSSOP-24` breakout (`DNP`), and `SUB-3/4` `12P` logic-analyzer probe strips. | `0` errors, `0` warnings |

*(Superseded **Rev 4.1** files were removed from `main` to prevent accidental fabrication; see [`CHANGELOG.md`](../../CHANGELOG.md) or Git history.)*

### Rev 4.5 Reference Visuals (English)

![DO NOT BLIND-FAB: Rev 4.5 WIP probe reference and 5 hard pitfalls](../../docs/images/v1-rev45-do-not-fab-warning-en.png)

| Rev 4.5 4-Layer Overview (`90 × 80 × 0.20 mm` monolithic straight) | Key Notch (`3.925 mm`), ZIF Tail PI & Bend Envelope |
| :---: | :---: |
| ![Rev 4.5 4-layer overview](../../docs/images/v1-fpc-rev45-layers-en.png) | ![Rev 4.5 notch, ZIF tail and bend details](../../docs/images/v1-fpc-rev45-details-bend-en.png) |

| Cross-Face U-Bend, Bottom-Contact ZIF & Safe Wiring | `CTRL_V12B` Cut-Lane & Staged Assembly Map |
| :---: | :---: |
| ![U-bend topology, ZIF orientation and safe bench wiring](../../docs/images/v1-fpc-rev45-mating-zif-guide-en.png) | ![CTRL_V12B assembly map](../../docs/images/v1-ctrl-v12b-assembly-map-en.png) |

<p align="center"><a href="../../docs/images/v1-fpc-rev45-fit-check-en.png"><img src="../../docs/images/v1-fpc-rev45-fit-check-en.png" width="540" alt="Rev 4.5 1:1 fit-check reference preview (not a production file)"></a><br><em>Rev 4.5 1:1 fit-check reference preview (click for full A4 resolution — not a production file).</em></p>

![V1-CTRL Test Rig WIP schematic preview](../../docs/images/v1-ctrl-testrig-schematic.png)

<details>
<summary>Early AI-assisted concept visualizations · unbuilt and NOT final Rev 4.5 geometry</summary>

| Concept: dual-card `P = 24 mm` xGMI test rig *(WIP)* | Concept: single-card sideband probe (`24M` LA) |
| :---: | :---: |
| ![Early concept visualization: dual-card xGMI FPC test rig](../../docs/images/v1-test-state2-dualcard-sweep-concept.jpg) | ![Early concept visualization: single-card low-speed sideband probe](../../docs/images/v1-test-state1-sideband-probe-concept.jpg) |

*Concept visualizations only — AI-assisted renders, **NOT** real soldered hardware, **NOT** the final Rev 4.5 monolithic layout, and **NOT** official AMD CAD (IC tops intentionally blank).*

</details>

### Measured Facts vs. Unverified Hypotheses

- **Grounded in Stage 0 measurements:** `230P` pin classes (`A`, `B`, `A'`, `A_iso`, `C`, `D`, `E`, `GND`), `0.325 mm` front/back stagger, and `1.0 mm 12P` bottom-contact ZIF mechanical fanout.
- **Unverified hypotheses (DO NOT assume confirmed):** `U50 = NB3N51054DTR2G / 841S104`, `I²C 0x69`, `CLK0–CLK3` assignment to `F-K6/K7`, `PRSNT#` / `RESET#` roles, `U60` identity, exact lane ordering (`straight` / `reversed` / `swizzle`), and analytical impedance estimates (`w = 0.080 / s = 0.120 mm → ~66–93 Ω @ h = 25–50 µm`, or `~78–91.5 Ω @ H1 = 36–50 µm`; **not** fab-measured or field-solved). Note also that Rev 4.5 requires `1/3 oz` copper, separate `0.10 mm` back PI stiffener verification, and the outer-wrap bend arc (`40.53 mm`) exceeds the `38.0 mm` orthogonal bend zone at `P = 24.0 mm`.

### Safety Warnings

- **Never** dead-short unknown `k = 1–12` pins to `GND` (use `10 kΩ` / `1 kΩ` series probes only after measuring live `V_DC`).
- Auto-scan excitation must stay clamped to **`≤ 1.0–1.2 V / ≤ 0.5–1 mA`**; check true shorts in `Ω` mode **`≤ 2 Ω`** (not buzzer mode).
- `U50`, `I²C` pull-ups (`4.7 kΩ`), `U60`, and `U_BRK` default to **DNP / isolated** until Stage 1 confirms voltage rails and device IDs.
- **Do NOT** twist both Rev 4.5 `3.1 mm` flex necks directly into the `MAIN` ZIF row.

---

## 简体中文

> **状态：WIP 实验性测试方案 —— 尚未在带电硬件验证，未与原厂 `102-D24403` 实锤核对，即使作为测试版也未必是最终定型（叠层 `H1`、夹具、连接器/ZIF 选型与边带接线均可能继续调整），请勿直接投产。** 在第 1 关低速抓包确认 `k=1–12` 电压、`I²C` 地址与 AC/DC 耦合之前，**暂不公开生产 Gerber 与一键打板压缩包**。

### 为什么 V1 测试板暂不选 `SET023023101011` 而用压接 FPC？

`SET023023101011` 仍是最终 6 层硬桥的图纸匹配母座。V1 临时使用 `0` 颗 IC 的压接 FPC，是为了：（1）避免线序实锤前每版试错都花掉 `2× SET023023101011` + SMT 成本；（2）便于松开压条换直连/倒序条带，并通过 `1.0 mm` ZIF 软尾灵活切换 `SUB-3/4` 点测与 `SUB-1` 电控；（3）零拉力适配 **`P = 24.0 mm`** 非标超薄水冷卡距（vs. 原厂 `40.64 mm`）。**代价：** 阻抗管控和压接反射劣于商业母座，必须用刚性铜柱锁紧；线序与协议实锤后最终硬桥仍回归 `SET023023101011`。

### 文件清单（独立许可证 `CERN-OHL-W-2.0`）

- **[`../../docs/FPC_RATIONALE_AND_RELIABILITY.md`](../../docs/FPC_RATIONALE_AND_RELIABILITY.md)**：**为什么用 FPC、真实可靠性评估与未来/他人装机可行性（中英双语）**，含双水冷 `P = 24.0 mm` 外观、爆炸图、6 步装夹与切片核验图。
- **[`clamp-v1.3/README.md`](clamp-v1.3/README.md)**：**`MI50-R45-CLAMP-V1.3` 纯 `0.4 mm` 零支撑 FDM 压具**（`48/26` 实体 0 干涉、`18/18` 水密 STL，**待首件打印**）：脱敏 BOM、打印参数、参数化源码、审计 JSON 与 Pre-release 下载。
- **[`BUILD_TEST_GUIDE.md`](BUILD_TEST_GUIDE.md)**：**优先必看——Rev 4.5 简化图文防踩坑手册**（包含 5 大硬风险、四层与缺口/软尾/弯折图、U 弯跨面方向、`C19269355` 底接防反图与 `CTRL_V12B` 分阶段测试流程）。
- [`v1_ctrl_testrig.kicad_sch`](v1_ctrl_testrig.kicad_sch) / [`v1_ctrl_testrig.svg`](v1_ctrl_testrig.svg)：2 层 `1.60 mm` FR-4 四合一电控测试板原理图（`100 × 100 mm`，即装配图与手册中的 **`CTRL_V12B`**，其中 **`SUB-3/4` = `PA/PB`**；KiCad `9.0.8` ERC `0` 错误、`0` 警告）。

### Rev 4.5 中文参考图（非生产文件）

![DO NOT BLIND-FAB：Rev 4.5 WIP 探路参考与 5 大硬风险警示](../../docs/images/v1-rev45-do-not-fab-warning.png)

| Rev 4.5 四层铜皮总览（`90 × 80 × 0.20 mm` 一体直连） | 键位缺口（`3.925 mm`）、软尾 PI 与弯折细节 |
| :---: | :---: |
| ![Rev 4.5 四层总览](../../docs/images/v1-fpc-rev45-layers.png) | ![Rev 4.5 缺口软尾与弯折细节](../../docs/images/v1-fpc-rev45-details-bend.png) |

| 跨面 U 弯拓扑、ZIF 底接防反与安全接线 | `CTRL_V12B` 切板与分阶段装配图 |
| :---: | :---: |
| ![U 弯方向、ZIF 防反与安全接线](../../docs/images/v1-fpc-rev45-mating-zif-guide.png) | ![CTRL_V12B 装配图](../../docs/images/v1-ctrl-v12b-assembly-map.png) |

<p align="center"><a href="../../docs/images/v1-fpc-rev45-fit-check.png"><img src="../../docs/images/v1-fpc-rev45-fit-check.png" width="540" alt="Rev 4.5 1:1 试装参考预览（非生产文件）"></a><br><em>Rev 4.5 1:1 试装参考预览（点击查看 A4 原图，非生产文件）。</em></p>

*（文中 `U50`、`CLK`、`I²C 0x69`、`PRSNT#`、线序及解析阻抗估算均为未验证假设：`w=0.080/s=0.120 mm` 在 `h=25–50 µm` 下粗估 `~66–93 Ω` [`H1=36–50 µm` 下 `~78–91.5 Ω`]，均非板厂实测或场解算；切勿将 Rev 4.5 弯折后的 `3.1 mm` 短尾强扭直插 `MAIN` 板。）*

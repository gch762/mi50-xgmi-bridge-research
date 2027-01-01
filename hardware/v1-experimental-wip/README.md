# V1 Experimental Test Rig `[WIP / UNTESTED / DO NOT FAB]`

[English](#english) | [简体中文](#简体中文)

---

## English

> **Status: Experimental work-in-progress — NOT tested on powered hardware, NOT confirmed against a factory `102-D24403`, NOT finalized even as a test rig, and NOT ready for fabrication.** Fab stackup (`H1`), mechanical clamps, ZIF/connector selection, and sideband routing may all still change before Stage 1 sign-off. Production Gerbers and EasyEDA import archives are intentionally **withheld** until Stage 1 low-speed sideband capture confirms `k=1–12` voltages, `I²C` addresses, and AC/DC coupling.

### Why Clamped 4L FPC Instead of `SET023023101011` for V1?

`SET023023101011` remains the confirmed compatible mating receptacle for a **final** 6-layer hard bridge. V1 temporarily uses a passive clamped FPC (`0` ICs) to (1) avoid paying for `2× SET023023101011` + SMT on every speculative lane-order spin before Stage 1 is solved, (2) swap straight/reversed strips and attach `SUB-3/4` probe strips or `SUB-1` via cheap `1.0 mm` ZIF tails without desoldering receptacles, and (3) fit a custom **`P = 24.0 mm`** slim water-cooled card pitch (vs. factory `40.64 mm`). **Trade-off:** weaker impedance control and higher contact/reflection risk than a commercial spring receptacle — rigid corner standoffs are required, and a production bridge should return to `SET023023101011`.

### What Is Included (`CERN-OHL-W-2.0`)

These hardware schematics and notes are licensed separately under **`CERN-OHL-W-2.0`** (the Stage 0 measurement dataset and Markdown docs remain **`CC-BY-SA-4.0`**).

| File | Description | KiCad 9.0.8 ERC |
| :--- | :--- | :--- |
| [`BUILD_TEST_GUIDE.md`](BUILD_TEST_GUIDE.md) | **START HERE — Simplified illustrated safety & test guide (ZH/EN)** for **Rev 4.5** monolithic passive probe (`90 × 80 × 0.20 mm`, `KEY_X = 60.00 mm`, `K75↔S1 = 3.925 mm`, balanced orthogonal `L4`, `2×` separate `5.30 × 13.00 mm` `0.10 mm` back PI stiffeners) + **`CTRL_V12B`** cut-lane / `C19269355` bottom-contact ZIF warnings. **Do NOT blind-fab expecting 25 Gbps xGMI.** | Docs / PNGs |
| [`v1_fpc_bridge_wip.kicad_sch`](v1_fpc_bridge_wip.kicad_sch) / [`v1_fpc_bridge_wip.svg`](v1_fpc_bridge_wip.svg) | **[SUPERSEDED Rev 4.1 draft — DO NOT FAB]** Older passive 4-layer `0.20 mm` PI flex bridge architecture (`99 × 99 mm` asymmetric: `51.5 mm` straight `Row 1` + `1.5 mm` cut lane + `46.0 mm` reversal `Row 2`, `0` ICs, `12P` sideband soft tails with `Ø1.20 mm` tear-stop holes, `L2` anti-pad pullback). Superseded by Rev 4.5 reference views in `BUILD_TEST_GUIDE.md`. | `0` errors, `0` warnings |
| [`v1_ctrl_testrig.kicad_sch`](v1_ctrl_testrig.kicad_sch) / [`v1_ctrl_testrig.svg`](v1_ctrl_testrig.svg) | 2-layer `1.60 mm` FR-4 4-in-1 bench control & debug rig (`100 × 100 mm`): `4× 12P` bottom-contact flip-lock ZIF breakouts (`SUB-1`), unconfirmed `U50` clock-gen placeholder + `4×` universal termination banks (`0 Ω/33 Ω`, `DNP/49.9 Ω`, `100 nF/0 Ω`), `U40` 3.3 V LDO + safe `1 kΩ / 10 kΩ` `PRSNT#` pull-down header, `U60` (`DNP`), `SUB-2` universal `TSSOP-24` breakout (`DNP`), and `SUB-3/4` `12P` logic-analyzer probe strips. | `0` errors, `0` warnings |

### Measured Facts vs. Unverified Hypotheses

- **Grounded in Stage 0 measurements:** `230P` pin classes (`A`, `B`, `A'`, `A_iso`, `C`, `D`, `E`, `GND`), `0.325 mm` front/back stagger, zero on-card series AC caps on the 68 high-speed pairs, and `1.0 mm 12P` bottom-contact ZIF mechanical fanout.
- **Unverified hypotheses (DO NOT assume confirmed):** `U50 = NB3N51054DTR2G / 841S104`, `I²C 0x69`, `CLK0–CLK3` assignment to `F-K6/K7`, `PRSNT#` / `RESET#` roles, `U60` identity, exact lane ordering (`Row 1` vs `Row 2` vs swizzle), and the `2D` Laplace impedance estimate (`W = 0.080 / S = 0.120 mm → 78–91.5 Ω @ H1 = 36–50 µm`, **not** fab-measured).

### Safety Warnings

- **Never** dead-short unknown `k=1–12` pins to `GND` (use `10 kΩ` / `1 kΩ` series probes only after measuring live `V_DC`).
- Auto-scan excitation must stay clamped to **`≤ 1.0–1.2 V / ≤ 0.5–1 mA`**; check true shorts in `Ω` mode **`≤ 2 Ω`** (not buzzer mode).
- `U50`, `I²C` pull-ups (`4.7 kΩ`), `U60`, and `U_BRK` default to **DNP / isolated** until Stage 1 confirms voltage rails and device IDs.

---

## 简体中文

> **状态：WIP 实验性测试方案 —— 尚未在带电硬件验证，未与原厂 `102-D24403` 实锤核对，即使作为测试版也未必是最终定型（叠层 `H1`、夹具、连接器/ZIF 选型与边带接线均可能继续调整），请勿直接投产。** 在第 1 关低速抓包确认 `k=1–12` 电压、`I²C` 地址与 AC/DC 耦合之前，**暂不公开生产 Gerber 与一键打板压缩包**。

### 为什么 V1 测试板暂不选 `SET023023101011` 而用压接 FPC？

`SET023023101011` 仍是最终 6 层硬桥的已知兼容母座。V1 临时使用 `0` 颗 IC 的压接 FPC，是为了：（1）避免线序实锤前每版试错都花掉 `2× SET023023101011` + SMT 成本；（2）便于松开压条换直连/倒序条带，并通过 `1.0 mm` ZIF 软尾灵活切换 `SUB-3/4` 点测与 `SUB-1` 电控；（3）零拉力适配 **`P = 24.0 mm`** 非标超薄水冷卡距（vs. 原厂 `40.64 mm`）。**代价：** 阻抗管控和压接反射劣于商业母座，必须用刚性铜柱锁紧；线序与协议实锤后最终硬桥仍回归 `SET023023101011`。

### 文件清单（独立许可证 `CERN-OHL-W-2.0`）

- **[`BUILD_TEST_GUIDE.md`](BUILD_TEST_GUIDE.md)**：**优先必看——Rev 4.5 简化图文防踩坑手册**（包含 `Rev 4.1 → Rev 4.5` 警示对比卡、四层与缺口/软尾/弯折图、U 弯跨面方向与 `C19269355` 底接防反图、`CTRL_V12B` 切板装配图与分阶段测试流程）。
- [`v1_fpc_bridge_wip.kicad_sch`](v1_fpc_bridge_wip.kicad_sch) / [`v1_fpc_bridge_wip.svg`](v1_fpc_bridge_wip.svg)：**【旧版 Rev 4.1 已取代，请勿照图打样】** 早期 4 层 `0.20 mm` PI 无源柔性桥架构图（`99 × 99 mm` 非对称：`R1 = 51.5 mm` 直连 + `1.5 mm` 剪道 + `R2 = 46.0 mm` 倒序，`0` 颗 IC，`Ø1.20 mm` 止裂圆孔 + `12P` 侧边软尾，`L2` 金手指区挖空）。最新参考结构已更新为 `Rev 4.5`（见 `BUILD_TEST_GUIDE.md`）。
- [`v1_ctrl_testrig.kicad_sch`](v1_ctrl_testrig.kicad_sch) / [`v1_ctrl_testrig.svg`](v1_ctrl_testrig.svg)：2 层 `1.60 mm` FR-4 四合一电控测试板原理图（`100 × 100 mm`：`4× 12P` 下接翻盖 ZIF 转 `2×6P`、`U50` 假设占位时钟发生器与 4 路通用端接、`U40` 3.3 V LDO、`PRSNT#` `1 kΩ/10 kΩ` 安全下拉、`U60` 与 `SUB-2 TSSOP-24` 转接板默认 DNP、`SUB-3/4` 抓包点测小条）。

两份原理图均通过 **KiCad `9.0.8` `kicad-cli sch erc`（`0` 错误、`0` 警告）**；所有未实锤信号名（`NB3N51054`、`0x69`、`CLK`、`PRSNT#`）及 `85 Ω`（`78–91.5 Ω` 拉普拉斯估算）均已显式标注为假设/待核实。

# MI50 Rev 4.5（WIP 探路治具）简化图文防踩坑手册 / Simplified Safety & Test Guide

> **🛑 DO NOT BLIND-FAB / 请勿盲目打样！**  
> 本页仅用于**防止社区朋友误用旧版 `Rev 4.1` 或误把未验证的 `Rev 4.5` 当作“可直接跑通 25 Gbps xGMI 的成品桥”去打样烧卡**。  
> **目前暂不公开生产 Gerber / CAM ZIP。** 正式双卡高速桥在完成阶段 1 低速抓包与映射确认后，仍计划回归 **`2× SET023023101011` 的 6 层控阻刚性短桥**。

---

## 1. 为什么别直接照图打样？（Rev 4.1 → Rev 4.5 警示）

![DO NOT BLIND-FAB warning card: Rev 4.1 superseded by Rev 4.5 WIP probe](../../docs/images/v1-rev45-do-not-fab-warning.png)

**核心更迭（旧版 Rev 4.1 `v1_fpc_bridge_wip.kicad_sch` / `.svg` 已从 `main` 当前目录移除，防误打样；可查 Git 历史）：**
- **Rev 4.1（旧，已取代）**：`99 × 99 mm` 多区拼板（`R1+R2` 需手剪）、`Ø1.20 mm` 止裂圆孔、`L2` 手指下挖空、`L4` 全空不对称。
- **Rev 4.5（当前 WIP 探路参考，仍未实测/未控阻）**：`90.0 × 80.0 × 0.20 mm` 一体单片（仅 `R1` 直连，0 手工切线）；统一键位 `KEY_X = 60.00 mm`（`K75↔S1 = 3.925 mm`，`端 B − 端 A = +0.325 mm`）；两端圆底缺口 `1.40 × 6.80 mm (R0.70)`；`L2/L3` 连续实心地 + `L4` 正交地条平衡铜率（`13.90%` vs `L1 15.34%`）；`2` 条独立背面 `0.10 mm` PI 补强（各 `5.30 × 13.00 mm`，目标总厚 `0.30 ± 0.03 mm`）。

**现在直接打样插双卡会踩的 5 个硬坑：**
1. **只接了一半针脚**：单片仅连 `115 / 230` 针（`卡 0 背 ↔ 卡 1 正`）；完整双向需要两片一内一外。
2. **线序与极性仍未证实**：Issue #2 仍无原厂桥通断回传；直连（R1）、整段倒序（R2）、局部重排及 `P/N` 极性都未排除，**勿默认 xGMI 自动翻转极性**。
3. **时钟与耦合盲区**：同族 MI100 桥照片已实锤 `NB3N51054G`（4 路 `100 MHz` 时钟，`I²C 0x69`），而 MI50 原桥背面有无 `0201` AC 耦合电容、`U60`（`SC-70-5`）真实身份均未证实。
4. **阻抗盲飞 + 端头反射**：`w=0.080 / s=0.120 mm` 在 `0.20 mm` 4 层 FPC 上若为 `h=25–50 µm` 粗估 `Zdiff ≈ 66–93 Ω`（`H1=36–50 µm` 约 `78–91.5 Ω`，**均非实测/非场解算**），且需选 **`1/3 oz`**（`0.080 mm` 低于 `1/2 oz` 常规最小线宽 `3.5 mil`）；`4.40 mm` 压接铜指在 `12.5 GHz` 下电长度约 `0.30 λ` 容性突变明显。
5. **双片弯折与软尾颈**：目标 `P = 24.0 mm` 时，**内塞片**弧长 `34.87 mm < 38.0 mm` 纯弯区，但**外包片**弧长 `40.53 mm` 会超 `2.53 mm`（吃入平直余量）；软尾减去 `5.30 mm` PI 后自由颈仅 **`3.1 mm`**，严禁硬扭直插主控板。

---

## 2. Rev 4.5 新版正确参考图（WIP，非生产文件）

| 四层铜皮总览（L1–L4） | 键位缺口、软尾 PI 与弯折细节 |
| :---: | :---: |
| ![Rev 4.5 4-layer overview](../../docs/images/v1-fpc-rev45-layers.png) | ![Rev 4.5 notch, ZIF tail and bend details](../../docs/images/v1-fpc-rev45-details-bend.png) |

![Rev 4.5 1:1 fit-check reference preview](../../docs/images/v1-fpc-rev45-fit-check.png)

*(说明：补强片 `pib_0.1.gbr` 不会在常规 EDA 3D 预览里显示，打样时必须核对实际制造层的 2 条背面 `0.10 mm` PI 补强与网页补强勾选。)*

---

## 3. 正确跨面 U 弯方向、ZIF 防反与安全接线

![U-bend mating topology, C19269355 ZIF bottom-contact orientation and safe bench wiring](../../docs/images/v1-fpc-rev45-mating-zif-guide.png)

- **跨面配对（不是同面对同面）**：`Front ↔ Back`。两片相同 Rev 4.5 互为 180° 刚体旋转即可同时覆盖内/外侧，无需镜像 Gerber。
- **命名避坑**：Rev 4.5 **`End A = 卡背 Back`、`End B = 卡正 Front`**，与 [`docs/pairs.csv`](../../docs/pairs.csv) 中 `row A = Front / row B = Back` **相反**。
- **ZIF 底接方向（`C19269355`）**：**金手指面（`F.Cu`）朝下、背面 PI 补强朝上**；`PA ↔ End A (P1=K1..P12=GND)`，`PB ↔ End B (P1=GND..P12=K1)`。

---

## 4. `CTRL_V12B` 简化切板与分阶段测试流程

*（命名说明：`CTRL_V12B` 与本目录保留的 [`v1_ctrl_testrig`](v1_ctrl_testrig.kicad_sch) 原理图为同一块板，其中 `PA / PB` 对应原理图中的 `SUB-3 / SUB-4`。）*

![CTRL_V12B 2L FR-4 assembly and cut-lane map](../../docs/images/v1-ctrl-v12b-assembly-map.png)

1. **阶段 1（低成本必做）**：沿 `X=69`、`Y=33`、`Y=67` 无铜带切出 `PA`/`PB` 两块小板，只焊 `2× C19269355` + `2× 1×12P` 排针（先焊塑壳座、查无连锡、再焊排针；严禁吊拉 `3.1 mm` 软尾颈）。
2. **断电基线**：用 **`Ω` 档 `≤ 2 Ω`（禁用蜂鸣档，防误判 `~42 Ω` 低阻电源轨）**核对地脚连通、`K1–K11` 彼此及对地绝缘、以及悬空 `End B` 上 34 对阻值（排查 `68 vs 64` 异常对）。
3. **单卡带电低速侦察（不挂第二张卡）**：
   - 万用表 `DC V` 高阻档先确认 `K1–K11` 是 `1.8 V` 还是 `3.3 V`，并对比 `Front/Back` 静态共模偏置以佐证 DC/AC 耦合；
   - 笔记本**拔电源用电池**接 `24M 8CH` 逻辑分析仪（`1.8 V` 卡需支持 `1.8 V` 阈值款），抓开机 / `amdgpu` / `rocm-smi` 时的 `I²C`（`0x69`, `0x50–57`, `0x20–27`, `0x70–77`）；若静默无帧，对疑似高电平脚仅用 **`10 kΩ → 1 kΩ` 弱下拉**试探 `PRSNT#`（**绝不直接短地**）。
4. **阶段 2（仅在抓到 `0x69` 后）**：焊 `MAIN` 区 `NB3N51054DTR2G` + `25 MHz` + `TLV70033` + `475 Ω`（`470 Ω` 可替；**`R_IREF_OPT` 永不短接**；`R_PU` 先确认电压域）。验证 `ACK` 和 `100 MHz` 输出（需 `≥ 500 MHz` 示波器）后，再转去做 **6 层控阻刚性短桥 + `2× SET023023101011`**。

*(Any automated continuity/resistance scanner connected to MI50 must stay strictly powered-off and clamped to **≤ 1.0–1.2 V, ≤ 0.5–1.0 mA** — no AC coupling caps exist on the GPU card.)*

---

## English Quick Summary (Do Not Blind-Fab)

**English-labeled diagrams:** [warning card](../../docs/images/v1-rev45-do-not-fab-warning-en.png) · [4-layer overview](../../docs/images/v1-fpc-rev45-layers-en.png) · [notch / ZIF / bend details](../../docs/images/v1-fpc-rev45-details-bend-en.png) · [1:1 fit-check](../../docs/images/v1-fpc-rev45-fit-check-en.png) · [U-bend & ZIF guide](../../docs/images/v1-fpc-rev45-mating-zif-guide-en.png) · [CTRL_V12B assembly map](../../docs/images/v1-ctrl-v12b-assembly-map-en.png)

- The old **Rev 4.1** schematic (`v1_fpc_bridge_wip.kicad_sch` / `.svg`) has been **removed from `main`** (recoverable from Git history) and superseded by the **Rev 4.5** monolithic passive probe layout shown above (`90 × 80 × 0.20 mm`, `KEY_X = 60.00 mm`, `K75↔S1 = 3.925 mm`, balanced orthogonal `L4`, `2×` separate `5.30 × 13.00 mm` `0.10 mm` back PI stiffeners).
- **Do NOT fabricate expecting working 25 Gbps xGMI:** Rev 4.5 covers only **115 / 230 pins**, has **no verified lane map / polarity / AC-vs-DC proof / `U50` / `U60`**, **uncontrolled impedance** (`~66–93 Ω` rough estimate across `h=25–50 µm`, or `~78–91.5 Ω` across `H1=36–50 µm`; requires `1/3 oz` copper), long `4.40 mm` finger capacitance at `12.5 GHz`, an outer-wrap bend arc (`40.53 mm`) exceeding the `38.0 mm` flat-free bend zone at `P = 24.0 mm`, and a short `3.1 mm` flex neck.
- **No production Gerbers are published.** Always verify continuity with **`Ω ≤ 2 Ω`** (not buzzer mode), clamp any auto-scanner to **`≤ 1.0–1.2 V, ≤ 0.5–1.0 mA`**, run the `24M` logic analyzer on a **battery-powered laptop** after confirming `1.8 V` vs `3.3 V`, never dead-short `PRSNT#` or `R_IREF_OPT`, and **never** twist both Rev 4.5 tails directly into the `CTRL_V12B` `MAIN` ZIF row.
- License: Docs & diagrams `CC-BY-SA-4.0`; WIP schematics `CERN-OHL-W-2.0`.

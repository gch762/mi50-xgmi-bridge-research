# Frequently Asked Questions (FAQ)

[English](#english) | [简体中文](#简体中文) · [Back to README](../README.md)

---

## English

### Does the AMD Instinct MI50 xGMI bridge (`102-D24403`) have a public pinout?

No. As of this writing there is no published pinout, schematic, or KiCad design for `102-D24403` (`102D24403` / `D244`) anywhere this project could find. What is public here is a **power-off multimeter map of all 230 edge fingers on the MI50 side** ([`pinout_230.csv`](../pinout_230.csv)) plus the electrical classification derived from it. The bridge-side net-to-net mapping remains `TBD`.

### Which connector fits the MI50 230-pin xGMI edge fingers?

The drawing-matched candidate receptacle is the **Amphenol ICC Slim Cool Edge `SET023023101011`**: **`0.65 mm` pitch, `75 + 40` keyed, `230`-pin SMT, `1.60 mm` card thickness**, `7.00 mm` body/ear width (full audited dimensions in [`CONNECTOR.md`](CONNECTOR.md) and [Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4)). **`0.60 mm` pitch** parts — `SFF-TA-1002`, common OCP/EDSFF receptacles, and NVIDIA's `0.60 mm` 124-pin NVLink connector — do **not** fit. Some distributor pages for `SET023023101011` mention `SFF-TA-1034` / `EDSFF`, so verify the four numeric criteria rather than a family name.

### Are the xGMI AC-coupling capacitors on the MI50 card or on the `102-D24403` bridge?

The location remains unknown. No series xGMI coupling capacitors have been identified on the card so far. Finite power-off readings can arise through other paths and do not establish the coupling topology. Tracing the factory bridge and card is needed; a backside photo of a factory bridge may help identify components.

### How does the 68-pair grouping relate to a 64-pair link hypothesis?

If the interface uses two 16-lane bidirectional links, they would need `2 × (16 TX + 16 RX) = 64` pairs, whereas the Stage 0 grouping contains **34 candidate pairs per face = 68 total**, and the keying notch splits the long/short banks `21 + 13` instead of `16 + 16`. The difference is **unexplained** (forwarded clock, spare lanes, or sideband are all unverified hypotheses).

### Is `102-D24403` / `102-D24401` passive or active, and what are `U50` / `U60`?

It is **not provably passive**. Photos of black `D24401` ([Issue #3](https://github.com/gch762/mi50-xgmi-bridge-research/issues/3)) show four positions near `k = 1–12`: **`U40`** (`SOT-23-5`), **`U50`** (`TSSOP-24`, marking unreadable), **`U60`** (`SC-70-5`, **populated — not DNP**), and **`Y40`** (crystal/oscillator footprint, frequency unverified). Exact part numbers remain `TBD`; inferred candidates and falsification checks are documented in [`HYPOTHESES.md`](HYPOTHESES.md).

### Why does V1 use a clamped 4-layer FPC + 3D-printed clamp instead of `SET023023101011`?

`SET023023101011` remains the target receptacle for the **final Stage 3/4 6-layer rigid bridge**. V1 temporarily uses a passive, `0`-IC clamped 4L FPC (`Rev 4.5`) + zero-support `0.4 mm` FDM clamp (`V1.3`, ~¥27–30 reusable DIN hardware) strictly for Stage 1/2 exploration: (1) avoid spending `2× SET023023101011` (≈ ¥163–184) + 6L PCB + SMT on every speculative spin before lane order, coupling, `U40`/`U50`/`U60`/`Y40`, and `k = 1–12` are resolved; (2) plug `12P` side tails directly into `1.0 mm` bottom-contact ZIFs for logic-analyzer probing (`PA`/`PB` → `CTRL_V12B`); and (3) bridge custom slim water-cooled spacing (`P = 24.0 mm` clearing dual `80×40×12 mm` blocks by `+2.5 mm` vs. factory `40.64 mm`). **Trade-off:** weaker `12.5 GHz` SI (`4.40 mm` fingers, uncontrolled impedance estimate) and untested long-term contact — **do not use it as a permanent 25 Gbps chassis interconnect** (full matrix in [`FPC_RATIONALE_AND_RELIABILITY.md`](FPC_RATIONALE_AND_RELIABILITY.md)).

### How can I help if I own a `102-D24403` (working or broken)?

You do not need to ship, loan, or disassemble it. Any one of four small contributions helps: a sharp backside photo, an oblique macro of `U50`, five minutes of continuity checks on a few pairs, or a caliper measurement of the receptacle pitch and PCB outline. Use the structured [Issue forms](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new/choose) or read [`CONTRIBUTING.md`](../CONTRIBUTING.md).

---

## 简体中文

### MI50 的 xGMI 桥（`102-D24403`）有公开引脚定义吗？

没有。目前检索不到 `102-D24403`（含 `102D24403` / `D244`）公开的引脚图、原理图或 KiCad 工程。本仓库公开的是 **MI50 侧全部 230 根金手指的断电万用表测量数据**（[`pinout_230.csv`](../pinout_230.csv)）及其电气分类；桥板侧的端到端线序仍为 `TBD`。

### 哪种连接器能插 MI50 的 230-pin xGMI 金手指？

按图纸尺寸匹配的候选母座是 **Amphenol ICC Slim Cool Edge `SET023023101011`**（**`0.65 mm` 间距、`75 + 40` 防呆、`230`-pin SMT、`1.60 mm` 板厚**，`7.00 mm` 本体/耳宽，详表见 [`CONNECTOR.md`](CONNECTOR.md) 与 [Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4)）。**`0.60 mm` 间距**的 `SFF-TA-1002`、常见 OCP/EDSFF 母座及 NVIDIA `0.60 mm` 124-pin NVLink 母座均无法插合。

### xGMI 的 AC 耦合电容在 MI50 卡上还是在 `102-D24403` 桥上？

目前位置未知。主卡目视检查尚未识别出串联 xGMI 耦合电容；有限的断电读数可能受并联路径影响，不能单独据此定论耦合拓扑，仍需结合主卡与原厂桥走线（尤其是原厂桥背面高清图）确认。

### 68 组候选对与 64 对链路假设有什么关系？

若采用两条 16-lane 双向链路，理论需 `2 × (16 TX + 16 RX) = 64` 对；当前分组为每面 34 对、共 **68 对**，且缺口把长/短段切分为 `21 + 13`。差异原因（转发时钟、冗余通道或边带）均未实测验证。

### `102-D24403` / `102-D24401` 是无源还是有源？`U50` / `U60` 是什么？

**不能证明是无源的。** 黑壳 `D24401` 实拍（[Issue #3](https://github.com/gch762/mi50-xgmi-bridge-research/issues/3)）显示左侧 `k = 1–12` 旁有 `U40`（`SOT-23-5`）、`U50`（`TSSOP-24`）、`U60`（`SC-70-5`，已贴装非空贴）和 `Y40`（晶振位）。所有未验证候选芯片与判据集中记录在 [`HYPOTHESES.md`](HYPOTHESES.md)。

### 为什么 V1 测试阶段用压接 4 层 FPC + 3D 打印压具，而不直接焊 `SET023023101011`？

`SET023023101011` 仍是**最终 Stage 3/4 六层刚性硬桥的目标母座**。V1 临时采用 `0` 颗 IC 的压接 4L FPC（`Rev 4.5`）+ 零支撑 `0.4 mm` FDM 压具（`V1.3`，通用五金约 ¥27–30 可复用），仅服务于 Stage 1/2 探路：（1）在线序、耦合、`U40`/`U50`/`U60`/`Y40` 与 `k = 1–12` 未实锤前，避免每轮盲猜都耗费 `2× SET023023101011`（约 ¥163–184）+ 6 层板 + SMT；（2）`12P` 软尾直插 `1.0 mm` 底接 ZIF，方便逻辑分析仪接入（`PA`/`PB` → `CTRL_V12B`）；（3）适配超薄水冷非标卡距（`P = 24.0 mm` 净空双 `80×40×12 mm` 铝冷头 `+2.5 mm`，对比原厂 `40.64 mm`）。**代价：** `12.5 GHz` 反射与长期接触未经验证——**不可作为长期 25 Gbps 装机方案**（完整评估见 [`FPC_RATIONALE_AND_RELIABILITY.md`](FPC_RATIONALE_AND_RELIABILITY.md)）。

### 手上有 `102-D24403`（好的或坏的）怎么帮？

无需寄送、借出或拆焊。只需提供原厂桥背面清晰图、`U50` 斜拍微距、5 分钟关键对通断测试或卡尺中心距实测中的任意一项即可。请直接使用 [Issue 表单](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new/choose) 或查看 [`CONTRIBUTING.md`](../CONTRIBUTING.md)。

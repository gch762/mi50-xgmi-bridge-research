# Target Hardware & Connector Specification (`SET023023101011`)

[English](#english) | [简体中文](#简体中文) · [Back to README](../README.md)

---

## English

### Target Hardware Identifiers

| Item | Detail |
| :--- | :--- |
| GPU | AMD Instinct MI50 (Vega 20, `gfx906`, `215-0914174`) — `MI60` is **unverified**, do not assume pin compatibility |
| Main Card PCB | `109-D16387-10_02` (Model: `D163`), on-card connector designator `xGMI_CON1`, SerDes fanout under `U1` |
| Reference Bridges | `102-D24403` (blue shroud, Radeon Pro VII, `MODEL: D244`, `2007`) and `102-D24401` (black shroud, MI50/MI60, `P/N 102D2440100 000001`, `MODEL: D244`, `1910`). Both share UL `E154871` and KC `R-R-ATI-102-D24401` with visually identical IC layout — subtle BOM/strap/firmware differences are not yet ruled out electrically. |
| Drawing-Matched Receptacle | **Amphenol ICC Slim Cool Edge `SET023023101011`** (`0.65 mm` pitch, `75 + 40` keyed, `230`-pin SMT, `1.60 mm` card thickness, `7.00 mm` body/ear width) |
| Rated Link Bandwidth | `2 × 100 GB/s` bidirectional (~23–25 Gbps/lane theoretical) |
| Observed Reference Designators | `U1` (main SerDes die/package), `U40`/`U50`/`U60`/`Y40` (`D24401` left-side cluster: `SOT-23-5`, `TSSOP-24`, populated `SC-70-5`, crystal/oscillator footprint), `U101`/`R142` (front `k=1–2`), `R127`/`R128` (back `k=1–12`), `TP4004` (near the `230`-pin end) |
| Search Aliases | `102-D24403`, `102D24403`, `102D2440300 000001`, `102-D24401`, `102D24401`, `102D2440100 000001`, `D24401`, `D24403`, `D244`, `109-D16387-10_02`, `D163`, `215-0914174`, `gfx906`, `MI50`, `MI60 (unverified)`, `SET023023101011`, `xGMI_CON1` |

Unverified bridge P/Ns encountered in listings (`102-D24301`, `199-999762`, `199-999764`) are **not** confirmed compatible.

### Connector Compatibility (Read Before Buying)

- **Compatible criteria:** **`0.65 mm` pitch · `75 + 40` keying · `230` pins · `1.60 mm` card thickness**. The drawing-matched candidate receptacle is **Amphenol ICC Slim Cool Edge `SET023023101011`**.
- **NOT compatible:** **`0.60 mm` pitch** `SFF-TA-1002`, the common **`0.60 mm` OCP / EDSFF** connector family, and NVIDIA's **`0.60 mm` 124-pin NVLink** bridge connector. The `0.05 mm` pitch mismatch accumulates to several millimetres across 115 pins per side and cannot be adapted on a multi-layer high-speed PCB.
- **Catalogue wording caveat ("EDSFF"):** Some distributor pages for `SET023023101011` mention `SFF-TA-1034` / `EDSFF` in their descriptions. Verify the four numeric criteria above (`0.65 mm` / `75 + 40` / `230`-pin / `1.60 mm`) rather than trusting a generic family label.

### Verified Drawing Specs (`C SET02302310101X`, rev. 6)

Public distributor links to the April 2017 `"PROPOSAL DRAWING"` (external links only; Amphenol's confidentiality notice forbids redistributing the PDF in this repository):
[DigiKey](https://media.digikey.com/pdf/Data%20Sheets/Amphenol%20PDFs/SET02302310101X-6.pdf) · [Unikeyic](https://www.unikeyic.com/media/datasheet/e9/fb/a4af/e9/81c838e53b248b100947032f3625e30a.pdf) · [Suntronic](https://www.suntronic.org/datasheet/48/SET023023101011.pdf)

Thanks to [@CELIANVF](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4) for locating the public drawing copies and auditing the sheet-2 PCB footprint against the official STEP model. *(Before final production fab, check whether a post-rev. 6 production drawing exists.)*

| Parameter | Verified Rev. 6 Spec | Notes |
| :--- | :--- | :--- |
| Contact pitch & array | `0.65 mm` pitch, `230` pins (`115/row`, `40 + 75`) | `0.325 mm` front/back half-pitch stagger |
| Same-face gap across key | `2.125 + 1.800 = 3.925 mm` | Contact center-to-center across key notch |
| Row face-to-face / length | `4.32 mm` row spacing; `92.80 mm` length (ref. `93.80 mm`) | Body/ear width `7.00 mm`; `6` standoffs; `UL94-V0` |
| Mating card fingers | `0.40 ± 0.025 mm` width; `2.85 +0.03 mm` height | `1.60 mm` card thickness; `0.76 µm` Au (`-1` suffix); `0.5 A/pin` |
| PCB signal pads (sheet 2) | `230 × 0.40 ± 0.05 × 1.50 ± 0.05 mm` | `4.92 mm` outer span ⇒ **`3.42 mm`** row center spacing (derived) |
| Right solder tab | `2.70 × 3.60 mm` (`X = 54.00–56.70 mm`) | Mechanical hold-down pad |
| Card-slot end walls | Left `28.70 ± 0.05 mm`; Right `51.45 ± 0.05 mm` | Measured from key datum |
| Locating pegs (all round) | Center Datum A `Ø1.25 ± 0.025 mm`; Right `Ø1.35 ± 0.05 mm` (`0.10 \| A`) at **`52.50 ± 0.05 mm`**; Left `Ø2.15 ± 0.05 mm` at `34.05 mm` | Right peg matches STEP `(52.5, -1.0)`. `3.74 mm` (Detail A, with `4.55`) is a hex guide-pin reference, **not** ear width or PCB drill size. |

### Measurement Convention & Pin Numbering

Hold the MI50 with the **top xGMI edge fingers pointing UP**:

- **Front (GPU core side):** notch on **LEFT**; short bank on left, long bank on right (far-right finger silkscreen `1`). Assigned **odd pins `1–229`**.
- **Back (rear side):** notch on **RIGHT**; long bank on left (far-left finger silkscreen `2`), short bank on right (far-right finger silkscreen `230`). Assigned **even pins `2–230`**.
- **Long bank:** `k = 1–75` (pins `1–150`, right-to-left on front, left-to-right on back).
- **Short bank:** `m = 1–40` (pins `151–230`, starting beside the notch toward the outer corner).
- **Diode-mode convention (card powered off, away from bare die):**
  - **Forward (`Fwd`):** Red probe on GND (plated mounting hole), Black probe on edge finger (V).
  - **Reverse (`Rev`):** Black probe on GND, Red probe on edge finger (V).
  - `OL` = Open loop.

---

## 简体中文

### 目标硬件与检索标识

| 项目 | 细节 |
| :--- | :--- |
| GPU | AMD Instinct MI50（Vega 20，`gfx906`，`215-0914174`）—— `MI60` 为**未核实**，请勿假定引脚兼容 |
| 主卡 PCB | `109-D16387-10_02`（Model `D163`），连接器丝印 `xGMI_CON1`，SerDes 扇出进入 `U1` 封装下方 |
| 参考原厂桥 | `102-D24403`（蓝壳，Radeon Pro VII，`MODEL: D244`，`2007`）与 `102-D24401`（黑壳，MI50/MI60，`P/N 102D2440100 000001`，`MODEL: D244`，`1910`）；两者共用 UL `E154871`、KC `R-R-ATI-102-D24401`，目视芯片布局一致（细微 BOM/绑带/固件差异尚未电测排除） |
| 图纸匹配母座 | **Amphenol ICC Slim Cool Edge `SET023023101011`**（`0.65 mm` 间距、`75 + 40` 防呆、`230`-pin SMT、`1.60 mm` 板厚、`7.00 mm` 本体/耳宽） |
| 标称链路带宽 | `2 × 100 GB/s` 双向（理论约 23–25 Gbps/lane） |
| 已观察位号 | `U1`、`U40`/`U50`/`U60`/`Y40`（`D24401` 左侧芯片区：`SOT-23-5`、`TSSOP-24`、已贴装 `SC-70-5`、晶振位）、`U101`/`R142`（正面 `k=1–2`）、`R127`/`R128`（背面 `k=1–12`）、`TP4004`（近 `230` 脚端） |

常见料号别名：`102-D24403`、`102D24403`、`102-D24401`、`102D24401`、`D244`、`109-D16387-10_02`、`SET023023101011`；市场中出现的 `102-D24301`、`199-999762`、`199-999764` 均**未核实**兼容性。

### 连接器兼容性（采购必读）

- **兼容硬指标：** **`0.65 mm` 间距 · `75 + 40` 防呆 · `230` 脚 · `1.60 mm` 板厚**。图纸匹配的候选型号为 **Amphenol ICC Slim Cool Edge `SET023023101011`**。
- **不兼容：** **`0.60 mm` 间距**的 `SFF-TA-1002`、常见 **`0.60 mm` OCP / EDSFF** 母座，以及 NVIDIA **`0.60 mm` 124-pin NVLink** 桥母座。单侧 115 脚误差会累积到数毫米，多层高速板无法改线补救。
- **目录措辞提示（“EDSFF”）：** 部分分销商页面对 `SET023023101011` 也会标注 `SFF-TA-1034` / `EDSFF` 字样；请直接核对上述 4 项数值指标，不要仅凭家族名判断。

### Rev. 6 提案图纸核对结果（`C SET02302310101X`）

感谢 [@CELIANVF](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4) 找到公开分销商图纸链接并与官方 STEP 模型交叉核对（因含 Amphenol 禁止转发声明，本仓库仅外链不存 PDF；终版打样前仍建议确认是否存在 rev. 6 之后的正式生产图）：
[DigiKey](https://media.digikey.com/pdf/Data%20Sheets/Amphenol%20PDFs/SET02302310101X-6.pdf) · [Unikeyic](https://www.unikeyic.com/media/datasheet/e9/fb/a4af/e9/81c838e53b248b100947032f3625e30a.pdf) · [Suntronic](https://www.suntronic.org/datasheet/48/SET023023101011.pdf)

- **阵列与防呆：** `0.65 mm` 间距、`230` 脚（单排 `115`，`40 + 75`）、跨缺口同面接触中心距 `2.125 + 1.800 = 3.925 mm`、正反半 pitch 错位 `0.325 mm`、两排面距 `4.32 mm`、总长 `92.80 mm`（参考 `93.80 mm`）、本体/耳宽 `7.00 mm`、卡端金手指 `0.40 ± 0.025 × 2.85 +0.03 mm`、`0.76 µm` 镀金（`-1`）、`0.5 A/pin`。
- **PCB 封装（第 2 页）：** 信号焊盘 `230 × 0.40 ± 0.05 × 1.50 ± 0.05 mm`（外跨 `4.92 mm` ⇒ 行中心距 **`3.42 mm`**）；右侧固定焊盘 **`2.70 × 3.60 mm`**（`X = 54.00–56.70 mm`）。
- **卡槽端壁与定位孔：** 左端壁 `28.70 ± 0.05 mm`、右端壁 `51.45 ± 0.05 mm`；三定位孔均为**圆孔**——中心基准 A `Ø1.25 ± 0.025 mm`、右孔 `Ø1.35 ± 0.05 mm`（位置度 `0.10 | A`，距中心 **`52.50 ± 0.05 mm`**，与 STEP `(52.5, -1.0)` 吻合）、左孔 `Ø2.15 ± 0.05 mm`（距中心 `34.05 mm`）。`3.74 mm` 为 Detail A 六角导柱参考尺寸，**非**耳宽或钻孔孔径。

### 测量约定与脚号定义

将 MI50 **顶部 xGMI 金手指朝上** 摆放：
- **正面（核心面）：** 缺口在左，短段在左、长段在右（最右丝印 `1`），记为奇数 `1–229`。
- **背面（背板面）：** 缺口在右，长段在左（最左丝印 `2`）、短段在右（最右丝印 `230`），记为偶数 `2–230`。
- **长段 `k = 1–75`**（脚 `1–150`）；**短段 `m = 1–40`**（脚 `151–230`，自缺口向外）。
- **断电二极管档：** 正向 `Fwd` = 红笔接 GND（镀通安装孔）、黑笔点金手指；反向 `Rev` = 黑笔接 GND、红笔点金手指；`OL` = 开路。

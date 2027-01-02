# Open Hypotheses & Unresolved Questions (`U40`, `U50`, `U60`, `Y40`)

[English](#english) | [简体中文](#简体中文) · [Back to README](../README.md)

> **Epistemic boundary:** Nothing in this document has been electrically confirmed on an MI50 `102-D24401` / `102-D24403` bridge. Hypotheses are kept separate from Stage 0 measurements ([`pinout_230.csv`](../pinout_230.csv), [`SIDEBAND.md`](SIDEBAND.md)) so neither humans nor models mistake speculation for measured fact.

---

## English

### 1. Confirmed Visual Observations on Factory Bridges (`D24401` / `D24403`)

From higher-resolution photos of black `102-D24401` (`P/N 102D2440100 000001`, `1910`) and blue `102-D24403` (`2007`) compiled in [Issue #3](https://github.com/gch762/mi50-xgmi-bridge-research/issues/3) (source [Bilibili post](https://m.bilibili.com/opus/1176695321174999048)):

- Both bridges share `MODEL: D244`, UL `E154871`, and KC `R-R-ATI-102-D24401`, with both 230-pin receptacles identically oriented (long bank left, notch + short bank right).
- The left-side IC cluster beside `k = 1–12` resolves four reference designators:
  - **`U40`** (`SOT-23-5`)
  - **`U50`** (`TSSOP-24`, `12 + 12`, laser marking unreadable)
  - **`U60`** (`SC-70-5`, **physically populated — not DNP**, identity unknown)
  - **`Y40`** (crystal / oscillator footprint, **frequency unverified**)
- The same source post reports a blue `D24403` installed on `2× MI50 32G` (flashed/recognized as `Radeon Pro VII`, `Pro 25.Q4` Win11 driver) bringing up `GPU 0 (Link 0)` / `GPU 1 (Link 0)` in Windows Task Manager (`GPU-Z CrossFire: Disabled (Available)`), interpreted by the poster as a physical `Link 0` handshake. FurMark / 3DMark / Windows LLM paths show no gain because xGMI is a GPU↔GPU P2P interconnect rather than unified Windows VRAM pooling.

### 2. Unverified IC Candidates

- **`U50` (`TSSOP-24`) — inferred candidates (unverified on MI50):**
  - **Primary working hypothesis:** 4-output differential clock generator (`100 MHz` HCSL/LVDS) — **`NB3N51054DTR2G`** (onsemi, active, no encrypted firmware; preferred) or **`841S104EGILF`** (Renesas/IDT, active; `-02` variants EOL).
    - *Basis:* Author's MI100 bridge `U5` capture (`images/mi100-bridge-u5-macro-blurry.jpg`), where **`NB3N5 / 1054G`** is faintly legible; rotating it `180°` matches the MI50 `U50` / `Y40` placement.
    - *Falsification checks:* `Pin 12 = IREF` (`475 Ω ±1%` to GND), `VDD = 4/10/17/22`, `VDDA = 14`, `VSS = 3/9/11/13/16`, `XTAL = 18/19`, `SCLK/SDATA = 20/21`, outputs `1/2, 5/6, 7/8, 23/24`, **7-bit I²C `0x69`** (`0xD2/0xD3`).
    - *Open tension:* `F-K6/K7` (`P11/P13`, `Class D`) is the only DC-open pair in `k = 1–12` (1 pair per card = 2 outputs total, not 4), and the `7×2` passive bank sits near `Pins 12→~6` rather than right beside `1/2, 23/24`.
  - **Alternative unverified candidates** (kept until ruled out by `Pin 12` / I²C / macro): `TCA9535PWR` (I/O expander, `0x20–0x27`), `TCA9548APWR` (I²C mux, `0x70–0x77`), `SN74LVC8T245PW` (level shifter), `SN74CBT3384APW` (bus switch), or `LPC804M101JDH24` (MCU).
- **`U60` (`SC-70-5`) — populated, identity completely unknown:**
  - There is **no measurement** behind any claim that `U60` is an EEPROM or a mandatory validation/auth device. `0x50–0x57` appears in this project **strictly as a planned probe range**, not a detected response.
  - Package-compatible unverified candidates only: **`24AA02T-I/LT`** (I²C EEPROM, `0x50–0x57`), **`SN74LVC1G125DCKR`** (single bus buffer), or **`TPS3801`** (voltage supervisor/reset).
- **`U40` (`SOT-23-5`) — unverified:**
  - Candidate is a 3.3 V LDO such as **`TLV70033DDCR`** (`1=IN, 2=GND, 3=EN, 4=NC, 5=OUT`) or a small load switch.

### 3. Prior Assumptions Ruled Out / Clarified

- Back-side `~0.274 V` is a symmetric kΩ-level common network, **not** a low-Vf diode or a hard-wired 50 Ω DC termination.
- Polarity (`P` vs `N`) inside each candidate differential pair **cannot** be distinguished by power-off multimeter readings; datasets label them `SIG_A` / `SIG_B`.
- **"AC coupling"** throughout this repository refers strictly to **series DC-blocking capacitors inside differential lines**, not shunt decoupling capacitors to ground.
- The `68` candidate pairs vs. `64` pairs in a two-link, 16-lane hypothesis remains unexplained and does **not** establish a four-card topology.

### 4. Major Open Questions Blocking the 6-Layer Bridge

1. **Lane mapping / swizzle / dual-link boundary:** Is the main array straight-through (`Card A Front(k) <-> Card B Back(k)`), or is there lane reversal, local swizzle, or Link 0/1 crossover? What explains the `68` vs. `64` pair count?
2. **TX / RX assignment & AC coupling:** Which face is TX vs. RX, and does `102-D24403` / `102-D24401` carry series 0201 AC-coupling caps on its backside?
3. **Sideband protocol & `U40`/`U50`/`U60`/`Y40`:** Exact part numbers, `Y40` frequency, and `k = 1–12` voltage domains (`1.8 V` vs. `3.3 V`) and bus traffic.
4. **Remaining Stage 0 sweeps & mechanical verification:** Full per-pair `SIG_A↔SIG_B` resistance sweep across `L8–L21` and `S4–S13`; resistances on `A'`, `C` (fixed polarity), `D` (`20 MΩ`), and `E`; post-rev. 6 `SET023023101011` production drawing check; factory `D244` receptacle center pitch and PCB outline.

---

## 简体中文

### 1. 原厂桥（`D24401` / `D24403`）实拍观察

根据 [Issue #3](https://github.com/gch762/mi50-xgmi-bridge-research/issues/3) 与 [B 站原帖](https://m.bilibili.com/opus/1176695321174999048) 整理的黑壳 `102-D24401` 与蓝壳 `102-D24403` 实拍：

- 两者共用 `MODEL: D244`、UL `E154871`、KC `R-R-ATI-102-D24401`，两颗 230P 母座同向排列（长段在左、缺口+短段在右）。
- 左侧 `k = 1–12` 芯片区可辨 4 个丝印位号：**`U40`**（`SOT-23-5`）、**`U50`**（`TSSOP-24`，激光打标不可读）、**`U60`**（`SC-70-5`，**确认已贴装、非空贴**，身份未知）、**`Y40`**（晶振/振荡器位，频率未证实）。
- 原帖在 `2× MI50 32G`（识别为 `Radeon Pro VII`，`Pro 25.Q4` Win11 驱动）插入蓝壳 `D24403` 后，任务管理器出现 `GPU 0 (Link 0)` / `GPU 1 (Link 0)`，原帖解释为 `Link 0` 物理握手（xGMI 为 GPU↔GPU P2P 互联，而非 Windows 统一显存池）。

### 2. 未验证芯片候选（MI50 上均未实测证实）

- **`U50`（`TSSOP-24`）：**
  - **首要待验证假设：** 四路 `100 MHz` HCSL/LVDS 差分时钟发生器 **`NB3N51054DTR2G`**（onsemi，在产无加密固件）或 **`841S104EGILF`**（Renesas/IDT，`-02` 已停产）。依据为作者实拍的 MI100 桥 `U5` 隐约可见 `NB3N5 / 1054G`，旋 `180°` 后与 MI50 `U50`/`Y40` 布局一致。关键证伪点：`Pin 12 = 475 Ω ±1%` 接地、7 位 I²C `0x69`；待解张力：`k=1–12` 中仅有 `F-K6/K7` 一对直流开路，且 `7×2` 阻容阵位于 `Pin 12→~6` 侧。
  - **备选候选：** `TCA9535PWR`（`0x20–0x27`）、`TCA9548APWR`（`0x70–0x77`）、`SN74LVC8T245PW`、`SN74CBT3384APW`、`LPC804M101JDH24`。
- **`U60`（`SC-70-5`，已贴装但身份完全未知）：** 没有任何实测支撑“它是 EEPROM 或强制加密认证芯片”的说法；`0x50–0x57` 仅为计划探测地址段。仅按封装列出的未验证候选：`24AA02T-I/LT`、`SN74LVC1G125DCKR`、`TPS3801`。
- **`U40`（`SOT-23-5`）：** 未验证候选为 3.3 V LDO（如 `TLV70033DDCR`）或小型负载开关。

### 3. 已澄清的误区与四大未决问题

- 背面 `~0.274 V` 是 kΩ 级对称公共网络，并非低 Vf 二极管或 50 Ω 直流硬端接；断电万用表无法区分 `P/N` 极性；文中“AC 耦合”一律指差分线**串联隔直电容**而非对地去耦电容；`68` 对与 `64` 对的差异无法据此推定四卡拓扑。
- **当前阻塞 6 层硬桥定型的 4 个核心问题：**（1）主阵列通道顺序/Swizzle 及 `68 vs 64` 差异；（2）TX/RX 面归属及桥背面是否带串联 0201 隔直电容；（3）`U40`/`U50`/`U60`/`Y40` 真实型号与 `k=1–12` 协议/电平；（4）Stage 0 剩余逐对电阻全扫、rev. 6 后续正式图纸核查及原厂 `D244` 中心距/外形实测。

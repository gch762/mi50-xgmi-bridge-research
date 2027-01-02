# MI50 xGMI (230-Pin) Bench Bring-Up & Validation Test Plan

[English](#english) | [简体中文](#简体中文) · [Back to README](../README.md) · [One-Page Brief](PROJECT_BRIEF.md) · [V1 Safety Guide](../hardware/v1-experimental-wip/BUILD_TEST_GUIDE.md)

> **Status: Planned test sequence — V1 fixture boards are in transit; NO powered test below has been executed yet.**  
> Every gate below must pass before advancing to the next gate. **Power-off continuity/resistance verification** and **powered low-speed bring-up** are strictly separated from **high-speed 25 Gbps link validation**.

---

## English

### Hard Safety Redlines (Apply to Every Gate)

1. **No buzzer mode for shorts:** Always read numeric resistance in `Ω` mode (**`≤ 2 Ω`** = true short). A `~42 Ω` low-Z rail near `U101` (`Pin 7/8`) triggers continuity buzzers and causes false GND misreads.
2. **Power-off excitation clamp:** No series xGMI AC-coupling capacitors have been identified on the MI50 card. Any automated continuity/resistance scanner must be clamped to **`≤ 1.0–1.2 V` and `≤ 0.5–1.0 mA`** (never `3.3 V` or `5 V`).
3. **Never dead-short unknown `k = 1–12` pins to GND:** Always measure live `V_DC` first (`1.8 V` vs. `3.3 V` domain). Only test candidate `PRSNT#` pull-downs through **`10 kΩ` first, then `1 kΩ`**.
4. **Isolated logic-analyzer setup:** Run the `24M 8CH` logic analyzer from a **battery-powered laptop** (unplugged from AC mains) and verify voltage-threshold compatibility (`1.8 V` vs. `3.3 V`) before connecting.
5. **Thermal & mechanical protection:** Never power a bare GPU die without proper heatsink/cooling. Lock card spacing with rigid standoffs before mating any rigid bridge or fixture; never twist the short `3.1 mm` FPC ZIF necks directly into `MAIN`.

---

### Ordered Bring-Up & Test Sequence (Gate 1 → Gate 6)

| Gate | Phase | Preconditions | Actions | Pass / Exit Criteria | Current Status |
| :---: | :--- | :--- | :--- | :--- | :---: |
| **G1** | **Incoming Inspection & 1:1 Mechanical Fit** *(Power-Off)* | V1 4L FPC + 2L control board delivered | Measure FPC + back `0.10 mm` PI stiffener total thickness (`0.30 ± 0.03 mm` target); verify `3.925 mm` notch alignment, `+0.325 mm` stagger, card spacing `P`, and silicone clamp alignment on an unpowered card. | Zero pad-to-pad bridge under magnification; notch & `k = 1` / `m = 40` edges align cleanly. | `Pending` |
| **G2** | **Sub-Board Prep & Bare-Board Electrical Acceptance** *(Power-Off)* | G1 passed | Cut out `PA` / `PB` (`SUB-3` / `SUB-4`) probe strips along copper-free cut lanes; solder `2× C19269355` bottom-contact ZIFs (`F.Cu` down, PI up) + `2× 1×12P` headers only (keep `MAIN` unpopulated). Check `Ω ≤ 2 Ω` continuity across all GND/sideband paths and open isolation between adjacent pins. | 100% expected continuity (`≤ 2 Ω`), 0 unintended shorts between `k = 1–12` pins or to GND; `PA`/`PB` pin-1 orientation verified (`PA: P1=K1`, `PB: P1=GND`). | `Pending` |
| **G3** | **Complete Stage 0 Card Power-Off Baseline** *(Power-Off)* | G2 passed (or direct card probing) | Finish remaining MI50 card sweeps: exact `R_to_GND` & `R_intra_pair` on `L8–L21`, `S4–S13` (via floating `End B` probe pads), and `k = 1–12` (`U101`, `R142`, `R127`/`R128`); capture unwatermarked macros of the `k = 1–12` corner. | Full 230-pin `R_to_GND` & `R_intra_pair` table completed; identify whether any 4 of the 68 candidate pairs differ electrically (`68 vs. 64` investigation). | `Pending` |
| **G4** | **No-Bridge Host & PCIe Riser Baseline** *(Powered Host, No Bridge)* | Host Linux + dual MI50s + cooling ready | Boot Linux with bare GPUs/risers (no xGMI bridge installed). Check `dmesg` for zero PCIe `AER` errors; log `rocm-smi` / `amd-smi` topology, PCIe link speed/width, and baseline PCIe P2P bandwidth. | Stable multi-GPU detection, zero `AER` errors, reproducible PCIe P2P baseline logged. | `Pending` |
| **G5** | **Single-Card Powered Low-Speed Sideband Capture** *(Powered, Single Card Only)* | G2, G3, G4 passed | Clamp probe onto **one** MI50 (do **not** connect a second card). **Step 5a:** Measure live `V_DC` on `k = 1–12` (`PA`/`PB`) and static DC bias on `Class A` (Front) vs. `Class B` (Back) to test voltage domain (`1.8 V` vs. `3.3 V`) and AC/DC coupling hints. **Step 5b:** Attach battery-powered `24M` logic analyzer during boot / `amdgpu` init / `rocm-smi` to capture `I²C` frames (checking `0x69`, `0x20–0x27`, `0x70–0x77`, `0x50–0x57`). If bus stays silent, test weak pull-down (`10 kΩ → 1 kΩ`) on candidate `PRSNT#` pins only. | Live voltage rails (`1.8 V` / `3.3 V`) documented; `I²C` address/traffic or static sideband behavior recorded with bench photos & logs. | `Pending` |
| **G6** | **Conditional Clock-Gen Bench Check & Stage 3 Hard-Bridge Gate** | **ONLY if G5 captures `0x69`** (or factory `102-D24403` data arrives) | If `0x69` is observed, populate `MAIN` (`NB3N51054DTR2G` + `25 MHz` XTAL + `TLV70033` + `475 Ω` / `470 Ω` `R_IREF`; **never** short `R_IREF_OPT`), verify `I²C ACK` and `100 MHz` output on a `≥ 500 MHz` scope. Freeze verified findings and transition to the **6-layer controlled-impedance rigid bridge (`JLC06121H-3313` + `2× SET023023101011`)** — single Gerber with BOM toggles (`100 nF` vs. `0 Ω`, `U50` populated vs. DNP; zero Y-branch stubs on 25G lanes). | Sideband/clock requirements frozen; Stage 3 rigid bridge layout unblocked for 25 Gbps link & `rccl-tests` validation. | `Blocked on G5 / Factory Data` |

---

### Bench Result Log Template (To Be Populated After Hardware Arrival)

| Gate | Date | Measured Summary / Key Numbers | Evidence Artifact (Photo / CSV / LA Capture) | Verdict |
| :---: | :--- | :--- | :--- | :---: |
| G1 | `TBD` | PI+FPC thickness (`mm`), notch fit, clamp alignment | `TBD` | `Pending` |
| G2 | `TBD` | `PA`/`PB` max GND `Ω`, short count (`0` required) | `TBD` | `Pending` |
| G3 | `TBD` | `L8–L21` / `S4–S13` / `k = 1–12` `R` sweep; `68 vs. 64` outliers | `TBD` | `Pending` |
| G4 | `TBD` | `dmesg` `AER` count, PCIe speed/width, P2P `GB/s` | `TBD` | `Pending` |
| G5 | `TBD` | `k = 1–12` live `V_DC`, `A/B` bias, `I²C` addresses captured | `TBD` | `Pending` |
| G6 | `TBD` | `0x69` `ACK`, `100 MHz` clock check, Stage 3 sign-off | `TBD` | `Pending` |

---

## 简体中文

### 硬性安全红线（每一关必须遵守）

1. **判短路只用欧姆档 `≤ 2 Ω`，禁用蜂鸣档**：主卡 `U101 Pin 7/8` 附近存在 `~42 Ω` 低阻电源轨，蜂鸣档会误报短路。
2. **断电扫描限幅**：主卡 68 对高速线尚未发现串联隔直电容，任何自动扫描激励必须钳位在 **`≤ 1.0–1.2 V / ≤ 0.5–1.0 mA`**（严禁 `3.3 V` / `5 V`）。
3. **严禁将未知 `k = 1–12` 脚直接短地**：必须先用万用表高阻 `DC V` 档确认电压域（`1.8 V` 还是 `3.3 V`）；试探 `PRSNT#` 下拉只允许从 **`10 kΩ` 起步，再试 `1 kΩ`**。
4. **逻辑分析仪浮地保护**：笔记本**拔掉交流电源改用电池供电**再接 `24M 8CH` 逻辑分析仪，并确认电平阈值兼容（`1.8 V` 卡需支持 `1.8 V` 阈值）。
5. **散热与机械防呆**：裸核心严禁无散热上电；任何刚性桥或夹具插合前必须用刚性铜柱锁紧卡距；严禁将 `3.1 mm` 软尾颈强扭直插 `MAIN` 排座。

---

### 到货后严格测试顺序（G1 → G6）

1. **G1 · 来料目检与 1:1 机械试装（断电）**
   - 游标卡尺核对 FPC + 背面 `0.10 mm` PI 补强含胶总厚（目标 `0.30 ± 0.03 mm`）；
   - 在断电 MI50 上用硅胶微调夹具做 1:1 对位试夹，核对 `3.925 mm` 缺口、`+0.325 mm` 正反错位与卡距 `P`，确认放大镜下零错位/零连锡风险。
2. **G2 · 分板焊接与裸板断电验收（断电）**
   - 沿无铜切线只切出 **`PA` / `PB`（即原理图 `SUB-3` / `SUB-4`）** 两块小板，先只焊 `2× C19269355` 底接 ZIF（**`F.Cu` 金手指朝下、PI 补强朝上**）+ `2× 1×12P` 排针，`MAIN` 主控区先空着不焊。
   - 用 **`Ω` 档 `≤ 2 Ω`** 验收全部地线连通、`k = 1–12` 彼此与对地绝缘，核对 `PA (P1=K1..P12=GND)` 与 `PB (P1=GND..P12=K1)` 针序无反。
3. **G3 · 补齐 MI50 主卡 Stage 0 断电基线（断电）**
   - 借悬空 `End B`（或单卡表笔）补扫 `L8–L21`、`S4–S13` 全部 34 对的 `R_to_GND` 与 `R_intra_pair`（排查 `68 vs 64` 是否有 4 对电气特征异群），同时补扫 `k = 1–12` 电阻并补拍 `k = 1–12` 端无水印微距照片。
4. **G4 · 无桥主机与 PCIe Riser 基线（主机带电、不装任何 xGMI 桥）**
   - Linux 下先单独验证双 MI50 + PCIe Riser 稳定识别、`dmesg` 零 `AER` 报错，记录 `rocm-smi`/`amd-smi` 拓扑与无桥 PCIe P2P 带宽基线（避免后续把 Riser 不稳误判成桥的问题）。
5. **G5 · 单卡带电低速边带侦察（带电、仅插单卡、严禁挂第二张卡）**
   - **第 5a 步（直流电平）**：万用表 `DC V` 高阻档先量 `k = 1–12` 静态电压（确定 `1.8 V` vs `3.3 V` 电源/上拉脚）以及 `Class A`（正面）与 `Class B`（背面）的静态共模偏置（佐证 DC/AC 耦合）。
   - **第 5b 步（总线抓包）**：笔记本用电池接 `24M 8CH` 逻辑分析仪，抓开机 / `amdgpu` 驱动加载 / `rocm-smi` 期间的 `I²C` 波形（重点核查 **`0x69`**、`0x20–0x27`、`0x70–0x77`、`0x50–0x57`）；若总线静默，仅对高电平疑似脚用 **`10 kΩ → 1 kΩ`** 弱下拉试探 `PRSNT#`。
6. **G6 · 条件触发时钟验证 → 切换 Stage 3 正式 6 层硬桥**
   - **仅当 G5 确实抓到 `0x69` 时**：再焊 `MAIN` 区 `NB3N51054DTR2G` + `25 MHz` 晶振 + `TLV70033` + `475 Ω`（可用 `470 Ω` 替，**`R_IREF_OPT` 永不短接**），先验 `I²C ACK`，再借实验室 `≥ 500 MHz` 示波器验 `100 MHz` 差分输出。
   - **一旦边带/时钟与耦合实锤**：立刻冻结输入，转向 **`SET023023101011` + 6 层 1.2 mm 控阻抗刚性短桥（如 `JLC06121H-3313`，免费盘中孔）**——单套 Gerber 靠 BOM 切换 `100 nF` vs `0 Ω` 与 `U50` 贴/空贴（**绝不在 25G 线上加 `0 Ω` 分叉残桩**），正式开展 25 Gbps 建链与 `rccl-tests` 验收。

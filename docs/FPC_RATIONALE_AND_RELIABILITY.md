# Why Clamped 4-Layer FPC (V1) — Design Rationale, Reliability & Future-Build Viability

[English](#english) | [简体中文](#简体中文) · [Back to README](../README.md) · [V1.3 Clamp Package (`hardware/v1-experimental-wip/clamp-v1.3/`)](../hardware/v1-experimental-wip/clamp-v1.3/README.md) · [Bench Test Plan (`TEST_PLAN.md`)](TEST_PLAN.md)

> **Status (`2027-01-02`):** **Rev 4.5** 4L FPC + `CTRL_V12B` PCBs are **in transit (not received, not powered)**. **MI50-R45-CLAMP-V1.3** is **CAD & slicer verified (`48/48` & `26/26` solids, `0` interference, `18/18` watertight STLs) — NOT yet 3D-printed or bench-tested**. Nothing here is a validated 25 Gbps xGMI interconnect.

---

## English

### 1. Why Use a Clamped 4-Layer FPC Instead of `SET023023101011` for V1?

Amphenol ICC **`SET023023101011`** (`0.65 mm` pitch, `75 + 40`, `230`-pin SMT, `1.60 mm`) remains the **target receptacle for a final 6-layer rigid production bridge** (it is stockable at authorized distributors in single units). V1 intentionally uses a **passive, `0`-IC clamped 4-layer FPC (`Rev 4.5`) paired with a zero-support 3D-printed clamp (`V1.3`)** strictly for Stage 1/2 exploration:

| Dimension | Rigid 6L Bridge + `2× SET023023101011` *(Stage 3/4 Target)* | Clamped 4L FPC `Rev 4.5` + `V1.3` Clamp *(Stage 1/2 Probe)* |
| :--- | :--- | :--- |
| **Role** | Final 25 Gbps xGMI interconnect | Power-off sweep, single-card low-speed `I²C`/bias capture, mechanical fit check |
| **Cost per speculative spin** | High (`2× SET023023101011` ≈ ¥163–184 + 6L board + SMT each time lane order changes) | Low (`0` ICs; unbolt clamp to swap passive strips; `V1.3` hardware BOM ≈ ¥27–30 reused across spins) |
| **Sideband debug access** | Fine-pitch soldered receptacle — hard to tap without dedicated headers/mux | `12P` side flex tails plug directly into `1.0 mm` bottom-contact ZIFs (`PA`/`PB` → logic analyzer, later `CTRL_V12B`) |
| **Slim water-cooled pitch (`P = 24.0 mm`)** | Rigid body height (`7.0 mm` + `1.2–1.6 mm` PCB) fits `20.32 mm` (1-slot), **not** tested on custom dual-block stacks yet | Bridges `P = 24.0 mm` (vs. factory `40.64 mm` 2-slot `D244`) clearing `2× 80×40×12 mm` aluminum blocks by **`+2.5 mm`** |
| **Contact & 25 Gbps SI** | Spring-loaded commercial mating, controlled impedance, VIPPO via-in-pad | **Weakest link:** loose impedance estimate, `4.40 mm` finger capacitance, untested long-term contact resistance |
| **Fabrication barrier** | Needs SMT assembly & controlled-impedance 6L stackup | Pure `0.4 mm` FDM (PETG `188.2 g`, zero SLA/CNC/supports) + off-the-shelf DIN M3 & `3×10` 304 steel flat bars |

In short: **FPC is a deliberate reverse-engineering probe choice to avoid burning commercial receptacles while 4 critical electrical unknowns remain open** — (1) lane order / `68 vs. 64` pairs, (2) AC vs. DC coupling, (3) `U40`/`U50`/`U60`/`Y40` identities (including the unverified `NB3N51054` / `0x69` clock hypothesis), and (4) `k = 1–12` voltage domain & protocol.

![Dual watercooled MI50 (2× 80×40×12 mm aluminum blocks) with V1.3 clamp at P = 24.0 mm](images/v1-clamp-v13-watercooled-hero.png)

*CAD exterior study of two identical water-cooled MI50 cards (`267 × 111.15 mm` PCB, `2× 80×40×12 mm` aluminum blocks) with the V1.3 dual-mode clamp at `P = 24.0 mm`. **CAD render only — not yet printed or mounted on powered cards.***

---

### 2. Honest Reliability Assessment (What Is Verified vs. Unverified)

Every claim below separates **checked geometry / first-principles calculation** from **physical risks not yet tested on hardware**:

| Layer | Verified Evidence (CAD / Analytic / Slicer) | Unverified Gaps & Real Failure Modes |
| :--- | :--- | :--- |
| **Static & Kinematic Fit (`V1.3`)** | OpenCASCADE B-Rep: dual-card **`48/48`** valid solids (`0` clashes, **`4/4` full-stroke kinematic checks `0.0000 mm³`**); single-card **`26/26`** valid solids (`0` clashes). Clearances: VRM `+0.5000 mm`, SMD `+1.2369 mm`, `MT31` `+3.5249 mm`, inner/outer FPC arch gap `+1.4888 mm` (`+1.493 mm` analytic). | **No physical print yet.** Real FDM shrinkage, elephant foot, and burr fit on `0.65 mm` pitch require printing [`07_FDM_Fit_Calibration_Coupon.stl`](../hardware/v1-experimental-wip/clamp-v1.3/README.md) first. Incoming FPC + `0.10 mm` back PI total thickness (`0.30 ± 0.03 mm` target) is unmeasured. |
| **0.4 mm FDM Printability (`V1.3`)** | Strict layer-by-layer STL audit: **`18/18` watertight**, `0` floating islands, `0` mid-air holes, `0` unsupported cantilevers; `11/18` parts have `0.00%` overhang `>48°` (remaining 7 contain only `0.40%–1.57%` short enclosed sacrificial bridges). | Fine precision parts (`08A`, `08B/C`, `09A/B`, `04F`) depend on **Arachne + `0.425 mm` line width**, `0.12–0.16 mm` layer height, and clean clearing of `0.20 mm` sacrificial bridge membranes. |
| **Beam Stiffness & Clamping Force** | Dual `3 × 10 × 100 mm` 304 stainless steel spines per side: at `57.5 N/side` clamping force, center bow is **`5.29 µm`** (**`128.5×`** stiffer than a plain PETG beam; `6061` aluminum option bows `14.81 µm`). | Real uniform pressure across all `115` pads depends on Shore `65A–70A` solid silicone sheet flatness and sequential center-outward `1/8`-turn tightening (`0.0625 mm`/step). |
| **Compliant Flexure & Creep (`08A`)** | Rigorous Euler-Bernoulli clamped-rotated formula (`E = 2200 MPa`, yield `2.2%`): `4:1` true-vertex `90°` V-pivot (`0.0290 mm` per `1/4` turn), strains `0.797%` (parallel) / `0.881%` (V-pivot) / **`0.891%` (coupling link)** → true min **`SF = 2.47×`**. | **Polymer creep & heat:** PETG relaxes under sustained load and warm GPU exhaust. After X-zeroing and Z-locking with silicone friction, **back off `08B/C` pinch screws and `08A` X-screw**. Use **ABS / ASA / PETG-CF** for sustained warm runs. |
| **FPC Bend & Neck Durability (`Rev 4.5`)** | Inner M-valley arch keeps **`R/t = 18.5`** (above IPC-2223 static 4L flex guideline `12×`). | **Tight outer-wrap margin:** at `P = 24.0 mm`, the outer-wrap arc (`40.53 mm`) exceeds the `38.0 mm` flat-free bend zone by **`2.53 mm`**. Side ZIF necks are only **`3.1 mm`** free length — never twist tails or repeatedly re-flex. |
| **Contact Physics & Long-Term Drift** | Dual-ridge silicone pads press over the contact zone (mechanical contact stub **`0.40 mm`**, `12.5%` of `λ/4` at `12.5 GHz`). | **Untested:** contact resistance distribution across 230 fingers, thermal-cycling relaxation, fretting corrosion, oxidation (ENIG), vibration/chassis shock, and pad-shift over months. |
| **High-Speed 25 Gbps SI (`Rev 4.5`)** | None claimed. | **Major redlines:** 1 strip = `115/230` pins only; uncontrolled rough impedance estimate **`~66–93 Ω` (`h = 25–50 µm`) / `~78–91.5 Ω` (`H1 = 36–50 µm`)** — not fab-measured or field-solved; **`4.40 mm` pressure finger ≈ `0.30 λ` at `12.5 GHz`** (strong capacitive reflection); `70.26 mm` trace loss roughly **`~4.4–7.2 dB`**. The `0.40 mm` mechanical contact stub does **not** eliminate finger capacitance or impedance mismatch. |

---

### 3. Can This Be Used in Future PC Builds or Community Replications?

**Short answer: YES as a bench reverse-engineering / fit-check rig; NO as a permanent 25 Gbps chassis interconnect.**

| Use Case | Verdict | Rationale |
| :--- | :---: | :--- |
| **Stage 1/2 bench reverse-engineering** (power-off pin sweep, single-card `I²C` / voltage probing) | **✅ Recommended** | Designed specifically for this: cheap, modular, zero receptacle desoldering, safe access via `PA`/`PB` ZIF breakouts. |
| **Slim water-cooled mechanical mockup** (`P = 24.0 mm` stack check before committing to rigid PCB) | **✅ Suitable** | Verified clearance around dual `80×40×12 mm` blocks; `P_CARD_PITCH` & `T_CARD` regenerate all STLs/STEPs parametrically. |
| **Community replication of the V1.3 clamp** (for own MI50 Stage 1/2 probing) | **✅ Viable (after first-article print)** | All 18 STLs are zero-support `0.4 mm` FDM + ~¥27–30 commodity hardware (zero SLA/CNC). **Wait until `07` coupon & real-card fit check pass** before printing a full set. |
| **Permanent chassis deployment** (long-term `ROCm / RCCL / vLLM` 25 Gbps xGMI training/inference) | **❌ Do NOT use** | Untested contact reliability, polymer creep under GPU heat, tight `40.53 mm` outer bend margin, and severe `12.5 GHz` finger reflections. Use a **6-layer `1.2 mm` controlled-impedance rigid short bridge + `2× SET023023101011`** bolted with rigid standoffs. |
| **Future slim/custom-pitch flexible xGMI bridge?** | **⚠️ Only as a new V2 redesign** | Would require (a) Stage 1/2 resolving all 4 blockers first, (b) fab-controlled impedance + field-solved transitions, (c) AC caps / clock circuit if needed, and (d) reliable spring/soldered termination rather than raw clamped fingers. |

---

### 4. V1.3 Clamp Architecture Preview (CAD & Slicer Verified · Print Pending)

| Exploded V1.3 Dual-Mode Architecture | 6-Step Dual Water-Cooled Assembly SOP |
| :---: | :---: |
| ![V1.3 exploded architecture](images/v1-clamp-v13-exploded.png) | ![6-step dual water-cooled install SOP](images/v1-clamp-v13-install-steps.png) |

| 4:1 Outer Flexure (`08A`) & 5:1 Inner Wedge (`09A/09B/04F`) | Layer-by-Layer 0.4 mm FDM Slice Audit (6 Key Fixes) |
| :---: | :---: |
| ![V1.3 X-stage mechanisms blueprint](images/v1-clamp-v13-xstage-mechanisms.png) | ![V1.3 FDM slicer layer proof](images/v1-clamp-v13-fdm-slice-proof.png) |

![V1.3 B-Rep cross-sections](images/v1-clamp-v13-cross-sections.png)

*Download STLs, full STEP assemblies, and the 1080p PBR exploded demo video from [GitHub Pre-release `v0.2.0-clamp-v1.3-wip`](https://github.com/gch762/mi50-xgmi-bridge-research/releases/tag/v0.2.0-clamp-v1.3-wip). Full BOM, print settings, and SOP live in [`hardware/v1-experimental-wip/clamp-v1.3/README.md`](../hardware/v1-experimental-wip/clamp-v1.3/README.md).*

### 5. Next Verification Gates (Mapped to `TEST_PLAN.md`)

1. Print **`07_FDM_Fit_Calibration_Coupon.stl`** first (15 min): verify `Ø1.30/1.25` pin slip fit, `0.20 mm` sacrificial bridge breakout, `3×10 mm` steel channel slide fit, `0.85 mm` 2-perimeter flexure blade, and `1.20 / 1.80 mm` open slots.
2. On FPC arrival (**G1**): caliper FPC + back `0.10 mm` PI total thickness (`0.30 ± 0.03 mm` target) and verify `3.925 mm` notch & `+0.325 mm` stagger alignment under magnification.
3. Power-off continuity (**G2–G3**): verify **`Ω ≤ 2.0 Ω`** (never buzzer mode!) across grounded fingers and key rails after clamping, plus repeatability across 3 re-clamp cycles.
4. Keep long-term 25 Gbps plans anchored on **`SET023023101011` + 6-layer `1.2 mm` rigid bridge** (**G6**).

---

## 简体中文

### 1. 为什么 V1 选压接 4 层 FPC + V1.3 压具，而不是直接焊 `SET023023101011` 硬桥？

Amphenol ICC **`SET023023101011`**（`0.65 mm`、`75+40`、`230`-pin SMT、`1.60 mm`）**依然是最终 6 层刚性生产桥的目标母座**（正规授权分销商有散片现货）。V1 阶段刻意采用 **`0` 颗 IC 的无源 4 层压接 FPC（`Rev 4.5`）+ 零支撑 3D 打印精密压具（`V1.3`）**，纯粹是为了服务 Stage 1/2 探路验证：

| 维度 | 6 层刚性硬桥 + `2× SET023023101011`（Stage 3/4 目标） | 压接 4 层 FPC `Rev 4.5` + `V1.3` 压具（Stage 1/2 探针） |
| :--- | :--- | :--- |
| **定位** | 最终 25 Gbps xGMI 互联 | 断电全扫、单卡低速 `I²C`/偏置侦察、超薄水冷机械试装 |
| **单轮试错成本** | 高（线序未锤定前，每版改板都要耗掉 `2× SET0230` ≈ ¥163–184 + 6 层板 + SMT） | 低（`0` 颗 IC，松螺丝即可换直连/倒序条带；`V1.3` 五金约 ¥27–30 可重复复用） |
| **边带调试便利性** | 细间距贴片座，不额外加排针难以挂逻辑分析仪 | `12P` 软尾直插 `1.0 mm` 底接 ZIF（`PA`/`PB` → 逻辑分析仪，后续接 `CTRL_V12B`） |
| **超薄水冷非标卡距（`P = 24.0 mm`）** | 可适配 `20.32 mm` 1 槽刚性卡距，但未在双冷头堆叠下实装验证 | 无母座本体干涉，跨 `P = 24.0 mm`（对比原厂 2 槽 `40.64 mm`），距双 `80×40×12 mm` 铝冷头保留 **`+2.5 mm`** 净空 |
| **接触与 25 Gbps 信号完整性** | 商业弹簧母座接触稳定，可做控阻抗与盘中孔 | **核心短板**：阻抗仅粗估、`4.40 mm` 压接铜指容性突变大、长期接触电阻未测 |
| **制造门槛** | 需 6 层控阻抗叠层 + SMT 贴装 | 纯 `0.4 mm` 喷嘴 FDM（PETG `188.2 g`，零光固化/零 CNC/零支撑）+ 通用 M3 五金与 `3×10` 304 扁钢 |

一句话总结：**选用 FPC 是逆向探索期的工程取舍**——在（1）线序与 `68 vs. 64` 差异、（2）AC/DC 耦合、（3）`U40`/`U50`/`U60`/`Y40` 真实身份（含 `NB3N51054` / `0x69` 假设）、（4）`k = 1–12` 电压域与协议这 4 个问题未实锤前，避免把昂贵母座浪费在盲猜上。

---

### 2. 可靠性实话实说（已核验 vs. 未验证）

- **已通过 CAD / 解析 / 切片核验（仍待首件实打）：**
  - **静态与运动干涉**：双卡总装 `48/48` 实体有效、静态干涉 `0`、**`4/4` 全行程运动碰撞 `0.0000 mm³`**；单卡总装 `26/26` 实体有效、干涉 `0`；VRM 净空 `+0.5000 mm`、SMD `+1.2369 mm`、`MT31` `+3.5249 mm`、内外片拱隙 `+1.4888 mm`（解析 `1.493 mm`）。
  - **0.4 mm FDM 可打印性**：逐层切片审计 **`18/18` 水密**、`0` 浮空岛、`0` 空中画圆、`0` 无支撑悬臂；11/18 件 `>48°` 悬垂 `0.00%`，其余 7 件仅含封闭牺牲桥（`0.40%–1.57%`）。
  - **防弯刚度**：每侧双 `3×10×100 mm` 304 不锈钢扁钢，在 `57.5 N/边` 压紧力下中心挠度仅 **`5.29 µm`**（相比纯 PETG 梁刚度提升 **`128.5×`**；换 `6061` 铝条为 `14.81 µm`）。
  - **柔性微调架寿命（`08A`）**：按严格欧拉-伯努利公式（`E = 2200 MPa`、PETG 屈服 `2.2%`），平行片 `0.797%` / V 型枢轴 `0.881%` / 耦合拉片 **`0.891%`** → 真实最低 **`SF = 2.47×`**（每 `1/4` 圈 `0.0290 mm`）。
  - **内片弯折**：M 谷内拱保持 **`R/t = 18.5`**（高于 IPC-2223 4L 静态弯折推荐下限 `12×`）。
- **尚未验证的缺口与真实风险：**
  - **尚未打印首件、尚未收货 FPC**：`07` 校准片未打，实打缩水/毛刺与在途 FPC 补强总厚（目标 `0.30 ± 0.03 mm`）尚未卡尺核实。
  - **塑料蠕变与高温**：PETG 在长期受力与显卡热风下会松弛。调正并由 Z 向 5 点顶丝锁死后，**应退松 `08B/C` 轻夹螺丝与 `08A` X 丝杠卸力**；长期通电高温须将主体（`01/04/06`）改打 **ABS / ASA / PETG-CF**。
  - **外包片弯折与软尾余量偏紧**：`P = 24.0 mm` 时外包片弧长 `40.53 mm` 超出 `38.0 mm` 纯弯区 **`2.53 mm`**，软尾自由颈仅 **`3.1 mm`**，不宜反复拆装弯折。
  - **长期接触物理未测**：230 脚接触电阻一致性、热循环松弛、微动腐蚀、机箱振动偏移均无实测数据。
  - **25 Gbps 高速红线**：单片仅接 `115/230` 针，阻抗粗估 `~66–93 Ω`（`h = 25–50 µm`）/ `~78–91.5 Ω`（`H1 = 36–50 µm`）（非实测/场解算）；`4.40 mm` 压接铜指在 `12.5 GHz` 下约 `0.30 λ`（容性反射明显）；`70.26 mm` 走线估算插损 `~4.4–7.2 dB`。**注：`engineering_audit_v13.json` 中的 `0.40 mm` 残桩仅指压垫双脊的机械接触残桩，不代表消除了铜指电容与阻抗失配。**

---

### 3. 是否适合“未来装机 / 社区他人复刻装机”？

- **✅ 适合**：Stage 1/2 断电测绘、单卡带电低速抓包、超薄水冷非标卡距机械干涉排雷，以及作为**低成本参数化 3D 打印夹具开源复用**（改 `P_CARD_PITCH` / `T_CARD` 一键重出全套 STL/STEP；**建议等本仓 `07` 校准片与首件实装报告公布后再批量打件**）。
- **❌ 不适合直接用于未来长期装机（25 Gbps xGMI 生产部署）**：长期进机箱跑 `ROCm / RCCL / vLLM` 仍应回到 **6 层 `1.2 mm` 控阻抗刚性短桥 + `2× SET023023101011`**（并加刚性铜柱锁死卡距）。
- **⚠️ 未来柔性桥的唯一正确打开方式**：如果今后仍想在异形/超薄水冷卡距下用柔性互连，必须等 Stage 1/2 结案后重新做 **V2 控阻抗 + 带 AC/时钟（如需）+ 高可靠端接的正式柔性桥**，而不能直接拿当前无源探针版 `Rev 4.5 + V1.3` 长期上机。

---

### 4. 下一步验证门禁与下载

- **Pre-release 下载（STL 18 件 ZIP + 双/单卡 STEP 总装 ZIP + 1080p 演示视频 + SHA-256）**：[`v0.2.0-clamp-v1.3-wip`](https://github.com/gch762/mi50-xgmi-bridge-research/releases/tag/v0.2.0-clamp-v1.3-wip)
- **打印、BOM 与装夹 SOP**：[`hardware/v1-experimental-wip/clamp-v1.3/README.md`](../hardware/v1-experimental-wip/clamp-v1.3/README.md)
- **许可协议**：文档、表格与渲染图采用 **`CC-BY-SA-4.0`**；CAD 模型、STL/STEP 与生成脚本采用 **`CERN-OHL-W-2.0`**。

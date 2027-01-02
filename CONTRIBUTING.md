# Contributing to `mi50-xgmi-bridge-research`

[English](#english) | [简体中文](#简体中文)

---

## English

Thank you for helping document and reverse-engineer the AMD Instinct MI50 230-pin xGMI interface. You do **not** need to ship, loan, or disassemble any hardware to make a decisive contribution.

### 1. Four Highest-Impact Ways to Help

1. **High-resolution backside photo of `102-D24403` / `102-D24401`** — evenly lit, sharp enough to see whether `0201` series AC-coupling capacitor banks, crystal/clock circuitry, or EEPROMs are populated.
2. **Oblique macro of `U50` (`TSSOP-24`) and adjacent `U40` / `U60`** — angled lighting so laser-etched part markings are legible.
3. **5-minute continuity check** on `L1`, `L16–L18`, `S1`, `S13`, and `k = 1–12` (plus `U50 Pin 12 → GND` to test the `475 Ω` `IREF` hypothesis).
   - **Important AC-cap tip:** If the bridge carries series AC-coupling caps, continuity across Connector A ↔ Connector B reads *open*. Probe **Connector A pin → nearest 0201 cap pad**, then **opposite cap pad → Connector B pin**.
   - **Important low-Z rail tip:** Always read numeric resistance (`≤ 2 Ω` for true shorts) rather than relying on continuity buzzer mode alone, which triggers on `~40 Ω` power rails.
4. **Caliper measurement** of factory receptacle center-to-center pitch and PCB outline (`L × W × thickness`).

Use the structured [Issue forms](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new/choose), or open a PR with data/photos. Text-only reports ("pin X → pin Y measured Z Ω") are also very welcome.

### 2. Photo Submission Guidelines & Naming Checklist

- **Original captures only:** Never commit watermarked marketplace photos, seller URLs, or copyrighted vendor PDFs carrying confidentiality/no-redistribution notices (link publicly hosted distributor URLs instead).
- Recommended filenames when adding original MI50 main-card captures under `photos/`:
  - `mi50_front_xgmi.jpg` — front `xGMI_CON1` fingers & serpentine traces entering `U1`
  - `mi50_back_full.jpg` — full rear overview (orientation reference)
  - `mi50_back_pin2_macro.jpg` — **priority:** rear long-bank `k = 1–12` (pin `2` end), including `R127` / `R128` and nearby ICs
  - `mi50_front_pin1_macro.jpg` — **priority:** front long-bank `k = 1–12` (pin `1` end), including `U101` / `R142` markings
  - `mi50_back_pin230_macro.jpg` — rear short-bank (pin `230` end) showing `G-P-N-G` fanout near `TP4004`

### 3. Data Discipline & Licensing

- **Separate observation from inference:** Always distinguish directly measured values or drawing dimensions from hypotheses, and keep `SIG_A` / `SIG_B` labels unless powered-on/datasheet proof establishes `P/N` polarity.
- **Safety:** Probing powered GPUs can permanently destroy silicon; verify pin alignment with power off first.
- **Licensing:** Documentation, photos, and CSV datasets are published under **CC-BY-SA-4.0**; KiCad hardware files under `hardware/` use **CERN-OHL-W-2.0**. Contributors are credited in the changelog and relevant docs.

---

## 简体中文

感谢协助完善 AMD Instinct MI50 230-pin xGMI 接口逆向资料。你**无需寄送、借出或拆焊**任何硬件即可做出关键贡献。

### 1. 四项最高价值的协助方式

1. **`102-D24403` / `102-D24401` 原厂桥背面高清照**：均匀布光、对焦清晰，用于确认是否存在 `0201` 串联隔直电容排、时钟芯片或 EEPROM。
2. **`U50`（`TSSOP-24`）及旁边 `U40`/`U60` 斜拍微距**：侧打光拍清激光丝印。
3. **5 分钟关键脚通断测试**：`L1`、`L16–L18`、`S1`、`S13`、`k = 1–12`（及 `U50 Pin 12 → GND` 是否为 `475 Ω`）。
   - **串联电容测法提示**：若桥上存在串联隔直电容，A/B 两端直通会呈开路，请测“A 座脚 → 最近 0201 焊盘”与“电容另一端 → B 座脚”。
   - **电阻档提示**：判断真实短路请看欧姆档数值（`≤ 2 Ω`），勿仅依赖蜂鸣档（`~40 Ω` 电源轨也会响）。
4. **卡尺尺寸测量**：原厂桥两母座中心距与 PCB 长/宽/厚外形。

请直接使用 [Issue 表单](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new/choose) 提交，或直接提 PR；不方便放图时纯文字写明“脚号 + 读数”同样有效。

### 2. 图片与数据规范

- **仅限原创实拍**：禁止提交带水印的电商图、卖家联系方式或标注禁止转发的厂商保密 PDF（可像 `docs/CONNECTOR.md` 一样外链分销商公开链接）。
- **事实与推断分离**：请明确区分“实测/图纸数值”与“推断假设”；未实证极性前请保留 `SIG_A` / `SIG_B` 命名。
- **许可协议**：文档、图片与 CSV 数据采用 **CC-BY-SA-4.0**，`hardware/` 下 KiCad 硬件文件采用 **CERN-OHL-W-2.0**。

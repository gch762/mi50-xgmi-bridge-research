# AMD Instinct MI50 xGMI（230-pin）桥接板逆向研究

[English](README.md) | [简体中文](README.zh-CN.md) · **`阶段 0 完成 · WIP`** · **`230 脚断电测量`** · **`82 GND / 68 组候选对`** · **`CC-BY-SA-4.0`** · [**`求助 Issue`**](https://github.com/gch762/mi50-xgmi-bridge-research/issues)

面向 AMD Instinct MI50（`Vega 20`、`gfx906`、主卡 PCB `109-D16387-10_02`）顶部 230-pin xGMI / Infinity Fabric Link 接口的开源实测逆向笔记与断电电气引脚图，目标是最终开源一块可替代稀缺原厂桥（`102-D24403` / `102-D24401`）的 6 层 KiCad 硬桥。

![MI50 金手指电气分类总览](docs/images/mi50-230p-overview.svg)

*图中依据 [`pinout_230.csv`](pinout_230.csv) 展示断电电气分类，横轴为示意序号（不可用于制板）；信号功能、通道顺序与极性仍待验证。*

---

## 按需直达

| 我想要…… | 从这里开始 |
| :--- | :--- |
| **1 分钟速览一页英文工程简报与到货测试顺序** | [`docs/PROJECT_BRIEF.md`](docs/PROJECT_BRIEF.md) · [`docs/TEST_PLAN.md`](docs/TEST_PLAN.md) |
| **下载 `v0.1.0-reference` KiCad 9 起步包 + 离线 PDF / Excel** | [**GitHub Releases**](https://github.com/gch762/mi50-xgmi-bridge-research/releases) · [`kicad/README.md`](kicad/README.md) · [`workbook/MI50-xGMI-230P-Reference.xlsx`](workbook/MI50-xGMI-230P-Reference.xlsx) |
| 下载 230 脚完整断电二极管与电阻数据 | [`pinout_230.csv`](pinout_230.csv)（231 行） |
| 按 68 组候选对绘制连接器符号骨架 | [`docs/pairs.csv`](docs/pairs.csv) · [`docs/NETS.md`](docs/NETS.md) |
| 查看 12 根边带脚纯实测表（`k = 1–12`，不含推测） | [`docs/SIDEBAND.md`](docs/SIDEBAND.md) |
| 用 `Ctrl+F` 检索矢量分段引脚图 | [1–58 脚](docs/pinmap-001-058.svg) · [59–116 脚](docs/pinmap-059-116.svg) · [117–174 脚](docs/pinmap-117-174.svg) · [175–230 脚](docs/pinmap-175-230.svg) · [GitHub Pages](https://gch762.github.io/mi50-xgmi-bridge-research/#pinmaps) |
| 核对 `SET023023101011` 母座兼容性与 Rev. 6 封装尺寸 | [`docs/CONNECTOR.md`](docs/CONNECTOR.md) |
| 查阅未验证的 `U40`/`U50`/`U60`/`Y40` 假设与卡点 | [`docs/HYPOTHESES.md`](docs/HYPOTHESES.md) |
| 查看 **为何用 FPC、可靠性/装机评估**、V1 探针与 V1.3 压具 *（勿投产）* | [`docs/FPC_RATIONALE_AND_RELIABILITY.md`](docs/FPC_RATIONALE_AND_RELIABILITY.md) · [`hardware/v1-experimental-wip/clamp-v1.3/README.md`](hardware/v1-experimental-wip/clamp-v1.3/README.md) · [`hardware/v1-experimental-wip/README.md`](hardware/v1-experimental-wip/README.md) |
| 阅读常见问题与版本变更记录 | [`docs/FAQ.md`](docs/FAQ.md) · [`CHANGELOG.md`](CHANGELOG.md) |
| 提供原厂桥照片、通断实测或数据勘误 | [`CONTRIBUTING.md`](CONTRIBUTING.md) · [填写 Issue 表单](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new/choose) |

---

## 项目进度总表（已完成 vs. 待验证）

| 阶段 | 当前状态 | 准确边界 |
| :--- | :--- | :--- |
| **断电 230 脚测绘与封装核对** | **已完成** | 230 脚断电万用表实测（[`pinout_230.csv`](pinout_230.csv)）、`SET023023101011` Rev. 6 封装交叉核对（[Issue #4](https://github.com/gch762/mi50-xgmi-bridge-research/issues/4)）、[`v0.1.0-reference`](https://github.com/gch762/mi50-xgmi-bridge-research/releases/tag/v0.1.0-reference) KiCad 9 未连线起步套件、ERC 0 错 `v1_ctrl_testrig` 原理图。 |
| **V1 测试治具板（4L FPC + 2L 控制板）** | **在途制造中** | 样板已打样/运输中——**尚未收货、尚未装配、尚未上电**。配套 **V1.3** 零支撑 FDM 压具已完成 **CAD 与切片核验（待首件打印）**（[FPC 选型与可靠性评估](docs/FPC_RATIONALE_AND_RELIABILITY.md)）。 |
| **断电台架复测** | **待测试** | 补齐主卡剩余 `L8–L21` / `S4–S13` / `k = 1–12` 精确电阻 + 样板到货后裸板通断绝缘（`Ω ≤ 2 Ω`）与 1:1 机械试装验收。 |
| **带电低速功能验证** | **待测试** | 单卡带电测量 `k = 1–12` 直流电平与 `Class A/B` 偏置 + 逻辑分析仪被动抓取 `I²C`（计划探测 `0x69` / `0x20–0x27` / `0x70–0x77` / `0x50–0x57`）。 |
| **高速 25G 桥接与 SI 验证** | **未验证 / 待决** | 通道顺序/极性、`68 vs. 64` 差异、串联 AC 电容位置、`U40`/`U50`/`U60`/`Y40` 真实身份与 25 Gbps 建链均**尚未验证**。 |

---

## 阶段 0 核心测量观察（断电万用表）

本节数据全部来自一块本人持有 MI50（`215-0914174`）的断电测量，未测项显式标 `TBD`；所有未验证推断集中放在 [`docs/HYPOTHESES.md`](docs/HYPOTHESES.md)。

1. **230 脚盘点：** **82 根 GND**（正反各 41）、**136 根主阵列针脚**（分为 **68 组候选对**，正反各 34 组）以及 **12 根边带/特殊脚**（`k = 1–12`）。
2. **正反两面电路特征截然不同：** 正面（`Class A`）压降不对称且存在每对私有 `~1.55 kΩ` 支路；背面（`Class B`）压降对称且呈现 `~2.07 kΩ` 公共网络特征——与“跨面对插假设”（`A 卡正面 ↔ B 卡背面`）相符，仍待原厂桥通断验证。
3. **耦合拓扑与 `68 vs. 64` 仍未结案：** 目前未在 MI50 主卡上识别出串联 xGMI 耦合电容（有限的断电读数不能单独排除并联路径）；68 组候选对（缺口切分为 `21 + 13`）与两条 16-lane 链路假设所需 64 对之间的差异尚无实测解释。

![正反面主阵列代表性读数对比](docs/images/mi50-array-comparison.svg)

| 类别 | 引脚（数量） | 正/反压降（V） | 对 GND 代表值 | 同对 / 跨对电阻 | 状态 |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **A（主阵列）** | 正面 `L1–L21`、`S1–S13`（34 对） | `0.397–0.402` / `0.854–0.855` | 红 GND：`4.71 kΩ`<br>黑 GND：`33.61 kΩ` | `S1`：`1.54–1.56 kΩ`；跨对：`OL` | 高速阵列 #1；`L8–L21` / `S4–S13` 待扫 `TBD` |
| **B（主阵列）** | 背面 `L1–L21`、`S1–S13`（34 对） | `0.271–0.277` / `0.277–0.279` | `2.07 kΩ`（对称） | 同对 `4.69 kΩ`；相邻 `4.76 kΩ`；跨段 `4.79 kΩ` | 高速阵列 #2（公共轨）；全扫 `TBD` |
| **A' / A_iso / C / D / E** | 边带 `k = 1–12`（12 根非地脚） | 见 [`docs/SIDEBAND.md`](docs/SIDEBAND.md) | 部分 `TBD` | `A_iso` `40.81 kΩ`；`C` `6.63 kΩ`；`D` `OL/OL` | 纯实测值，功能命名均未验证 |

![边带区 k = 1 至 12 二极管读数](docs/images/mi50-sideband-detail.svg)

*12 脚完整实测表见 [`docs/SIDEBAND.md`](docs/SIDEBAND.md)；脚号方向与表笔极性定义见 [`docs/CONNECTOR.md`](docs/CONNECTOR.md#测量约定与脚号定义)。*

---

## 给画板的人 — KiCad 9 起步套件（`v0.1.0-reference`）

已打包开箱即用的 **KiCad 9** 连接器起步工程（`1-MI50` 单卡、`2-MI50` 双卡空骨架、`4-MI50` 4 卡 Hive Ring 空骨架），内含核定 **`SET023023101011` Rev. 6 精确封装**、6 单元 / 单单元 230 脚符号库、离线 Excel 总表与浅色/暗色矢量 PDF（`CERN-OHL-W-2.0`）：[`kicad/README.md`](kicad/README.md) · [前往 Releases 一键下载](https://github.com/gch762/mi50-xgmi-bridge-research/releases)。

| 已核定 `SET023023101011` Rev. 6 封装尺寸图（`0.65 mm`, `75+40`） | 6 单元 KiCad 9 符号预览（正面 Class A 主阵列） |
| :---: | :---: |
| ![已核定 SET023023101011 Rev. 6 封装](docs/images/mi50-set0230-footprint-rev6.png) | ![KiCad 9 6 单元符号预览](docs/images/mi50-kicad-starter-preview.png) |

| 现在能用 | 现在不要画死 |
| :--- | :--- |
| [`kicad/`](kicad/) 与 [`docs/pairs.csv`](docs/pairs.csv) —— 核定 `SET023023101011` Rev. 6 封装、230 脚符号与 68 组候选对（`SIG_A` / `SIG_B`） | 通道顺序、TX/RX 方向、`P/N` 极性 |
| [`pinout_230.csv`](pinout_230.csv)、[`workbook/MI50-xGMI-230P-Reference.xlsx`](workbook/MI50-xGMI-230P-Reference.xlsx) 与 [`docs/SIDEBAND.md`](docs/SIDEBAND.md) —— 断电电气分类 | Link 0 / Link 1 划分与边带信号命名 |
| [`docs/CONNECTOR.md`](docs/CONNECTOR.md) —— 已核对的 `SET023023101011` Rev. 6 参数（`0.65 mm`、`75 + 40`、`1.60 mm`；`0.60 mm` OCP/NVLink 母座**不兼容**） | 串联 AC 耦合电容位置与 `U40`/`U50`/`U60`/`Y40` 型号 |

> **发布已布线 6 层 KiCad 硬桥前的 4 个卡点：**（1）主阵列线序/Swizzle 与 `68 vs. 64` 差异；（2）AC/DC 耦合方式及 `U40`/`U50`/`U60`/`Y40` 真实身份；（3）`k = 1–12` 边带电平与协议；（4）原厂 `D244` 母座中心距与 PCB 外形。

---

## 实拍照片

### 同族 MI100 桥板实拍（2026-12-28）

本人实拍的同族 **MI100** 桥板（`CC BY-SA 4.0`），用于参考同族机械布局；其 `U5` 芯片可隐约辨认 **`NB3N5 / 1054G`**，这也是 [`docs/HYPOTHESES.md`](docs/HYPOTHESES.md) 中 `U50` 时钟发生器假设的来源，但**不能替代 MI50 原厂 `102-D24403` 样品**。

| MI100 桥板背面（`U5`、`U6`、`U2` 与安装孔） | `U5` 放大特写（隐约可见 `NB3N5 / 1054G`） |
| :---: | :---: |
| ![MI100 桥板背面实拍](docs/images/mi100-bridge-board-mounting-holes.jpg) | ![MI100 桥板 U5 微距特写](docs/images/mi100-bridge-u5-macro-blurry.jpg) |

### 自有改装 MI50 水冷实物参考（2027-01-02）

展示非标超薄水冷堆叠的真实硬件背景（`CC BY-SA 4.0`，已裁剪并彻底剥离 EXIF/GPS）。以下三图拍自 **PCIe x16 金手指侧**与供电端（非顶部 `xGMI_CON1` 接口）；叠放图下卡为水冷改装卡、上卡为风冷参考卡，仅作净空示意。

| 超薄铝水冷头（4 水嘴）与双 8-pin EPS 供电端 | `109-D16387-10_02` 丝印与 PCIe x16 金手指尺测 | 叠放净空示意（下水冷 + 上风冷，钢尺参考） |
| :---: | :---: | :---: |
| ![自有改装 MI50 超薄铝水冷头与双 8-pin EPS 供电端](docs/images/mi50-waterblock-power-end.jpg) | ![MI50 109-D16387-10_02 丝印与 PCIe x16 金手指钢尺参考](docs/images/mi50-pcb-pcie-ruler.jpg) | ![MI50 下水冷上风冷叠放净空示意与钢尺](docs/images/mi50-waterblock-stack-clearance.jpg) |

*注：叠放图钢尺受拍摄透视/视差影响，**不能替代卡尺读数**——打印 `06_Card_Pitch_Standoff_P24.stl` 前，请先在双卡装好同款水冷头后用卡尺复核实际 PCB 中心距。*

---

## WIP 实验性测试方案（V1 —— 未实测、请勿投产）

> **请勿盲目打样。** V1 是未经带电验证的临时探路方案（无源压接 4 层 **Rev 4.5** FPC + `v1_ctrl_testrig` / `CTRL_V12B` 2 层 FR-4 调试板，KiCad `9.0.8` `ERC: 0 错误`，独立采用 `CERN-OHL-W-2.0` 许可）。在阶段 1 低速边带抓包完成前**暂不公开生产 Gerber**；线序与协议实锤后，最终 6 层硬桥计划回归 **`SET023023101011`**。

**为什么 V1 用压接 4 层 FPC + 3D 打印压具，而不直接焊 `SET023023101011`？**
- **4 个关键未知数未解前省试错成本：** 线序（`68 vs. 64`）、AC/DC 耦合、`U40`/`U50`/`U60`/`Y40` 真实身份与 `k = 1–12` 电压/协议尚未实锤；`0` 颗 IC 的压接条带松螺丝即可换版，避免每轮盲猜都耗掉 `2× SET0230`（约 ¥163–184）+ 6 层板 + SMT（`V1.3` 五金约 ¥27–30 可复用）。
- **边带调试直观安全：** `12P` 软尾直插廉价 `1.0 mm` 底接 ZIF（`PA`/`PB` → 逻辑分析仪，后续接 `CTRL_V12B`），无需飞线勾焊 `0.65 mm` 母座。
- **适配超薄水冷非标卡距（`P = 24.0 mm`）：** 对比原厂 2 槽 `40.64 mm`，可净空 **`+2.5 mm`** 跨过双 `80×40×12 mm` 铝冷头。**代价：** `12.5 GHz` 反射与长期接触未经验证——**仅适合 Stage 1/2 探路，不适合长期 25 Gbps 装机**（[完整论证与可靠性矩阵](docs/FPC_RATIONALE_AND_RELIABILITY.md)）。

![MI50-R45-CLAMP V1.3 爆炸架构 CAD 渲染图](docs/images/v1-clamp-v13-exploded.png)

*`MI50-R45-CLAMP V1.3` 爆炸架构 CAD 渲染图（`48` 实体、`0.0000 mm³` B-Rep 干涉、`18` 份零支撑 FDM STL、`4×` 304 不锈钢脊条）。**仅完成 CAD 与切片核验——待首件打印、未上电/未实测，不适合直接作为长期 25 Gbps 装机方案。** 下载：[`v0.2.0-clamp-v1.3-wip`](https://github.com/gch762/mi50-xgmi-bridge-research/releases/tag/v0.2.0-clamp-v1.3-wip)。*

![MI50-R45-CLAMP V1.3 双水冷 MI50 装配 CAD 渲染图](docs/images/v1-clamp-v13-watercooled-hero.png)

*双同款水冷 MI50 CAD 装配四视图（`P = 24.0 mm`，含 `2× 80×40×12 mm` 铝水冷头包络参考；图中“零干涉实测”仅指 **CAD B-Rep 静态干涉检查**，**尚未打印、未装机、未上电**）。*

| Rev 4.5 警示卡与 5 大硬风险 | Rev 4.5 四层无源探针总览（`90 × 80 × 0.20 mm`） |
| :---: | :---: |
| ![DO NOT BLIND-FAB 警示卡](docs/images/v1-rev45-do-not-fab-warning.png) | ![Rev 4.5 四层总览](docs/images/v1-fpc-rev45-layers.png) |

设计取舍（**为何用 FPC、可靠性与能否用于未来装机**）、V1.3 零支撑 FDM 压具（`v0.2.0-clamp-v1.3-wip`）、全套 6 张中英文参考图、原理图预览与防踩坑指引见 [`docs/FPC_RATIONALE_AND_RELIABILITY.md`](docs/FPC_RATIONALE_AND_RELIABILITY.md)、[`hardware/v1-experimental-wip/clamp-v1.3/README.md`](hardware/v1-experimental-wip/clamp-v1.3/README.md)、[`hardware/v1-experimental-wip/README.md`](hardware/v1-experimental-wip/README.md) 与 [`hardware/v1-experimental-wip/BUILD_TEST_GUIDE.md`](hardware/v1-experimental-wip/BUILD_TEST_GUIDE.md)。

---

## 如何帮忙

如果你手上有 **`102-D24403`** 或 **`102-D24401`**（好的或坏的均可），无需寄板、无需借出或拆焊，以下任意**一项**即可推动项目：

1. **原厂桥背面高清照**（排查 `0201` 串联隔直电容、时钟缓冲或 EEPROM）→ [提交桥板实拍](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new?template=bridge-photo.yml)
2. **`U50`（`TSSOP-24`）及周边 `U40`/`U60` 斜拍微距**（读取激光打标）→ [提交芯片微距](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new?template=bridge-photo.yml)
3. **5 分钟通断测量**（`L1`、`L16–L18`、`S1`、`S13` 与 `k = 1–12`；*若有串联隔直电容，请测母座脚到电容焊盘而非直通*）→ [提交实测数据](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new?template=continuity-or-caliper.yml)
4. **卡尺尺寸实测**（原厂母座中心距与 PCB 外形）→ [提交机械尺寸](https://github.com/gch762/mi50-xgmi-bridge-research/issues/new?template=continuity-or-caliper.yml)

详细测量提示与推荐拍摄命名清单见 [`CONTRIBUTING.md`](CONTRIBUTING.md)。

---

## 路线图

- **阶段 1（`$0`）：** 补齐 `L8–L21` / `S4–S13` 与 `k = 1–12` 电阻扫描，补拍 `k = 1–12` 端微距，采集 Linux 双卡基线（`dmesg`、`amd-smi xgmi`）。
- **阶段 2（低成本探针 —— 当前 WIP）：** 单卡无源探针 + `v1_ctrl_testrig`（`PA`/`PB`）测量带电直流偏置，并计划用逻辑分析仪抓取 I²C（`0x69` / `0x20–0x27` / `0x70–0x77` / `0x50–0x57`）。
- **阶段 3（回归 `SET023023101011` 的 6 层硬桥）：** 依据实测结果确定 `0201` 串联器件（`100 nF` 或 `0 Ω`）及 `k = 1–12` 时钟/控制电路。
- **阶段 4（SI 调优与发布）：** 针对 23–25 Gbps 做信号完整性优化（参考 [`Open-NVHS-Bridge`](https://github.com/xrosslink-labs/Open-NVHS-Bridge) 的 1.2 mm 6 层控阻抗叠层、antipad、斜排防玻纤效应与密集地孔），开源完整 KiCad/BOM/制板文件并探索 3 槽 / 4 卡环形拓扑。

---

## 范围、免责声明与许可

- **仅覆盖硬件侧：** 聚焦 MI50 230-pin xGMI 物理接口，不涉及 ROCm/vLLM 软件栈（`gfx906` 推理软件可参考 [`nlzy/vllm-gfx906`](https://github.com/nlzy/vllm-gfx906)）。常见检索词：MI50 xGMI 桥接、102-D24403 引脚定义、Infinity Fabric Link、`SET023023101011`。
- **独立研究声明：** 仅基于合法持有硬件实测与公开规格书，不含 NDA 原理图或专有固件；给上电 GPU 探测存在永久损坏风险，上电前务必先用二极管档核对脚位。
- **开源许可：** 文档与 `pinout_230.csv` 数据集采用 **CC-BY-SA-4.0**（[`LICENSE`](LICENSE)）；`hardware/` 下 KiCad 设计采用 **CERN-OHL-W-2.0**；后续脚本拟采用 **MIT**。复用数据时请保留 `SIG_A` / `SIG_B` 标注，勿将 `TBD` 当作已确认事实；学术或工程引用请查看 [`CITATION.cff`](CITATION.cff)。

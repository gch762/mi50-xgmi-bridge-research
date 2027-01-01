# NETS.md - connection model for schematic capture (draft)

**状态：骨架级，不是定稿原理图。** 标 `TODO(unknown)` 的地方是**未知**，不是"大概这样"。
如果你来画板：`pairs.csv` 可以直接生成 68 个差分对的符号引脚；`link` / `lane` / 极性
**不要**按本文填死。

---

## 1. Pin numbering convention

| Item | Value |
|---|---|
| Pins | `1...230` |
| `side` | `Front` (odd, 115) / `Back` (even, 115) |
| `segment` | `Long` (k axis, pins 1-150) / `Short` (m axis, pins 151-230) |
| `group` | `Edge_k1...k12`, `L1...L21` (Long) / `Short_start`, `S1...S13` (Short) |

Front and Back rows are interleaved: pin *n* (Front) and pin *n+1* (Back) sit at the
same position along the edge.

## 2. Measured composition (230 pins)

| Class | Count | Meaning |
|---|---|---|
| `GND` | 82 | 0 ohm to ground, both directions |
| `A` | 68 | differential pins on the **Front** row, 34 pairs |
| `B` | 68 | differential pins on the **Back** row, 34 pairs |
| `A_prime` | 2 | pins 1 / 3, no 1.55 kohm branch |
| `A_iso` | 2 | pins 18 / 20, isolated, no 1.55 kohm branch |
| `C` | 2 | pins 19 / 21, HV / GND-shielded |
| `D` | 2 | pins 11 / 13, the only DC-open pair |
| `E` | 4 | single-ended pins 6 / 8 / 10 / 12, all face `U50` |

Check: 82 + 68 + 68 + 2 + 2 + 2 + 2 + 4 = 230.

## 3. Candidate pairs

`pairs.csv` lists all **68** `A` / `B` pairs: Long 42, Short 26, Front row 34,
Back row 34. `SIG_A` and `SIG_B` are always 2 pins apart within the same
`(segment, group, side)`; e.g. `P01 = pin 25 (SIG_A) / pin 27 (SIG_B)`.

## 4. Link budget hypothesis

`2 links x 16 lanes x 2 (TX/RX) = 64` pairs are required by the gfx906 xGMI width.
Measured: **68**. The extra 4 pairs are unexplained.

| Hypothesis | Status |
|---|---|
| Two xGMI links per 230P edge (64 pairs) + 4 spare/aux pairs | `TODO(unknown)` |
| Front row = one link, back row = the other | `TODO(unknown)` |
| A-card Front row mates B-card Back row (cross-mating) | `TODO(unknown)`; supported by the 1.55 kohm vs 2.07 kohm asymmetry, not proven |

## 5. What is still unknown (do not draw these)

1. **Lane order** - which pair is lane 0, and TX vs RX direction.
2. **Polarity** - which of `SIG_A` / `SIG_B` is P and which is N.
3. **Link split** - which of the 68 pairs belong to link 0 and which to link 1.
4. **Sideband** - `k = 1-12`: `A_prime`, `A_iso`, `C`, `D`, `E`, `PRSNT#`, SMBus/I2C, clock, reset.
5. **AC coupling location** - no series xGMI caps identified so far; finite readings cannot exclude them, and bridge topology remains unverified.
6. **`U50` (`TSSOP-24`, unreadable laser marking)** - unverified candidates: primary 4-output differential clock generator (`NB3N51054DTR2G` / `841S104EGILF`, from MI100 `U5` capture; check `Pin 12 = 475 Ω` & I²C `0x69`); alternatives `TCA9535PWR`, `TCA9548APWR`, `SN74LVC8T245PW`, `SN74CBT3384APW`, `LPC804M101JDH24`.
7. **`U60` (`SC-70-5`, confirmed populated on `D24401`/`D24403`, NOT DNP)** - completely unidentified; no measurement supports EEPROM/validation claims. Unverified package-compatible candidates only: `24AA02T-I/LT` (I²C EEPROM), `SN74LVC1G125DCKR` (buffer), `TPS3801` (supervisor/reset).
8. **`U40` (`SOT-23-5`) & `Y40` (crystal/oscillator footprint)** - confirmed silkscreens on `D24401`; `U40` candidate `TLV70033DDCR` (unverified); `Y40` frequency unverified.

## 6. Suggested schematic skeleton

1. One 230-pin connector symbol per card, pins named `P01_P` / `P01_N` ... from `pairs.csv`.
2. Leave `link` / `lane` / polarity unconnected or as a `TODO` net class.
3. Tie the 82 `GND` pins to a single net.
4. Add the 12 sideband pins as named stubs with `TODO(unknown)` notes.
5. Keep the AC-coupling footprint **unfitted and documented** - see section 5, item 5.

## 7. How the unknowns get resolved (V0)

| Step | Method | Resolves |
|---|---|---|
| V0-1 | Continuity on a factory bridge, pin-to-pin across the two receptacles | mating map, pair-to-pair mapping |
| V0-2 | Same, both mating orientations | cross-mating hypothesis |
| V0-3 | Planned I2C scan at `0x69` / `0x20-0x27` / `0x70-0x77` / `0x50-0x57` (none detected yet!) | Test `U50` / `U60` hypotheses |
| V0-4 | Backside photo of `102-D24403` | AC coupling location |

## 8. 中文摘要

- 已测：230 针的电气分类；68 个差分对已在 `pairs.csv` 中逐对给出（P/N 按 `SIG_A` / `SIG_B` 命名）。
- 未测：lane 顺序、极性、两条 link 的归属、边带协议、AC 耦合位置、`U50` / `U60` / `U40` 真实型号及 `Y40` 频率（`D24401` 确认 `U60` 已贴装但身份完全未知；`0x69` 与 `0x50–0x57` 均仅为计划探测地址）。
- 画板建议：先用 `pairs.csv` 建连接器符号，`link` / `lane` / 极性留空并标 `TODO`，不要按本文假设填死网络名。
- 风险点：若按未验证的 lane 顺序画死，板子做出来要改的是走线，不是固件。

---

*All statements above derive from the power-off measurements in `pinout_230.csv`.
No continuity measurement across a factory bridge exists yet.*

# SIDEBAND.md - 12 sideband pins (`k = 1-12`) - measured values only

![Sideband contact readings](images/mi50-sideband-detail.svg)

*Power-off readings from the CSV. Functions remain unverified.*

This file lists **measured values only**. No inferred signal names, no function
guesses, no topology claims. Every number below is copied from `pinout_230.csv`
(Stage 0, power-off diode / resistance measurement).

Scope: the 12 pins that are neither `GND` nor part of the 68 `A`/`B` differential
pairs. `Class` and `Role` are the labels recorded during the measurement, not names
from any documentation.

## Measured values

| Pin | Side | Group | Class | Role | Fwd V | Rev V | R to GND |
|---:|---|---|---|---|---:|---:|---|
| 1 | Front | Edge_k1 | `A_prime` | `SIG_A` | 0.422 | 0.906 | - |
| 3 | Front | Edge_k2 | `A_prime` | `SIG_B` | 0.422 | 0.905 | - |
| 6 | Back | Edge_k3 | `E` | `SE_1` | 0.400 | 1.084 | - |
| 8 | Back | Edge_k4 | `E` | `SE_2` | 0.700 | 2.122 | - |
| 10 | Back | Edge_k5 | `E` | `SE_3` | 2.921 | OL | - |
| 11 | Front | Edge_k6 | `D` | `OPEN_A` | OL | OL | TBD (20M) |
| 12 | Back | Edge_k6 | `E` | `SE_4` | 0.794 | 1.193 | - |
| 13 | Front | Edge_k7 | `D` | `OPEN_B` | OL | OL | TBD (20M) |
| 18 | Back | Edge_k9 | `A_iso` | `SIG_A` | 0.392 | 0.856 | Red:4.78k/Blk:33.61k |
| 19 | Front | Edge_k10 | `C` | `SIG_A` | 0.442 | 2.160 | 4.54k (pol TBD) |
| 20 | Back | Edge_k10 | `A_iso` | `SIG_B` | 0.394 | 0.856 | Red:4.78k/Blk:33.61k |
| 21 | Front | Edge_k11 | `C` | `SIG_B` | 0.441 | 2.160 | 4.54k (pol TBD) |

Composition: 12 pins = `A_prime` 2 + `E` 4 + `D` 2 + `A_iso` 2 + `C` 2.

Notes on notation: `OL` = out of range on the meter. `Red:` / `Blk:` = meter probe
polarity. `Fwd V` / `Rev V` are diode-mode readings in volts.

## Not included deliberately

No signal names, no functional assignment, no pairing beyond the `Role` label
recorded at measurement time.

---

*Source: `pinout_230.csv`. See `NETS.md` for what remains unmeasured.*

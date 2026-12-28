# SIDEBAND.md - 12 sideband pins (`k = 1-12`) - measured only

**This file contains electrical measurements, not signal names.** No public
documentation assigns names to these pins. Any label such as `PRSNT#`, `SMBus`,
`SCL`/`SDA`, `RESET#` or `CLK` would be a guess and is deliberately absent.

Scope: the 12 pins that are **not** plain GND and **not** part of the 68
`A`/`B` differential pairs. Source: `pinout_230.csv`, Stage 0 power-off diode test.

## Measured table

| Pin | Side | Group | Class | Role | Fwd V | Rev V | R to GND | Observation (measured) |
|---:|---|---|---|---|---:|---:|---|---|
| 1 | Front | Edge_k1 | `A_prime` | `SIG_A` | 0.422 | 0.906 | - | one of a pair; same drop as main lanes but no 1.55k branch |
| 3 | Front | Edge_k2 | `A_prime` | `SIG_B` | 0.422 | 0.905 | - | one of a pair; same drop as main lanes but no 1.55k branch |
| 6 | Back | Edge_k3 | `E` | `SE_1` | 0.400 | 1.084 | - | single-ended; faces U50; 0.400/1.084 V looks like a logic-level net |
| 8 | Back | Edge_k4 | `E` | `SE_2` | 0.700 | 2.122 | - | single-ended; faces U50; 0.700/2.122 V looks like a logic-level net |
| 10 | Back | Edge_k5 | `E` | `SE_3` | 2.921 | OL | - | single-ended; faces U50; 2.921 V / OL - high-Z, divider or sense |
| 11 | Front | Edge_k6 | `D` | `OPEN_A` | OL | OL | TBD (20M) | DC-open both directions; NC or series capacitor |
| 12 | Back | Edge_k6 | `E` | `SE_4` | 0.794 | 1.193 | - | single-ended; faces U50; 0.794/1.193 V looks like a logic-level net |
| 13 | Front | Edge_k7 | `D` | `OPEN_B` | OL | OL | TBD (20M) | DC-open both directions; NC or series capacitor |
| 18 | Back | Edge_k9 | `A_iso` | `SIG_A` | 0.392 | 0.856 | Red:4.78k/Blk:33.61k | pair member; no 1.55k branch; leg resistances asymmetric (4.78k / 33.61k) |
| 19 | Front | Edge_k10 | `C` | `SIG_A` | 0.442 | 2.160 | 4.54k (pol TBD) | pair member; HV-isolated, GND-shielded; 4.54k to GND |
| 20 | Back | Edge_k10 | `A_iso` | `SIG_B` | 0.394 | 0.856 | Red:4.78k/Blk:33.61k | pair member; no 1.55k branch; leg resistances asymmetric (4.78k / 33.61k) |
| 21 | Front | Edge_k11 | `C` | `SIG_B` | 0.441 | 2.160 | 4.54k (pol TBD) | pair member; HV-isolated, GND-shielded; 4.54k to GND |

Totals: 12 pins = `A_prime` 2 + `E` 4 + `D` 2 + `A_iso` 2 + `C` 2.

## Why these 12 matter

1. All four `E` pins sit on the **Back** row and are annotated in `pinout_230.csv`
   as facing `U50`. If `U50` is a clock generator, these are the most likely
   single-ended control/clock nets on the edge.
2. `D` (pins 11 / 13) is the only pair that measures **open in both directions**.
   Either unused or series-capacitor coupled - this is the one place where a
   series cap is electrically plausible.
3. `A_prime`, `A_iso` and `C` are pair-shaped but electrically distinct from the
   68 main pairs (no 1.55 kohm branch, or asymmetric legs). They are candidates
   for the 4 unexplained pairs in the 68-vs-64 gap.

## Not known (do not assign names)

- Which pin is presence-detect, which is reset, which is clock, which is bus.
- Logic levels, drive direction, termination.
- Whether `D` is NC or series-cap coupled.

## How to resolve

| Test | Resolves |
|---|---|
| Continuity from each of these 12 pins to a factory bridge receptacle pin | pairing and destination |
| Power-on, scope or logic analyser on the 4 `E` pins during enumeration | clock vs data vs reset |
| DC bias / capacitance check on `D` (11 / 13) | NC vs series cap |

---

*Measured values only. Derived from `pinout_230.csv`; the 1.55 kohm and 2.07 kohm
branch references are explained in the main README.*

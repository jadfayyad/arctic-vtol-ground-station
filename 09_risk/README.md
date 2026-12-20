# 9 · Risk

**Method:** each risk gets a probability P (1–5) and an impact I (1–5). The cell of the 5 × 5 matrix gives its rank, using the course matrix (Technical Management 2026 V2, slides 19–20). A risk is lowered only when new evidence supports it: a simulation result, a calculation or a design change. Meeting a target does not close a risk.

> This register is the **corrected CDR register**. The version in the CDR deck (slide 26) had numbers that did not match the evidence on the other slides. [RISK_REVIEW.md](RISK_REVIEW.md) lists every change and why we made it.

## Rank matrix (cell value = rank, risks placed by their current P and I)

| P \ I | 1 | 2 | 3 | 4 | 5 |
|---|---|---|---|---|---|
| **5** | 2 | 3 | 6 | 9 | 12 |
| **4** | 2 | 3 | 5 **R2** | 8 **R8** | 11 |
| **3** | 1 | 2 | 4 **R11** | 7 **R5 R9 R10** | 10 **R6 R12** |
| **2** | 1 | 2 | 3 **R3** | 5 **R7** | 8 **R4** |
| **1** | 1 | 1 | 2 | 3 | 5 **R1** |

## Register

| ID | Risk | P | I | Initial | Now | Target | Evidence and what is still open |
|---|---|---|---|---|---|---|---|
| R1 | Landing outside the deck | 1 | 5 | 10 | **5** | 5 | Simulink, 10 weather cases: 0 landings off the deck, worst moment 0.61 m inside the ±2.5 m deck; 0.01–0.26 m touchdown error. One gust seed per case |
| R2 | Slow bay recovery on grid | 4 | 3 | 5 | **5** | 2 | Simulink thermal model: the bay is below +5 °C for 71 s at −20 °C, and still below +5 °C when the run ends at −40 °C, so TR-06 is not met. **Not lowered.** Next step: more heater power or a faster inner door, then a longer run |
| R3 | Late turnaround | 2 | 3 | 4 | **3** | 2 | Simulink + Monte Carlo of 1,918 runs: 100 % ≤ 60 min, P95 37 min. Only 58 % meet the 30 min goal |
| R4 | Insufficient flight energy | 2 | 5 | 10 | **8** | 5 | Fuel model: 12 of 15 links pass at 10 m/s headwind, all 15 at 6.5 m/s. The per-flight release check (SR-03) holds the 471, 497 and 512 km links in strong headwind, which lowers P. Impact stays at 5 (loss of the aircraft over the sea). Diversion fuel is not included yet |
| R5 | Seasonal fuel shortage | 3 | 4 | 7 | 7 | 5 | Stock model sizes the stores (1,500 l at Dikson and Sabetta, 2 × 200 l elsewhere). No new evidence on resupply |
| R6 | Cold or unsafe lift battery | 3 | 5 | 10 | **10** | 8 | The 27 Ah pack gives a 68.46 Wh margin, but only at an *assumed* 70 % cold retention (it falls 17.93 Wh short at 60 %). Sustained 137 A at −45 °C has not been tested. **Not lowered** until the cold pack test |
| R7 | Grid overload | 2 | 4 | 8 | **5** | 3 | Simulink with load management: 42.1 kW peak at −20 °C and 43.5 kW at −40 °C, against 45 kW. Unmanaged peak 62.11 kW |
| R8 | Loss of backup power | 4 | 4 | 8 | **8** | 3 | UPS covers controls and radio for the 48 s transfer. The generator case takes 638 s to restore the bay and remains open. **Not lowered** |
| R9 | Loss of precise position (RTK) | 3 | 4 | 7 | 7 | 5 | The run without RTK diverted in the blizzard; IR beacon fusion is modelled but not tested |
| R10 | Frozen or blocked door | 3 | 4 | 7 | 7 | 3 | Threshold heaters in the design; not modelled |
| R11 | Rail platform stalls | 3 | 3 | 4 | 4 | 2 | Drive modelled in Simscape with snow load; no faults injected |
| R12 | Rotor thrust limit in gusts | 3 | 5 | 10 | 10 | 8 | Blizzard −30 °C, 18 m/s: rotors saturated 46 % of the hover; 1 of 2 runs with RTK diverted after 3 go-arounds. The UAV maker owns the fix (stronger lift motors); the station can add a bigger deck, a windbreak and a 15 m/s landing limit |

**Summary:** 12 risks. 4 lowered (R1, R3, R4, R7), 3 of them with Simulink evidence (landing, turnaround time, grid load). The highest are R6 and R12 at rank 10, followed by R4 and R8 at rank 8.

## Supporting analyses

- **R4, fuel and endurance:** the longest passing link at 10 m/s headwind is Kazachye to Chokurdakh, 429 km: 6.778 h and 6.3235 kg of fuel needed against 6.5 kg usable, a margin of 0.1765 kg. Take-off mass is 34.678 kg against 35 kg. The fuel limit is 441.84 km and the time limit 507.2 km at 10 m/s, so fuel is the stricter one. A 5 % higher cruise burn cuts coverage to 10 links.
- **R6, lift battery:** 47.4 V × 27 Ah = 1,279.8 Wh nominal. At 90 % health, 70 % cold retention and a 75 % window, 604.71 Wh is usable. The demand is 6.5 kW for 4.5 min plus 10 % = 536.25 Wh, leaving a 68.46 Wh (12.77 %) margin. The minimum cold retention is 62.08 %. The current is 137 A (5.08C), and the published 10C rating covers only 15 s.

![Fuel and endurance](fuel.png)

# 5 · Concept generation, screening and selection

**Input:** the functions A1 to A6 from [step 4](../04_functional_architecture/).
**Output:** the selected concept C2 "Arctic-protected" and the five design-driving choices. These feed [6 · Architecture](../06_system_architecture/).

Functional basis (IDEF0 A1–A6) → concept generation (morphological matrix) → screening (weighted Pugh) → selection (Pareto + NASA risk analysis)

## Morphological matrix

| Function | Option | Alt. 1 | Alt. 2 | Alt. 3 | Alt. 4 |
|---|---|---|---|---|---|
| A1 Recover | Recovery method | Wheeled platform | Rail-guided platform | Direct landing | — |
| A2 Secure | Protection | Single-door shelter | Air-curtain shelter | Double-door airlock | Retractable roof |
| A2 Secure | Restraint | Manual straps | Mechanical clamp | Automatic locking | — |
| A3 Restore energy | Refuelling location | Indoor | Outdoor | Separate enclosure | — |
| A3 Restore energy | Battery restoration | Manual swap | Assisted swap | Onboard charging | — |
| A4 Configure payload | Payload handling | Manual loading | Mechanically assisted | Automated loading | — |
| A5 Check readiness | Verification method | Manual checklist | Semi-automated | Fully automated | — |
| A6 Release or hold | Departure method | Wheeled transfer | Rail-guided transfer | Direct take-off | — |

Concepts: C1 Simple · C2 Arctic-protected · C3 Automated · C4 Direct landing · C5 Compact

## Weighted Pugh matrix (datum C1)

| Criterion | Weight | C1 | C2 | C3 | C4 | C5 |
|---|---|---|---|---|---|---|
| Cost | 20 % | S | − | − | − | − |
| Performance | 20 % | S | + | + | + | + |
| Arctic operability | 30 % | S | + | S | − | + |
| Operational safety | 30 % | S | + | S | − | + |
| **Weighted score** | 100 % | 0 | **+0.6** | 0 | −0.6 | +0.6 |

Kept: C1 (datum), C2, C3 and C5. Screened out: C4 (provisional). C2 and C5 tie at +0.6, and **C2 was selected** for architecture analysis.

## The five choices that drive the design

| Decision | Rejected | Chosen | Driving criterion | Evidence |
|---|---|---|---|---|
| Recovery | Dolly pushed out, winch pulls it in | Powered platform on rails | No operator outside at −45 °C; the same position every time for the clamp | Simulink: recovery in 257 s, 0 interlock faults |
| Shelter access | One bay door to the outside | Airlock with two doors | The hall never opens straight to the outside air | Simulink at −40 °C: peak 43.5 kW (within 45 kW), but the bay stays below +5 °C to the end of the run, so TR-06 is still open |
| Landing aid | GNSS only | Laser/IR beacon + RTK | Land on a 5 × 5 m platform at night and in snow | Simulink: 0.01–0.26 m in 8 of 10 weather cases |
| Fuel | Refuel outside on the apron | Dispenser in the warm hall, tank ≥ 25 m away | No fuelling in −45 °C wind; fuel stock kept away from people | Hall built as an explosion-hazard room (vapour alarms, Ex equipment) |
| Basing | 4 bases, 5 UAVs (option A) | 7 bases + 1 spare (option D) | Deliveries within 5 h / 7 h | Fleet model: 75 % on time with A, 96 % with D |

## Iterations

| Step | Version | What changed |
|---|---|---|
| Analysis | — | Hybrid, not battery: a battery-only VTOL cannot reach the lane and return |
| Stations | v1.1 | 16 stations, 4 roles; spacing set by the 348 km reach and the 512 km hop |
| Requirements | v2.0 | Needs turned into testable system requirements |
| Design | v3.0 | Dolly and winch, fuel inside; freezer tests planned as the prototype |
| Simulink | v1 → v4 | Rails, airlock, laser beacon. The simulation replaced the freezer prototype and changed the design |

## UAV modifications (Mitsubishi SE-VTOL for Arctic operations)

35 kg maximum takeoff mass · 3.4 m wingspan · 5 kg payload · 100 km/h cruise

1. **Insulate the removable lift battery.** At −40 °C the model predicts that 25 mm of aerogel keeps a 2 kg pack above +5 °C for 10 h from a +25 °C start. This still has to be rechecked for the 5.074 kg pack.
2. **Guide the aircraft with an infrared beacon.** The beacon on the platform sends a signal upward from the deck centre, and a detector on the aircraft tracks it during descent.

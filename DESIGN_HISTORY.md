# Design history: PDR → CDR

Each iteration below is one commit in this repository's history, in the order the design changed. Every entry records what we had, the evidence that made us change it, the decision, and what it affected (requirements, interfaces, subsystems). This is the change record behind slide 41 (configuration management). After CDR, new changes follow the same pattern: GitHub issue → assess → approve → pull request.

<!-- IT-0 -->
## IT-0 · PDR baseline (November 2026)

| Area | State at PDR |
|---|---|
| Concept | Unmanned box with an opening roof |
| Aircraft and energy | Generic battery eVTOL, charged on a conductive platform; charging time [TBD] |
| Network | Stations at NSR ports, no sizing |
| Requirements | 26 shall statements, most values [TBD] |
| Architecture | 12 logical components in Capella, 25 interfaces |
| Verification | Digital twin planned; freezer tests planned as the prototype |
| Risk | 20 risks, 11 high, scored by judgement |

Steps 01 (stakeholders and SVN), 02 (ConOps) and 04 (IDEF0 functions) are the problem definition that every later iteration builds on.

<!-- IT-1 -->
## IT-1 · Aircraft: battery eVTOL → hybrid SE-VTOL

- **Problem:** a battery-only VTOL cannot reach the shipping lane and come back, and lithium batteries lose capacity and power in Arctic cold. Charging on the platform also made turnaround time open-ended.
- **Decision:** Mitsubishi SE-VTOL, a 35 kg hybrid with a gasoline engine for cruise and a battery for vertical lift. Turnaround becomes refuelling plus a 5 min lift-battery swap.
- **Affects:** SR-02 (restore energy), TR-10 (35 kg, 3.4 m span); a new SS3 Fuel subsystem; SS4 gets battery swap and charging; UAV modifications (insulated lift battery, IR detector); risks R4, R5 and R6.

<!-- IT-2 -->
## IT-2 · Network and requirements: stations v1.1, requirements v2.0

- **Problem:** stations at "NSR ports" could not be sized, and most requirement values were [TBD].
- **Decision:** 16 stations at real sites in four roles (hub, supply, lane, relay), spaced by the 348 km reach and the 512 km maximum hop; 7 bases + 1 spare UAV (option D: 96 % on time, against 75 % with option A). Requirements v2.0: 9 system requirements and 10 technical requirements, each with a value and a pass test.
- **Affects:** 01 siting, 03 requirements, SR-06 (stock), SR-08 (availability).

<!-- IT-3 -->
## IT-3 · Concept: opening-roof box → staffed heated hangar (C2)

- **Problem:** an opening roof exposes the whole bay at −45 °C and in snow, and an unmanned box cannot do the inspection and battery swap.
- **Decision:** morphological matrix → weighted Pugh (C2 and C5 tie at +0.6) → **C2 Arctic-protected**: a staffed heated hall with a two-door airlock and fuel dispensed inside. Design v3.0 still used an unpowered dolly and a winch.
- **Affects:** 05 concept selection; subsystems SS1 to SS6; SR-04.

<!-- IT-4 -->
## IT-4 · Interfaces: haul mechanism moved underground

- **Problem:** the haul rope and drive on the floor crossed the doors, the airlock seals and the operator's walkway, and froze in snow.
- **Decision:** the capstan drive, return pulley and rope loop run in a rope channel below floor level. The doors close over flush thresholds with heaters and notch seals.
- **Affects:** the interface register grew from 25 to 51 interfaces (27 internal, 24 external) in an N² DSM, with 4 managed closely (UAV ↔ deck and clamp, station control ↔ doors and platform, power → every subsystem, comms ↔ control centre). Parts in CAD SS2.2 and SS2.3; risks R10 and R11.

<!-- IT-5 -->
## IT-5 · Power: grid limit 45 kW vs ~65 kW peak → generator and load management

- **Problem:** the host grid allows 45 kW, but heaters, door actuators, the platform drive, the fuel pump and the battery chargers together peak at about 62–65 kW (62.11 kW with every load on).
- **Decision:** a 50 kW diesel generator behind an automatic transfer switch, a 3 kVA online UPS for controls and radio, and load management in station control (defer charging first). A 65 kW grid supply is kept as an option.
- **Affects:** SS4 architecture; SR-07 and TR-08; interfaces IR-E-1 to IR-E-4 and IR-S-3 (generator placement); risks R7 and R8. The simulated peak with load management is 42.1 kW (−20 °C) and 43.5 kW (−40 °C).

<!-- IT-6 -->
## IT-6 · Simulink v1 → v4: rails, airlock, laser beacon

- **Problem:** the dolly and winch needed an operator outside at −45 °C, and GNSS alone cannot put the UAV on a 5 × 5 m deck at night in snow.
- **Decision:** a powered platform on rails, an airlock with an inner and outer door, and a laser/IR beacon with RTK. The Simulink digital twin replaced the freezer prototype.
- **Evidence:** recovery in 257 s with 0 interlock faults; 0.01–0.26 m touchdown error in 8 of 10 weather cases; a Monte Carlo of 1,918 turnarounds with P95 37 min.
- **Affects:** 08 integration and V&V; TR-01 to TR-08; risks R1, R2, R3, R7 and R12.

<!-- IT-7 -->
## IT-7 · CAD v3.0 → v3.1: longer airlock

- **Problem:** the inner door hit the UAV when it opened.
- **Decision:** the airlock goes from 7.0 to 9.5 m. The outer door, apron and rails move 2.5 m out, and the platform parks at 16.7 m in the airlock and 27.0 m outside.
- **Affects:** 07 CAD; the simulation layout (`gs_params.m`).

<!-- IT-8 -->
## IT-8 · CDR baseline (December 2026)

Risk, compliance, cost and business case are added, and the CDR deck is frozen. After the review, the risk register and the requirement status were corrected to match the evidence (see [09_risk/RISK_REVIEW.md](09_risk/RISK_REVIEW.md)). Tagged `v1.0-cdr`.

# Verification and validation matrix (CDR baseline)

This is the right side of the V. Methods: **A** analysis, **S** simulation (Simulink digital twin), **T** test, **I** inspection, **D** demonstration.

At CDR the station is verified by **simulation and analysis only**. The physical tests in the pass-test column are the plan for the prototype and the first season.

## Integration

| Level | What is integrated | Where | Result |
|---|---|---|---|
| Subsystem | Each block (UAV and landing aid, shelter mechanics, thermal, power, mission manager) | `src/`, `model/` | Each block runs on its own with fixed inputs |
| System | All blocks in one model, driven by the Stateflow mission manager (14 phases) | `model/arctic_vtol_ground_station.slx` | Full 330 s turnaround runs end to end in snow and at −40 °C |
| Interfaces | Airlock interlock (DR-INT), power budget, UAV ↔ deck | Mission manager, power block, landing block | 0 interlock faults; 42.1 kW peak; 0 landings off the deck |
| Operations | Service steps in the bay (not in Simulink yet), added by Monte Carlo | `scripts/run_turnaround_full.m` | 1,918 turnarounds |

## Technical requirements (subsystem level)

| ID | Requirement (short) | Method | Evidence | Status |
|---|---|---|---|---|
| TR-01 | Touchdown ≤ 0.5 m | S | 0.01–0.26 m in the 8 cases that landed ([weather matrix](results/weather_matrix.txt)) | Verified (S) |
| TR-02 | Below 4 m only with a ≤ 0.1 m fix, else abort | S | Blizzard runs aborted and diverted safely | Verified (S) |
| TR-03 | Recover in 12 m/s + 3 m/s gusts; hold or divert above 15 m/s | S | Met at 12 m/s; at 18 m/s, 1 of 2 runs with RTK diverted | Verified with caveat |
| TR-04 | Call to warm bay ≤ 5 min | S | 257 s (4.3 min) in snow ([report](results/report_snow.txt)) | Verified (S) |
| TR-05 | Turnaround ≤ 60 min (goal 30) | S + A | 100 % of 1,918 runs ≤ 60 min, P95 37 min, 58 % ≤ 30 min | Verified with caveat |
| TR-06 | Bay back to ≥ +5 °C within 10 min, down to −45 °C | S | −20 °C: below +5 °C for 71 s (lowest +3.0 °C). −40 °C: lowest −4.0 °C, not back at the 330 s end of the run | **Not verified**: needs a longer run and more heat or a faster inner door |
| TR-07 | Secure the UAV within 30 s of touchdown | S | 10 s | Verified (S) |
| TR-08 | Grid peak ≤ 45 kW | S | 42.1 kW (−20 °C), 43.5 kW (−40 °C) | Verified (S) |
| TR-09 | Control link ≥ 99 %, backup ≤ 60 s | — | Not modelled | Open |
| TR-10 | Accept 35 kg, 3.4 m span | S + I (CAD) | 35 kg in every run; CAD clearance check with the reference UAV | Verified (S, I) |

## System requirements (system level)

| ID | Requirement (short) | Method at CDR | Evidence | Planned pass test | Status |
|---|---|---|---|---|---|
| SR-01 | Ready again within 60 min | S + A | TR-04, TR-05 | 20 timed turnarounds at −45 °C, ≤ 60 min in ≥ 95 % | Verified by S + A |
| SR-02 | Restore the energy the next flight needs | A | Fuel: 12 of 15 links at 10 m/s headwind, all 15 at 6.5 m/s. Battery: 68.46 Wh margin at an assumed 70 % cold retention | Fuel and charge ≥ plan + reserve, every run | Partly: cold battery not tested |
| SR-03 | Release no unfit UAV | S (landing aborts) | TR-02; GO/NO-GO logic in the mission manager | Injected faults → 100 % NO-GO | Open: fault injection not done |
| SR-04 | Work down to −45 °C, polar night, 10 m/s wind | S | TR-03, TR-06 | Climate chamber, wind and night run | **Open (TR-06)** |
| SR-05 | Pass every record and log to the control centre | — | — | 100 % received, all fields filled | Open |
| SR-06 | Enough consumables between resupplies | A | Stock model, high case (400 flights): no shortage | Stock model | Verified by A |
| SR-07 | Grid ≤ 45 kW, no port or airport interference | S | TR-08 | Logged peak over a turnaround ≤ 45 kW | Verified by S (grid part) |
| SR-08 | ≥ 95 % availability in the season | — | — | Reliability model, then first-season data | Open |
| SR-09 | Linked to the control centre, backup link | — | TR-09 | Link ≥ 99 %, backup ≤ 60 s | Open |

## Validation against the stakeholder needs

Validation asks whether we built the right station. At CDR it rests on the ConOps walk-through in the Capella scenarios (ES-1, ES-2, FC-1) and on the simulated turnaround video. Real validation comes in the first navigation season.

| Need | Validated by | Status |
|---|---|---|
| N-01, N-02 (fast medicine, weather data on request) | Fleet model: 96 % of flights within 5 h / 7 h; 97 % of ship-hours in reach | Analysis |
| N-03 (predictable turnaround) | Monte Carlo: P95 37 min | Analysis + simulation |
| N-04, N-11 (only safe UAVs; within the rules) | GO/NO-GO design; [permits table](../10_compliance_and_permits/) | Design review |
| N-08 (operator works inside) | Rails and airlock: no operator outside in the simulated turnaround | Simulation |
| N-10 (limited grid load) | 43.5 kW peak at −40 °C | Simulation |
| N-05, N-06, N-09, N-12 | Records, links, resupply and availability | Open: first season |

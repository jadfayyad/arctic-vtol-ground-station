# System requirements (v2.0, CDR baseline)

| ID | The system shall… | Pass test | From needs |
|---|---|---|---|
| SR-01 | return a landed UAV ready for its next flight within 60 min | 20 timed turnarounds at −45 °C; ≤ 60 min in ≥ 95 % of runs | N-01, N-02, N-03, N-12 |
| SR-02 | restore the UAV's energy to what the next flight needs | Fuel and battery charge ≥ flight plan + reserve, every run | N-07 |
| SR-03 | release no UAV that is not in the state its next flight needs | Injected faults (low fuel, sensor, overweight, CG, unlatched): 100 % NO-GO | N-04, N-11 |
| SR-04 | work down to −45 °C, in polar night and wind up to 10 m/s | Climate chamber, 10 m/s wind and a night run: all functions work | N-08 |
| SR-05 | pass every turnaround record and flight log to the control centre | 100 % of records received, all fields filled | N-05 |
| SR-06 | hold enough consumables to run between planned resupplies | Stock model, high case (400 flights): no shortage | N-09 |
| SR-07 | stay within host limits: grid draw ≤ 45 kW, no port or airport interference | Peak draw logged over a turnaround with heating on ≤ 45 kW | N-10, N-11 |
| SR-08 | be available for at least 95 % of the navigation season | Reliability model, then first-season data ≥ 95 % | N-01, N-02, N-12 |
| SR-09 | keep each station linked to the control centre and its hub, with a backup link | Link up ≥ 99 % of the season; switch to backup in ≤ 60 s when the main link is cut | N-06 |

## Derived design requirements (used in the turnaround Monte Carlo)

| ID | Requirement | From |
|---|---|---|
| H-16 | Turnaround goal ≤ 30 min (touchdown to launch) | SR-01 |
| H-04 | De-ice and dry ≤ 10 min, only if iced | SR-01, SR-04 |
| E-01 | Lift battery swap ≤ 5 min | SR-01, SR-02 |
| H-09 | Load parcel (medical and supply flights) | SR-01 |
| F-04 | Fuel flow 10 l/min | SR-02 |
| F-05, H-14 | Bond and connect the nozzle; fuelling interlocks | SR-03, SR-04 |
| H-05 | Exhaust fans: vent after refuelling | SR-04 (safety) |
| P-04 | Load cells check mass and centre of gravity | SR-03 |
| H-13, C-03 | GO/NO-GO and launch authorisation from the control centre | SR-03 |

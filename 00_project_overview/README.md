# 0 · Project overview

## Mission

Get unmanned aircraft that serve ships on the Northern Sea Route ready for their next flight in Arctic conditions. Ships then get medical supplies quickly and safely, within the rules of the authorities and the host sites. Every flight also collects weather and ice data for Arctic services.

- **Aircraft:** Mitsubishi SE-VTOL, a 35 kg hybrid (a gasoline engine for cruise and a battery for vertical lift), 3.4 m span, 5 kg payload, about 100 km/h.
- **Network:** 16 stations of four types (hub, supply, lane and relay) and 8 UAVs (7 bases plus 1 spare). Expected traffic is about 208 flights a season in the base case and 400 in the high case.
- **Turnaround:** land, haul the UAV in through an airlock, refuel and swap the lift battery in the heated hall, check, then release. All of it within 60 min, down to −45 °C.

## Team

| Member | Role | Main contributions |
|---|---|---|
| **Jad Fayad** | Team Leader · Simulation, integration and test | Simulink/Simscape digital twin ([08](../08_integration_and_verification/)): integrates the subsystems in one model and tests the design against the requirements |
| **Macmillan Gudo** | Configuration Manager | CDR baseline, naming and change control |
| **Yasir Khan** | Electrical Engineer · V&V | SS4 power; verification and validation planning (pass tests, verification matrix) |
| **Varvara Vylusk** | Mechanical Lead | Station mechanics and CAD ([07](../07_detailed_design_cad/)) |

## How we worked

Stakeholders → ConOps → Requirements → Functions (IDEF0) → Concepts and architecture → Interfaces → V&V and simulation → Risk assessment, cost and future steps

## From PDR to CDR

| | At PDR (November) | Final design (December) |
|---|---|---|
| Concept | Unmanned box with an opening roof; battery UAV charged on a conductive platform | Staffed heated hangar with a two-door airlock; platform hauled in on rails |
| Aircraft and energy | Generic battery UAV, charging time [TBD] | Mitsubishi SE-VTOL 35 kg hybrid: refuel plus a 5 min lift-battery swap |
| Network | Stations at NSR ports, no sizing | 16 stations at real sites, 348 km reach, 97 % of ship-hours covered |
| Requirements | 26 shall statements, most values [TBD] | 9 system and 10 technical requirements, each with a value and a pass test. In the model, 6 TRs are met, 2 are met with a caveat (TR-03, TR-05), 1 is not met (TR-06) and 1 is not modelled (TR-09) |
| Architecture | 12 logical components in Capella, 25 interfaces | Morphological matrix and weighted Pugh; 6 subsystems; 51 interfaces in a DSM, 4 critical |
| Verification | Digital twin planned | Simulink model: 6DoF landing, IR beacon and RTK fusion, thermal, power; Monte Carlo of 1,918 turnarounds |
| Risk | 20 risks, 11 high, scored by judgement | 12 risks; 4 lowered, 3 of them with Simulink evidence (landing, turnaround time, grid load). See [09_risk](../09_risk/) |
| Added since PDR | — | IDEF0, 3D CAD and animations, cost estimate (about 57 M₽ per station), permits table |

The full change record, one entry per iteration, is in [DESIGN_HISTORY.md](../DESIGN_HISTORY.md).

## Future of the project

![Future](future.png)

- **Control centre in the stations:** hubs run operations on site, even if the mainland link drops.
- **Medicine and cargo to ships:** the 35 kg UAV today, the 90 kg-class SE-VTOL-5 later (which needs a larger deck and bay).
- **Weather and ice data:** every flight feeds an Arctic weather and ice service.
- **Close the gaps:** a UAV pad on an icebreaker covers the 654 km gap in the Laptev Sea.

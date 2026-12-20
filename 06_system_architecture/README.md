# 6 · System architecture and interfaces

**Input:** concept C2 and the driving trades from [step 5](../05_concept_selection/).
**Output:** the subsystem breakdown and interfaces that [7 · CAD](../07_detailed_design_cad/) and [8 · Integration and V&V](../08_integration_and_verification/) implement.

## Hierarchy: station → subsystems → components

| Subsystem | Main components |
|---|---|
| **SS1 Heated shelter** | Hall at +10 °C, never below +5 °C; battery room behind a fire wall |
| **SS2 Securing mechanism** | Laser beacon + RTK landing aid; platform on rails with a capstan drive; airlock with inner and outer doors; deck clamp (power + wired data) |
| **SS3 Fuel** | Tank or drums ≥ 25 m outside; double-walled pipe; wall dispenser in the hall |
| **SS4 Power** | Grid ≤ 45 kW, 50 kW diesel generator, 3 kVA UPS; lift-battery swap and charging |
| **SS5 System check** | Load cells in the platform; self-test over MAVLink via the clamp; operator check → GO / NO-GO |
| **SS6 Comms and records** | Link to the control centre + backup; turnaround record and log |

## Interfaces: N² matrix (DSM)

![Interface DSM](interfaces_n2.png)

There are 51 interfaces: 27 internal and 24 external, each of type I (information), S (spatial), M (material) or E (energy). They come from the interface register in the Capella model. Four are managed closely:

| Critical interface | IDs | Evidence |
|---|---|---|
| UAV ↔ landing deck and clamp | ER-I-3, ER-S-1, ER-I-4, ER-E-2 | 0.01–0.26 m touchdown error |
| Station control ↔ doors and platform (airlock interlock DR-INT) | IR-I-2, IR-I-3 | 0 interlock faults |
| Power → every subsystem | ER-E-1, IR-E-1 to IR-E-4 | 42.1 kW peak against the 45 kW limit |
| Comms ↔ control centre | ER-I-1, ER-I-2, ER-I-6 | Switch to backup in ≤ 60 s (not modelled yet) |

## SS4 station power grid

- **Normal supply:** the port grid (IF-6, 230/400 V AC, 50 Hz) feeds the station through an automatic transfer switch.
- **Peak demand:** 62.11 kW with every load on, which is why load management is needed. With load management the simulated peak is 42.1 kW in snow and 43.5 kW at −40 °C, both within the 45 kW limit.
- **Grid outage:** the UPS keeps the controls and radio live for the simulated 48 s transfer. Heating and drives pause.
- **Backup supply:** the 50 kW diesel generator. Once its power is stable, heat is restored first, and total demand is limited to 50 kW.

## Capella: logical and physical architecture

| Diagram | What it shows |
|---|---|
| [LCBD Logical Components](capella/LCBD_Logical_Components.png) | Logical component breakdown |
| [LAB Subsystems and Interfaces](capella/LAB_LA_Subsystems_and_Interfaces.png) | The six subsystems and their interfaces |
| [LAB Functions Allocated to Subsystems](capella/LAB_LA_Functions_Allocated_to_Subsystems.png) | Which subsystem performs each function |
| [PCBD Physical Breakdown](capella/PCBD_Physical_Breakdown.png) | Physical components |
| [PAB Physical Links](capella/PAB_Physical_Links.png) | Physical links between nodes |
| [PAB Deployment](capella/PAB_Deployment_Behaviours_on_Nodes.png) | Behaviour components deployed on nodes |
| [MSM Mission Manager Phases](capella/MSM_Mission_Manager_Phases.png) | Mode and state machine of the station controller (also the Stateflow chart in the simulation) |

![LAB](capella/LAB_LA_Subsystems_and_Interfaces.png)
![PAB](capella/PAB_Physical_Links.png)

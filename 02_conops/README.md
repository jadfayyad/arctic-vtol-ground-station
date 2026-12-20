# 2 · Concept of operations

**Input:** stakeholders, the SVN and operational capabilities from [step 1](../01_stakeholders_and_needs/).
**Output:** the operational sequence that [3 · Requirements](../03_requirements/) and [4 · Functions](../04_functional_architecture/) are built on.

![ConOps](conops.png)

Two kinds of mission start a turnaround:

- **Medical mission (with a parcel):** the ship asks the Maritime Rescue Centre, which asks the control centre, or the ship asks the control centre directly.
- **Weather mission (no parcel):** the Arctic weather and ice services ask the control centre.

The control centre sends one turnaround order to the station. Two decisions shape every turnaround: is the UAV already here (recover it or not), and is it a medical mission (load a parcel or not).

1. **Recover:** the landing aid (IR/laser beacon and RTK) guides the UAV onto the platform, and the platform is hauled in through the airlock doors.
2. **Secure:** the deck clamp latches and connects power and the wired data link.
3. **Restore energy:** fuel goes in and the lift battery is swapped.
4. **Configure payload:** the parcel is loaded, for medical missions only.
5. **Check readiness:** load cells check mass and centre of gravity, the built-in test runs over MAVLink, and the operator checks for cracks.
6. **Release or hold:** the doors open, the platform goes out, the clamp opens and the control centre authorises the launch.

These six steps are the six boxes of the IDEF0 A0 diagram.

| Landing | Turnaround |
|---|---|
| ![Landing](landing_v2.png) | ![Turnaround](turnaround_bw.png) |

## Capella: system analysis and scenarios

| Diagram | What it shows |
|---|---|
| [MCB Mission and Capabilities](capella/MCB_Mission_and_Capabilities.png) | Mission and system capabilities |
| [SAB System and Actors](capella/SAB_System_and_Actors.png) | The station as a black box with its actors |
| [SDFB FC-1 Nominal turnaround](capella/SDFB_FC1_Nominal_turnaround_arriving_UAV_medical.png) | Functional chain FC-1: arriving UAV, medical mission |
| ES-1a … ES-1e | Exchange scenario ES-1: recover an arriving UAV |
| ES-2a … ES-2d | Exchange scenario ES-2: service it and release it |

**ES-1: recover an arriving UAV**

| | |
|---|---|
| ![ES-1a](capella/ES_ES1a_Call_and_open_the_airlock.png) | ![ES-1b](capella/ES_ES1b_Platform_out_ready_to_land.png) |
| ![ES-1c](capella/ES_ES1c_Landing.png) | ![ES-1d](capella/ES_ES1d_Secure_and_retract.png) |
| ![ES-1e](capella/ES_ES1e_Into_the_bay.png) | |

**ES-2: service it and release it**

| | |
|---|---|
| ![ES-2a](capella/ES_ES2a_Deice_and_selftest.png) | ![ES-2b](capella/ES_ES2b_Energy_and_parcel.png) |
| ![ES-2c](capella/ES_ES2c_Check_and_decide.png) | ![ES-2d](capella/ES_ES2d_Release_and_report.png) |

![FC-1](capella/SDFB_FC1_Nominal_turnaround_arriving_UAV_medical.png)

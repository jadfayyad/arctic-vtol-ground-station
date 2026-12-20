# T4 UAV Turnaround Station: Arctic ground stations for the Northern Sea Route

**Team 4 · Systems Engineering · Skoltech · Critical Design Review, December 2026**
Jad Fayad (Team Leader; simulation, integration and test) · Macmillan Gudo (Configuration Manager) · Yasir Khan (Electrical Engineer, V&V) · Varvara Vylusk (Mechanical Lead)

[![Turnaround simulation](08_integration_and_verification/docs/media/preview.gif)](media/T4_turnaround_combined_v4.mp4)

> **Mission:** get unmanned aircraft that serve ships on the Northern Sea Route (NSR) ready for their next flight in Arctic conditions. Ships then get medical supplies quickly and safely, within the rules of the authorities and the host sites. Every flight also collects weather and ice data for Arctic services.

| 16 stations | 8 UAVs | ≤ 60 min | 35 kg |
|---|---|---|---|
| from Amderma to Cape Schmidt | 7 bases + 1 spare | turnaround, down to −45 °C | Mitsubishi SE-VTOL hybrid, 100 km/h |

## How to read this repository: the V

The folders follow the systems-engineering V (NASA SE Handbook). The left side decomposes the problem from stakeholder needs down to a design. The bottom is the realised design. The right side integrates the design and verifies it against each level on the left. Each step has a README with what we did, the key result, its figures and the Capella diagrams that belong to it.

```
 DECOMPOSITION AND DEFINITION                                      INTEGRATION, VERIFICATION AND VALIDATION

 01 Stakeholders and needs ◄──────────── validates ───────────────► 08 Validation against the needs
     02 ConOps             ◄──────── verifies ─────────────► 08 System verification against SR-01…09
         03 Requirements   ◄──── verifies ─────────► 08 Verification against TR-01…10
             04 Functions, 05 Concepts ◄── tests ──► 08 Integration: one Simulink model of all subsystems
                 06 Architecture and interfaces ◄──► 08 Interface tests: airlock interlock, power budget
                          \                              /
                           07 Detailed design: CAD v3.1 (realisation)

 Technical management, across the V:  09 Risk · 10 Compliance · 11 Cost and business case · 12 CDR (review gate)
 Model backbone:  capella_model/ (Arcadia OA → SA → LA → PA) holds steps 01–06 in one model
```

| V | Step | Folder | Key result at CDR |
|---|---|---|---|
| | 0 | [Project overview and team](00_project_overview/) | Mission, team roles, PDR → CDR changes |
| Left | 1 | [Stakeholders and needs](01_stakeholders_and_needs/) | 23 stakeholders in 7 groups, an SVN with 23 value flows, 12 needs, 16 sites covering 97 % of ship-hours |
| Left | 2 | [Concept of operations](02_conops/) | 2 mission types, 6 turnaround steps, scenarios ES-1 and ES-2 |
| Left | 3 | [Requirements](03_requirements/) | 9 system and 10 technical requirements, each with a pass test |
| Left | 4 | [Functional architecture](04_functional_architecture/) | IDEF0 A-0 and A0: six functions, one for each ConOps step |
| Left | 5 | [Concept selection](05_concept_selection/) | Morphological matrix, weighted Pugh matrix and 5 driving trades; concept C2 "Arctic-protected" |
| Left | 6 | [System architecture and interfaces](06_system_architecture/) | 6 subsystems, 51 interfaces (27 internal, 24 external), 4 critical |
| Bottom | 7 | [Detailed design (CAD)](07_detailed_design_cad/) | Station CAD v3.1 split by subsystem, Blender source and renders |
| Right | 8 | [Integration, test and V&V](08_integration_and_verification/) | Simulink/Simscape digital twin, a Monte Carlo of 1,918 turnarounds, and the [verification matrix](08_integration_and_verification/VERIFICATION_MATRIX.md) |
| Mgmt | 9 | [Risk](09_risk/) | Register of 12 risks with a 5 × 5 matrix and the evidence for each risk |
| Mgmt | 10 | [Compliance and permits](10_compliance_and_permits/) | 8 authorities, with the approvals each one needs |
| Mgmt | 11 | [Cost and business case](11_cost_and_business_case/) | About 57 M₽ per station, and the payback of a 4-station network |
| Gate | 12 | [CDR presentation](12_cdr_presentation/) | Final deck and speaker notes |
| | | [Capella model](capella_model/) | The full Arcadia model and the scripts that build it |
| | | [Media](media/) | Teaser, turnaround and haul-mechanism videos |

## Design history

The git history follows the design iterations from PDR to CDR: one commit per iteration (IT-0 to IT-8), tagged `v1.0-cdr` at the review. [DESIGN_HISTORY.md](DESIGN_HISTORY.md) records each change, the evidence behind it and what it affected.

## Tools

| Part | Open with |
|---|---|
| Capella model | Capella 6.x or later, via *File > Import > Existing project* on `capella_model/T4_Turnaround_Station` |
| CAD | Blender 4.x (`.blend`). The STLs preview directly on GitHub |
| Simulation | MATLAB R2023b or later with Simulink, Simscape and the Aerospace Blockset. Open `08_integration_and_verification/ArcticVtolGroundStation.prj` |
| Analysis scripts | Python 3.10 or later |
| Presentation | PowerPoint |

## Getting the files

Large binaries (`.blend`, `.stl`, `.mp4`, `.gif`, `.pptx`, `.docx`, `.slx`) are stored with [Git LFS](https://git-lfs.com):

```bash
git lfs install
git clone https://github.com/<user>/arctic-vtol-ground-station.git
```

## Configuration management

This repository is the CDR baseline. Released documents follow the naming rule `T4_<Document>_vX.Y_YYYYMMDD.<ext>`. After CDR every change goes through: GitHub issue (request) → impact and risk assessment → approval by the team lead → pull request with a new version → verification.

## Credits

Developed for the **Systems Engineering** course at the **Skolkovo Institute of Science and Technology (Skoltech)**. MIT License, see [LICENSE](LICENSE).

# Capella model: T4 Turnaround Station

The full Arcadia model behind steps 01–06. Each exported diagram also sits in the step folder where it belongs.

| Arcadia level | Diagrams | Step |
|---|---|---|
| Operational analysis | OEBD Stakeholders, OAB SVN, OCB Operational Capabilities | [01](../01_stakeholders_and_needs/) |
| System analysis | MCB, SAB, SFBD, FC-1, ES-1a…e, ES-2a…d | [02](../02_conops/), [04](../04_functional_architecture/) |
| Logical architecture | LCBD, LAB (subsystems and interfaces), LAB (functions allocated) | [06](../06_system_architecture/) |
| Physical architecture | PCBD, PAB (physical links), PAB (deployment), MSM Mission Manager | [06](../06_system_architecture/) |

## Open the model

1. Install Capella (6.x or later).
2. *File > Import > General > Existing Projects into Workspace* → select `capella_model/T4_Turnaround_Station`.
3. Open `T4_Turnaround_Station.aird`.

## Contents

| Path | What |
|---|---|
| `T4_Turnaround_Station/` | The model (`.capella` semantic model, `.aird` diagrams, `.afm`) |
| `diagrams/` | All diagrams exported as PNG |
| `validation/validation-results.html` | Capella model validation report |
| `generator/` | Python scripts that build the model from the modelling guide (`data.py` holds the content: stakeholders, SVN flows, needs, SRs, functions, components), plus `run.bat` |
| `T4_Capella_Modelling_Guide.docx` | Team modelling guide: what goes in each Arcadia layer |

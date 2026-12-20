# 4 · Functional architecture

**Input:** the ConOps steps ([step 2](../02_conops/)) and the requirements ([step 3](../03_requirements/)).
**Output:** the functions that the concepts in [5 · Concept selection](../05_concept_selection/) must perform.

## IDEF0 A-0: one function, get the UAV ready again

![IDEF0 A-0](idef0_A-0.png)

| | |
|---|---|
| **Inputs** | Arriving or resident UAV; fuel and a charged lift battery; mission parcel if needed |
| **Controls** | Turnaround order; aircraft limits and readiness criteria; safety rules; launch authorisation |
| **Outputs** | UAV ready and released, or held (NO-GO); turnaround record and flight log; removed lift battery |
| **Mechanisms** | Trained turnaround operator; station servicing and support; communications and data |

Holding the UAV is a valid output (SR-03).

## IDEF0 A0: six functions, one per ConOps step

![IDEF0 A0](idef0_A0.png)

A1 Recover → A2 Secure → A3 Restore energy → A4 Configure payload → A5 Check readiness → A6 Release or hold

- A resident UAV bypasses A1 and goes straight to A2 (the first ConOps decision).
- The parcel goes into A4 for medical missions only (the second decision).
- Launch authorisation (C4) controls A6 only: the control centre has the last word.

## Capella

[SFBD System Functions](capella/SFBD_System_Functions.png): the system function breakdown in Capella, which matches the IDEF0 decomposition.

![SFBD](capella/SFBD_System_Functions.png)

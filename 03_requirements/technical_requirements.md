# Technical requirements (CDR baseline)

| ID | The station shall… | From | Result in the model | Status |
|---|---|---|---|---|
| TR-01 | touch the UAV down within 0.5 m of the target point | SR-01, 04 | 0.01–0.26 m in the 8 weather cases that landed | Met |
| TR-02 | continue below 4 m only with a position fix of ≤ 0.1 m, and abort safely otherwise | SR-03 | Blizzard runs diverted safely | Met |
| TR-03 | recover the UAV in mean wind up to 12 m/s with 3 m/s gusts; hold or divert above 15 m/s | SR-04 | Met at 12 m/s; at 18 m/s, 1 of 2 runs with RTK diverted | Met, with caveat |
| TR-04 | bring the UAV from call to the warm bay in ≤ 5 min, with snow and ice on moving parts | SR-01, 04 | 4.3 min (257 s) in snow | Met |
| TR-05 | complete a turnaround in ≤ 60 min (goal 30 min) | SR-01 | 100 % of 1,918 runs ≤ 60 min, P95 37 min; only 58 % within 30 min | Met, with caveat |
| TR-06 | recover bay temperature to ≥ +5 °C in less than 10 min, outside down to −45 °C | SR-04 | Snow −20 °C: lowest +3.0 °C, below +5 °C for 71 s. Cold −40 °C: lowest −4.0 °C, still below +5 °C when the 330 s run ends | **Not met / not shown** |
| TR-07 | secure the landed UAV against wind within 30 s of touchdown | SR-02, 03 | 10 s | Met |
| TR-08 | draw ≤ 45 kW peak from the grid | SR-07 | 42.1 kW (snow), 43.5 kW (−40 °C) | Met |
| TR-09 | keep the control link up ≥ 99 %, with a backup in ≤ 60 s | SR-05, 09 | — | Not modelled yet |
| TR-10 | accept a UAV of up to 35 kg and 3.4 m span (SE-VTOL specs) | SR-01 | 35 kg in every run | Met |

**Summary:** 6 met, 2 met with a caveat, 1 not met (TR-06), 1 not modelled (TR-09).

The 0.5 m, 0.1 m, 5 min and 10 s values are our proposed targets.

> **CDR correction:** the deck marked TR-06 as "Met: … both recovered in less than 7 min", but the thermal results (slide 38) show the −40 °C case still below +5 °C at the end of the run. The PDR → CDR slide also said "9 of 10 met". Both now match the simulation results. See [09_risk/RISK_REVIEW.md](../09_risk/RISK_REVIEW.md).

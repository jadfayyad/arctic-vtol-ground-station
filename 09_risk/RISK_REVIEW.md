# Risk and consistency review (CDR deck → repository baseline)

We checked the CDR risk register (slide 26) against the evidence on the other slides, the speaker notes and the simulation results. These are the inconsistencies we found and how this repository fixes them. **Slides 26, 42 and the tech-requirements slide should be updated to match.**

## Risk register

| # | Where | Inconsistency | Fix in this repo |
|---|---|---|---|
| 1 | Slide 26, R2 | R2 was lowered 5 → 4 "with simulation evidence", but the thermal results (slide 38) show the bay below +5 °C in both cases and not recovered at −40 °C. The evidence shows the risk, it does not reduce it | R2 Now = 5 (P4/I3), not lowered |
| 2 | Slide 26, R4 and R6 | Impact was lowered 5 → 4 "because that is the only cell for rank 7" (speaker notes). Impact describes the consequence (loss of the aircraft over the sea), and a mitigation cannot lower it | Impact kept at 5. R4: P lowered to 2 by the per-flight fuel check → rank 8. R6: P unchanged because cold retention is assumed and untested → rank 10 |
| 3 | Slide 26, R8 | Lowered 8 → 5 with no evidence; the notes say the 638 s generator case "remains open under R8" | R8 Now = 8, not lowered |
| 4 | Slide 26, R7 evidence | "43 kW peak, 225 s to restore +5 °C". The simulation gives 42.1 kW (−20 °C) and 43.5 kW (−40 °C), and 225 s does not match either thermal case (71 s below +5 °C; not recovered by 330 s). Bay recovery belongs to R2, not R7 | R7 evidence = 42.1 / 43.5 kW. The 225 s figure is removed until its source run is found |
| 5 | Slide 26 notes vs slide 16 | Unmanaged peak given as 62.73 kW in the notes and 62.11 kW on the power-grid slide | 62.11 kW used (slide 16). **Check which run is right** |
| 6 | Slide 42 | "3 lowered with simulation evidence (landing, cold bay, turnaround time)", but slide 26 lowers 7 risks (R1, R2, R3, R4, R6, R7, R8), and the cold bay is not supported | 4 lowered (R1, R3, R4, R7), 3 with Simulink evidence: landing, turnaround time, grid load |
| 7 | Limitations slide vs R12 | The blizzard thrust limit is called "low likelihood, critical consequence", but R12 is scored P3/I5 | R12 kept at P3/I5 (1 of 2 RTK runs diverted). **The limitations slide should say "possible", not "low"** |

## Related numbers outside the register

| # | Where | Inconsistency | Fix in this repo |
|---|---|---|---|
| 8 | Tech-requirements slide, TR-06 | Marked "Met … both recovered in less than 7 min", while the notes on the same slide say "TR-06 is not met" and slide 38 shows −40 °C not recovered by 330 s | TR-06 = not met / not shown |
| 9 | Tech-requirements notes | "Seven are met, two with a caveat", plus TR-06 not met and TR-09 not modelled, makes 11 of 10 | 6 met, 2 with a caveat (TR-03, TR-05), 1 not met, 1 not modelled |
| 10 | Slide 42 | "9 of 10 met" | Same as #9 |
| 11 | Trades slide vs slide 38 | "Bay under +5 °C for 103 s" at −40 °C, while slide 38 says "103 s, not back by 330 s" | Stated as "not recovered by the end of the 330 s run" |
| 12 | Slide 42 vs cost slide | "About 40 M₽ per station" vs "≈ 57 M₽ one station, mid estimate (33–81)" | 57 M₽ used everywhere |
| 13 | Slide 28 | "Raises the margin from 2.4 Wh (25 Ah pack)". With the same derating and 47.4 V, a 25 Ah pack gives 559.9 Wh, a 23.7 Wh margin, not 2.4 Wh | Kept the 27 Ah result. **Check the old pack's voltage or capacity** |
| 14 | Iterations slide | "Requirements v2.0: SR-01 to SR-08", but the baseline has SR-01 to SR-09 | SR-01 to SR-09 |

All other numbers we checked are consistent: the fuel arithmetic on slide 27, the battery arithmetic on slide 28 apart from #13, the turnaround Monte Carlo, the landing results, and every rank in the slide-26 table against the matrix.

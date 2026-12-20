# 11 · Cost and business case

## Cost of one station: about 57 M₽, and 80 % of it is the heated hall

| Subsystem | Main items | M₽ |
|---|---|---|
| SS1 | Heated hall, ~940 m² sandwich panel (CAD v3.1), built in the Arctic at ×2 the mainland price; heaters, ATEX fans, vapour alarms | 25–64 |
| SS2 | Rails, platform, capstan drive; two airlock doors; RTK base, laser beacon, deck clamp | 3.6–5.8 |
| SS3 | Store, EX50 pump, 30 m double-walled pipe, leak detection, wall entry; dispenser, hose, nozzle | 0.38–0.62 |
| SS4 | 45 kW grid connection, 50 kW diesel generator, UPS, spare lift batteries and charger | 1.3–2.4 |
| SS5–6 | Load cells, diagnostics; VSAT kit + backup satellite link, record server | 0.5–1.0 |
| All | Design, permits, commissioning (10 %, assumed) | 3.0–7.3 |
| **Total** | Drum station; a tank station adds ≈ 0.08 M₽ | **33–81, mid ≈ 57** |

The biggest saving is a smaller hall: at about 300 m², a station costs about 26 M₽. The detailed BOM script is in [07_detailed_design_cad/bom/station_bom.py](../07_detailed_design_cad/bom/station_bom.py).

Prices: team quotes (SS3); sandwich-panel hangar 12.5–33 k₽/m² (MTK Engineering, Dec 2025); TSS AD-50S generator 616 k₽; VSAT kit 51–100 k₽ (KiteNet); RTK base ≈ 350 k₽ (PrinCe iBase). The Arctic ×2 factor is assumed.

## Business case: 4 standalone stations

| | Value |
|---|---|
| 4 hub-size stations (2 bays, 1,500 l tank), 74 M₽ each | 296 M₽ |
| 5 UAVs (25 M₽ each, assumed) + control centre | 155 M₽ |
| **Build cost** | **≈ 0.45 bn₽** |
| Staff year-round · own resupply · UAV upkeep · other | 44 · 24 · 19 · 20 M₽ |
| **Running cost per year** | **≈ 106 M₽** |
| Flights a year to cover running cost · fleet maximum | ≈ 350 · ≈ 1,200 |
| Payback at 400 flights a year | never |
| Payback, flights +15 %/yr after year 3 | year 9 (year 8 with a 300 m² hall) |

Four stations give up coverage: 77 % of ship-hours in reach and 75 % on time, against 97 % and 96 % with 16 stations. Assumed revenue: 700 k₽ per medical mission (2 Mi-8 hours at 350 k₽/h), 150 k₽ per weather mission, a 60/40 mix; staff at 220 k₽ per person-month.

Scripts: `business_case.py` (the case above) and `payback_hall_variants.py` (payback with a smaller hall). Run with Python 3.10 or later.

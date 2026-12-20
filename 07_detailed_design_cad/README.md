# T4 UAV Turnaround Station: CAD model v3.1

Team 4 · Skoltech · 11 Dec 2026

CAD of one turnaround station for hybrid VTOL drones on the Northern Sea Route, split by the system hierarchy: station → subsystems (SS1 to SS6) → components.

## What is in here

- **`00_Assembly/`**: the whole station as one STL, plus the Blender source file (`.blend`) with the turnaround animation.
- **One folder per subsystem**, with one STL per part. SS2 and SS3 are split one level further into sub-subsystems.
- **`REF_UAV_Mitsubishi_SE-VTOL/`**: the reference aircraft (35 kg SE-VTOL), for clearance checks only. It is not part of the station.
- **`SITE/`**: floor slab and windsock.
- **SS4, SS5, SS6**: not modelled as parts yet. Each folder has a README saying what it covers.

## Conventions

- **File names:** `T4_<subsystem code>_<part>_v<version>_<YYYYMMDD>.stl`, for example `T4_SS2-3_Door_Inner_v3.1_20261211.stl`.
- **Units:** metres, Z up, every part in its station position (world coordinates). The parts line up when loaded together.
- **Pose:** exported at frame 1 of the animation: doors closed, platform in the bay.
- **Format:** binary STL, which GitHub shows as a 3D preview. The `.blend` is the editable source. Track `*.blend` and `*.stl` with Git LFS if the repository grows.
- **Part tags:** `ID` is the inner airlock door and `ED` the outer one; `L` and `R` are the left and right actuators.

## Change log

- **v3.1 (11 Dec 2026):** airlock lengthened by 2.5 m (7.0 → 9.5 m) so the inner door clears the UAV when it opens. The outer door, apron and rails moved 2.5 m out. The platform now parks at 16.7 m in the airlock and 27.0 m outside.
- **v3.0 (11 Dec 2026):** baseline model.

## Tree

```
T4_Station_CAD_v3.1/
├── 00_Assembly/
│   ├── T4_Station_Assembly_v3.1_20261211.stl
│   └── T4_System_Design_v3.1_20261211.blend
├── REF_UAV_Mitsubishi_SE-VTOL/
│   ├── T4_REF_Airframe_v3.1_20261211.stl
│   ├── T4_REF_Booms_Motors_v3.1_20261211.stl
│   └── T4_REF_Propellers_v3.1_20261211.stl
├── SITE/
│   ├── T4_SITE_Floor_Slab_v3.1_20261211.stl
│   ├── T4_SITE_Windsock_Mast_v3.1_20261211.stl
│   └── T4_SITE_Windsock_v3.1_20261211.stl
├── SS1_Heated_Shelter/
│   ├── T4_SS1_Hangar_Shell_v3.1_20261211.stl
│   ├── T4_SS1_Roof_Snow_v3.1_20261211.stl
│   ├── T4_SS1_Roof_Units_v3.1_20261211.stl
│   ├── T4_SS1_Roof_v3.1_20261211.stl
│   ├── T4_SS1_Trim_v3.1_20261211.stl
│   ├── T4_SS1_Wall_Lamps_v3.1_20261211.stl
│   └── T4_SS1_Windows_Lit_v3.1_20261211.stl
├── SS2_Securing_Mechanism/
│   ├── SS2.1_Landing_Aid/
│   │   ├── T4_SS2-1_Apron_Edge_Lights_v3.1_20261211.stl
│   │   ├── T4_SS2-1_Deck_Lights_v3.1_20261211.stl
│   │   └── T4_SS2-1_Laser_Beam_v3.1_20261211.stl
│   ├── SS2.2_Platform_and_Haul/
│   │   ├── T4_SS2-2_Capstan_Drum_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Drive_Gearmotor_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Platform_Chassis_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Pulley_Bracket_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Rails_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Return_Pulley_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Rope_Channel_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Rope_Loop_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Wheel_FL_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Wheel_FR_v3.1_20261211.stl
│   │   ├── T4_SS2-2_Wheel_RL_v3.1_20261211.stl
│   │   └── T4_SS2-2_Wheel_RR_v3.1_20261211.stl
│   └── SS2.3_Airlock_and_Doors/
│       ├── T4_SS2-3_ActCyl_ED_L_v3.1_20261211.stl
│       ├── T4_SS2-3_ActCyl_ED_R_v3.1_20261211.stl
│       ├── T4_SS2-3_ActCyl_ID_L_v3.1_20261211.stl
│       ├── T4_SS2-3_ActCyl_ID_R_v3.1_20261211.stl
│       ├── T4_SS2-3_ActRod_ED_L_v3.1_20261211.stl
│       ├── T4_SS2-3_ActRod_ED_R_v3.1_20261211.stl
│       ├── T4_SS2-3_ActRod_ID_L_v3.1_20261211.stl
│       ├── T4_SS2-3_ActRod_ID_R_v3.1_20261211.stl
│       ├── T4_SS2-3_DoorFrame_ED_v3.1_20261211.stl
│       ├── T4_SS2-3_DoorFrame_ID_v3.1_20261211.stl
│       ├── T4_SS2-3_Door_Inner_v3.1_20261211.stl
│       ├── T4_SS2-3_Door_Outer_v3.1_20261211.stl
│       ├── T4_SS2-3_NotchSeals_ED_v3.1_20261211.stl
│       ├── T4_SS2-3_NotchSeals_ID_v3.1_20261211.stl
│       ├── T4_SS2-3_ThresholdHeater_ED_v3.1_20261211.stl
│       ├── T4_SS2-3_ThresholdHeater_ID_v3.1_20261211.stl
│       ├── T4_SS2-3_Threshold_ED_v3.1_20261211.stl
│       ├── T4_SS2-3_Threshold_ID_v3.1_20261211.stl
│       └── T4_SS2-3_Walls_Bay_Airlock_v3.1_20261211.stl
├── SS3_Fuel/
│   ├── SS3.1_Storage/
│   │   ├── T4_SS3-1_Bunded_Pad_v3.1_20261211.stl
│   │   ├── T4_SS3-1_Fence_Bollards_v3.1_20261211.stl
│   │   ├── T4_SS3-1_Pump_Cabinet_Heated_v3.1_20261211.stl
│   │   ├── T4_SS3-1_Pump_EX50_and_Suction_v3.1_20261211.stl
│   │   ├── T4_SS3-1_Tank_1500L_v3.1_20261211.stl
│   │   ├── T4_SS3-1_Tank_Fittings_v3.1_20261211.stl
│   │   ├── T4_SS3-1_Tank_Skid_v3.1_20261211.stl
│   │   └── T4_SS3-1_Warning_Sign_v3.1_20261211.stl
│   ├── SS3.2_Transfer_Line/
│   │   ├── T4_SS3-2_Cable_Tray_F5_v3.1_20261211.stl
│   │   ├── T4_SS3-2_Pipe_DoubleWalled_v3.1_20261211.stl
│   │   ├── T4_SS3-2_Pipe_Inside_v3.1_20261211.stl
│   │   ├── T4_SS3-2_Pipe_Supports_v3.1_20261211.stl
│   │   └── T4_SS3-2_Wall_Entry_Valves_v3.1_20261211.stl
│   └── SS3.3_Dispenser/
│       ├── T4_SS3-3_Bonding_Reel_v3.1_20261211.stl
│       ├── T4_SS3-3_Dispenser_Cabinet_v3.1_20261211.stl
│       ├── T4_SS3-3_Dispenser_Internals_v3.1_20261211.stl
│       ├── T4_SS3-3_EStop_v3.1_20261211.stl
│       ├── T4_SS3-3_Hose_EN1360_v3.1_20261211.stl
│       └── T4_SS3-3_Nozzle_v3.1_20261211.stl
├── SS4_Electrical_Power/
│   └── README.md
├── SS5_System_Check/
│   └── README.md
└── SS6_Communications_Records/
    └── README.md
```

## Other folders in this step

- **`blender/`**: `T4_Teaser_v3_20261214.blend` (the teaser). The editable station and turnaround animation `.blend` is in `T4_Station_CAD_v3.1/00_Assembly/`.
- **`renders/`**: still renders of the station (arctic scene, landing pad, fuel area).
- **`bom/station_bom.py`**: bill of materials for one station, used in [11 · Cost](../11_cost_and_business_case/).

The design traces up the V to the subsystems in [06 · Architecture](../06_system_architecture/). The simulation in [08](../08_integration_and_verification/) uses the same geometry (CAD frame: Y along the rails, platform parked at Y = 5 m).

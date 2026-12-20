# 8 · Integration, test and V&V

This is the right side of the V. The Simulink/Simscape model below integrates all subsystems (landing aid, platform and doors, thermal, power, mission manager) into one digital twin. It tests them against the requirements from [03_requirements](../03_requirements/). At CDR it takes the place of a physical prototype.

- **[VERIFICATION_MATRIX.md](VERIFICATION_MATRIX.md)**: every SR and TR with its method, evidence and status, plus validation against the stakeholder needs
- `scripts/run_turnaround_full.m`: Monte Carlo of 1,918 turnarounds (simulated motion plus the service steps drawn from assumed ranges)
- `scripts/run_wx_seeds_v4.m`: weather matrix with several turbulence seeds
- `docs/cdr_figures/`: the simulation figures and equations used in the CDR deck

---

## Simulation model: Arctic VTOL Ground Station

A system-level simulation, built in MATLAB, Simulink and Simscape, of an autonomous ground station that lands a 35 kg hybrid VTOL UAV in an arctic snowstorm and brings it into a heated shelter.

[![Simulation preview: the UAV lands and is pulled into the shelter](docs/media/preview.gif)](docs/media/arctic_landing_video.mp4)

*Click the preview for the full video (76 s, 1080p).*

A platform rolls out of the heated bay through an airlock, the UAV lands on it guided by a laser beacon and RTK GNSS, and the platform carries it back inside. One model covers the mission logic, the mechanics, the flight, the weather, the heat balance and the electrical load.

| Landing in 12 m/s wind | Cutaway view of the airlock and bay |
|---|---|
| ![UAV descending on the laser beam](docs/images/05_landing.png) | ![UAV entering the heated bay](docs/images/07_cutaway_view.png) |

## Results: snow case

Outside air −20 °C, mean wind 12 m/s from 45° with Dryden turbulence, visibility 600 m (60 m near the ground).

| Quantity | Simulated result |
|---|---|
| Station sequence, from the first door opening to the last door closed | 257 s (4.3 min) |
| Touchdown error | 1.7 cm |
| Go-arounds | 0 |
| Peak electrical power | 42.1 kW (grid limit 45 kW) |
| Lowest bay air temperature | 3.0 °C, below the 5 °C requirement for about 71 s |

These values come from **one run with fixed turbulence seeds**. They are simulation results and have not been validated on hardware. The bay temperature requirement is not met in this case.

![Main signals of the snow run](docs/images/results_snow.png)

### Landing in other weather

`scripts/run_weather_matrix.m` runs the same weather, controller and force code in a fast stand-alone harness with simple gusts. The UAV landed in 8 of 10 cases. Both blizzard cases with wind from 45° ended in three go-arounds and a diversion.

| Case | Wind from | RTK | Heated optics | Landed | Touchdown error |
|---|---|---|---|---|---|
| Clear day | 45° | yes | yes | yes | 0.13 m |
| Clear night | 45° | yes | yes | yes | 0.12 m |
| Ice fog | 45° | yes | yes | yes | 0.01 m |
| Snow | 45° | yes | yes | yes | 0.25 m |
| Freezing fog | 45° | yes | yes | yes | 0.06 m |
| Blizzard | 45° | yes | yes | **diverted** | – |
| Snow, in the shelter's lee | 180° | yes | yes | yes | 0.15 m |
| Blizzard, in the shelter's lee | 180° | yes | yes | yes | 0.05 m |
| Snow | 45° | yes | no | yes | 0.26 m |
| Blizzard | 45° | no | yes | **diverted** | – |

The snow case gives 0.25 m here and 1.7 cm in the full model because the gusts differ. Treat the 1.7 cm as one sample, not as the system's accuracy.

## Model

![Top level of the Simulink model](docs/images/01_top_level.png)

| Block | What it models |
|---|---|
| `Mission_Manager` | Stateflow supervisor with 14 phases and door interlock |
| `Shelter_Mechanics` | Doors, platform and drives in Simscape, 3-D geometry and arctic scene |
| `UAV_and_Landing_Aid` | 6DoF flight, wind, shelter wake, landing aids, flight controller, aerodynamics, landing gear |
| `Thermal_Model` | Bay and airlock air, heaters, heat lost through open doors |
| `Power_and_Logging` | Power demand against the grid limit, logged signals |

[docs/model_description.md](docs/model_description.md) explains each block with its equations.

## Requirements

MATLAB **R2023b** or newer (built and tested in R2023b Update 3) with:

- Simulink, Stateflow
- Simscape, Simscape Multibody, Simscape Electrical, Simscape Driveline
- Aerospace Blockset and Aerospace Toolbox

## Getting started

1. Clone or download the repository.
2. Open `ArcticVtolGroundStation.prj` in MATLAB. It sets up the path.
3. Run:

```matlab
run_turnaround
```

The 3-D animation opens in Mechanics Explorer, and the mission report prints at the end. **The complete 330 s run takes over an hour on a typical PC.** To stop after the landing, or to change the weather:

```matlab
stopTime = 170;  wxCase = 'fog';  run_turnaround
```

For a quick check of the landing without the full model:

```matlab
caseIdx = 4;  run_weather_matrix      % snow case only
```

In Mechanics Explorer, *View > Camera* switches between the fixed station view and the camera that follows the UAV.

## Repository layout

```
ArcticVtolGroundStation.prj   MATLAB project: open this first
run_turnaround.m              runs the full mission and reports the results
model/                        Simulink model
src/                          parameters (gs_params.m), weather cases, controller, physics
scripts/                      mission report, weather matrix
cad/                          STL geometry of the station, UAV and surroundings
results/                      reports of the reference runs
docs/                         model description, screenshots, video
```

All parameters are in [`src/gs_params.m`](src/gs_params.m), each marked as a specification or an assumption.

The functions in `src/fcn_*.m` are also embedded in the model's MATLAB Function blocks. After changing one, paste the new code into the block as well.

## Limitations

- Many parameters are engineering estimates: platform and door mass, friction, heater sizes, UAV stability derivatives, sensor noise.
- Servicing in the bay (inspection, battery swap or recharge) and the next launch are not modelled.
- The hangar building and landscape are scenery. Wind, wake and heat calculations use the bay and airlock only.
- In the animation the snow drifts slower than the simulated wind, so that single flakes stay visible.

## Credits

Developed for the **Systems Engineering** course at the **Skolkovo Institute of Science and Technology (Skoltech)**.

Released under the [MIT License](../LICENSE). MATLAB and Simulink are registered trademarks of The MathWorks, Inc.

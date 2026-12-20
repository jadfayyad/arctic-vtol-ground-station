# Model description

Axes: the station uses x along the rails (positive outwards), y lateral, z up. The flight model uses north-east-down (NED) and body axes.

## Mission_Manager

A Stateflow chart steps through 14 phases. Each phase ends when its feedback condition is met, for example "outer door fully open".

![Mission manager chart](images/03_Mission_Manager_chart.png)

| Phase | Start (s) | Duration (s) |
|---|---|---|
| 0 Idle, station called | 0.0 | 20.0 |
| 1 Inner door opening | 20.0 | 13.3 |
| 2 Platform: bay to airlock | 33.3 | 37.1 |
| 3 Inner door closing | 70.5 | 12.5 |
| 4 Outer door opening | 82.9 | 13.3 |
| 5 Platform extending | 96.2 | 37.1 |
| 6 Landing | 133.4 | 21.4 |
| 7 Securing the UAV | 154.8 | 10.0 |
| 8 Platform retracting | 164.8 | 37.1 |
| 9 Outer door closing | 202.0 | 12.5 |
| 10 Inner door opening | 214.4 | 13.3 |
| 11 Platform: airlock to bay | 227.7 | 37.1 |
| 12 Inner door closing | 264.9 | 12.5 |
| 13 Done | 277.4 | |

(Snow case.)

## Shelter_Mechanics

Each door and the platform has a DC motor, a spring-applied brake and a gearbox. The platform is pulled by a rope and capstan, and the top-hinged doors are moved by linear actuators. `fcn_drive_ctrl.m` controls each drive with a trapezoidal speed profile and a PI speed loop. The `Arctic_Scene` and `Laser_Beam` subsystems are for display only.

## UAV_and_Landing_Aid

![UAV block](images/02_UAV_and_Landing_Aid.png)

The block is a closed loop: the UAV state sets the wind it feels, wind and controller commands set the forces, and the forces set the next state.

### 1. Rigid body

The Aerospace Blockset 6DoF (Euler angles) block integrates, with $m = 35$ kg and $J = \mathrm{diag}(9, 9, 17)$ kg m²:

$$m\,(\dot V_b + \omega \times V_b) = F_b \qquad J\dot\omega + \omega \times J\omega = M_b \qquad \dot X_e = \mathrm{DCM}^T V_b$$

### 2. Wind

Wind shear (MIL-F-8785C, Category C, $z_0 = 0.15$ ft, heights in ft):

$$u_w(h) = W_{20}\,\frac{\ln(h/z_0)}{\ln(20/z_0)}$$

Dryden turbulence at low altitude:

$$\sigma_w = 0.1\,W_{20} \qquad \frac{\sigma_u}{\sigma_w} = \frac{1}{(0.177 + 0.000823\,h)^{0.4}} \qquad L_w = h \qquad L_u = \frac{h}{(0.177 + 0.000823\,h)^{1.2}}$$

$$H_u(s) = \sigma_u \sqrt{\frac{2L_u}{\pi V}}\;\frac{1}{1 + \frac{L_u}{V}s}$$

The total wind is $W = W_{shear} + W_{gust}$.

### 3. Weather and shelter wake (`fcn_weather.m`)

The wake length follows Wilson's building-wake scaling, where $B_s$ and $B_L$ are the smaller and larger of the shelter's height and crosswind width. At distance $s$ behind the lee face:

$$R = B_s^{2/3} B_L^{1/3} \qquad D = f_L f_Z\,e^{-s/3R} \qquad w_{down} = 0.30\,U D\,e^{-((s-R)/R)^2}$$

The along-wind speed drops by $1.1\,U D$, and first-order random turbulence with $\sigma = 0.35\,U D$ is added. In front of the shelter the air slows down and rises. The block also tracks airframe ice, lens frost and snow on the beacon.

### 4. Landing aids and flight controller (`fcn_flight_controller.m`)

The laser signal weakens with range $r$ and visibility (Koschmieder):

$$\mathrm{SNR} = \mathrm{SNR}_{ref}\left(\frac{r_{ref}}{r}\right)^2 \tau_{air}\,\tau_{rotor\,snow}\,(1-\text{frost})(1-\text{snow}) \quad\text{(reduced further by sun glare)}$$

It locks at SNR 10 and drops out below 6. The controller then falls back to RTK GNSS.

- **Sequence:** approach, hover at 15 m, descent at 1 m/s, then 0.4 m/s below 4 m.
- **Decision height:** below 4 m a laser or RTK fix is required. Without one for 4 s the UAV goes around, and after three go-arounds it diverts.
- **Guidance:** $v_{cmd} = K_p(x_{target} - \hat x)$, $a_{cmd} = K_v(v_{cmd} - v) + K_i\int(v_{cmd} - v)\,dt$, $F_{req} = m\,a_{cmd} - m\,g$.
- **Force split:** a search over pitch and roll finds the attitude where rotors, pusher and wing lift together best give $F_{req}$.
- **Attitude:** $M_{cmd} = J(K_{att}\,e_{att} - K_d\,\omega) - M_{aero}$, allocated to the four lift rotors.

### 5. Forces and moments (`fcn_forces_moments.m`)

$$v_a = \mathrm{DCM}(V_e - W) \qquad \alpha = \operatorname{atan2}(w, u)$$

The wing model blends from attached flow to a flat plate with the stall function $\sigma(\alpha)$, so it stays valid when hovering in strong wind:

$$C_L = (1-\sigma)(C_{L0} + C_{L\alpha}\alpha) + 2\sigma\,\mathrm{sgn}(\alpha)\sin^2\alpha\cos\alpha$$

$$C_D = (1-\sigma)(C_{Dmin} + K C_L^2) + \sigma(C_{Dmin} + C_{D90}\sin^2\alpha)$$

Rotor thrust (limited by the cold battery), gravity, four spring-damper landing feet with friction, and the deck clamp are added:

$$F_b = F_{rotors} + F_{aero} + F_{gravity} + F_{gear} \qquad M_b = M_{rotors} + M_{aero} + M_{gear}$$

## Thermal_Model

A Simscape thermal network covers the bay air, airlock air, both floors, the platform and the UAV. `fcn_thermal_ctrl.m` computes the air exchange through the open doors from buoyancy and wind, and controls the bay heater (30 kW) and the airlock heater (12 kW).

## Power_and_Logging

Adds door, platform and heater power, compares the total with the 45 kW grid limit and writes the `log_*` signals to the simulation output.

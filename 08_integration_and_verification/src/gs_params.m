%% gs_params.m - all parameters of the Arctic VTOL ground-station model (struct P)
% The model runs this script automatically when it loads and before every simulation.
%
%   [SPEC]     given by the project requirements, the CAD model or the UAV data set
%   [ASSUMED]  engineering assumption: not measured, change it here if you know better
%
% Weather case: set the workspace variable wxCase first (default 'snow'):
%   'clear_day' 'clear_night' 'fog' 'snow' 'freezing_fog' 'blizzard'   (see gs_weather.m)
% Optional overrides: wxWindDir (deg, wind FROM, NED), wxRTK (0/1), wxHeated (0/1: heated
% beacon window and detector lens).
%
% Simulation frame: x along the rails (+ outward), y lateral, z up; x = 0 is the platform
% centre parked in the bay. CAD frame: Y along the rails, X lateral, Z up, platform at Y = 5:
%   (x, y, z) = (Y - 5, -X, Z)
clear P

%% Weather, air and wind
if ~exist('wxCase', 'var'), wxCase = 'snow'; end
P.wx = gs_weather(wxCase);
if exist('wxWindDir', 'var'), P.wx.wind_dir = wxWindDir; end
P.T_out    = P.wx.T;                         % outside air temperature, degC
P.U_wind   = P.wx.U;                         % mean wind at 6 m (20 ft), m/s
P.wind_dir = P.wx.wind_dir;                  % direction the wind comes FROM, deg (NED)
P.g        = 9.81;
P.cp_air   = 1005;                           % J/(kg K)
P.R_air    = 287.05;                         % J/(kg K)
P.p_atm    = 101325;                         % Pa
P.rho_out  = P.p_atm/(P.R_air*(P.T_out+273.15));   % kg/m3

%% Timing and grid
P.t_call      = 20;                          % the station is called, s
P.secure_time = 10;                          % [ASSUMED] tie-down / safing after touchdown, s
P.Ts          = 0.01;                        % control, weather and logging step, s
P.Ts_th       = 0.1;                         % thermal control step, s
P.grid_limit  = 45e3;                        % [SPEC] grid connection, W

%% Layout along the rails (CAD)
P.bl.y0   = 5.0;                             % CAD Y of the parked platform
P.al_dx   = 1.5;                             % airlock lengthened by this, so the inner door clears the platform
P.x_bay   = 0;
P.x_inner = 10.27 - P.bl.y0;                 % inner door plane
P.x_al    = 10.75;                           % platform stop in the airlock
P.x_outer = 17.27 + P.al_dx - P.bl.y0;       % outer door plane
P.x_land  = 21.5;                            % landing position

%% Heated bay
P.bay.W = 8.0; P.bay.D = 10.0; P.bay.H = 6.0;        % [SPEC] m
P.bay.V = P.bay.W*P.bay.D*P.bay.H;
P.bay.T_set = 10;                            % [SPEC] setpoint, degC
P.bay.T_min = 5;                             % [SPEC] minimum, degC (alarm)
P.bay.UA    = 40;                            % [ASSUMED] envelope loss, W/K
P.bay.Q_heat_max = 30e3;                     % [ASSUMED] heater capacity, W
P.bay.slab_C  = P.bay.W*P.bay.D*0.10*2300*880;       % [ASSUMED] active 10 cm of concrete floor, J/K
P.bay.slab_hA = P.bay.W*P.bay.D*7;                   % [ASSUMED] floor to air, W/K

%% Airlock
P.al.W = 8.0; P.al.D = 7.0 + P.al_dx; P.al.H = P.bay.H;
P.al.V = P.al.W*P.al.D*P.al.H;
P.al.T_set = 0;                              % [ASSUMED] frost protection, degC
P.al.UA    = 60;                             % [ASSUMED] envelope + closed outer door, W/K
P.al.Q_heat_max = 12e3;                      % [ASSUMED] heater capacity, W
P.al.slab_C  = P.al.W*P.al.D*0.10*2300*880;
P.al.slab_hA = P.al.W*P.al.D*7;

%% Doors: top-hinged, 0 -> 90 deg, two electric linear actuators each
P.door.W  = 0.85*P.bay.W;                    % [SPEC] clear width, m
P.door.H  = 4.5;                             % clear height when open, m
P.door.Cd = 0.6;                             % discharge coefficient, buoyancy exchange
P.door.Cw = 0.025;                           % single-sided wind ventilation coefficient (Warren)
P.door.G_leak = 15;                          % [ASSUMED] closed-door leakage, W/K
P.door.m   = 700;                            % [ASSUMED] insulated panel 7.12 x 4.575 x 0.61 m, kg
P.door.cb  = 0;                              % no counterbalance: the actuators carry the weight
P.door.com = [0 10.565 2.2925];              % centre of mass, inner door, CAD frame
P.door.I   = P.door.m/12*[0.61^2+4.575^2, 7.12^2+4.575^2, 7.12^2+0.61^2];
P.door.hinge = [0 10.32 4.55; 0 17.32+P.al_dx 4.55];   % [inner; outer], CAD frame
P.door.dy_outer = 7 + P.al_dx;               % outer door offset from the inner one
P.door.L0 = 2.0887;                          % actuator length, door closed, m
P.door.L1 = 1.0550;                          % actuator length, door open, m
P.door.q_open  = P.door.L1 - P.door.L0;      % actuator travel to open, m
P.door.lead    = 0.010;                      % [ASSUMED] screw lead, m/rev
P.door.H_hinge = 4.55; P.door.L_panel = 4.545;
% frozen seals: 23.4 m perimeter, 1 cm contact, 100 kPa ice adhesion; the threshold heaters
% leave the fraction seal_frac of it  [ASSUMED]
P.door.F_seal  = 23.4 * 0.01 * 100e3 * P.wx.seal_frac;

%% Platform
P.plat.L = 5.0; P.plat.Wd = 5.0;             % [SPEC] m
P.plat.h = 0.61;                             % deck top above the floor, m
P.plat.m = 2500;                             % [ASSUMED] deck + carriage, kg
P.plat.com = [0 5.0 0.30];                   % [ASSUMED] CAD frame, parked
P.plat.I   = P.plat.m/12*[5^2+0.77^2, 5^2+0.77^2, 5^2+5^2];
P.plat.cp  = 490;                            % steel, J/(kg K)
P.plat.v_max = 0.3;                          % [ASSUMED] m/s
P.plat.a_max = 0.1;                          % [ASSUMED] m/s2
P.plat.Crr_in  = 0.005;                      % [ASSUMED] rolling resistance, clean rail
P.plat.Crr_out = 0.02;                       % [ASSUMED] rolling resistance, snow / ice
P.plat.R_wheel = 0.20; P.plat.R_drum = 0.25; % m
P.plat.hA_in  = 8*70;                        % [ASSUMED] deck to still air, W/K
P.plat.hA_out = 25*70;                       % [ASSUMED] deck to wind, W/K

%% Electric drives: DC motor -> brake -> gearbox -> drum or screw
P.mot = struct('Ra',1.0, 'La',5e-3, 'Kv',1.2, 'J',4e-3, 'Vmax',230, 'I_max',15, 'sgn',-1);   % [ASSUMED] ~1 kW class
P.brk = struct('r_mean',0.06, 'bore',0.03, 'n_pads',2, 'mu_s',0.5, 'mu_k',0.4, 'p_spring',6e5);  % [ASSUMED] spring-applied
% drv(1): platform (rope and capstan)
P.drv(1).r = P.plat.R_drum;  P.drv(1).N = 120;  P.drv(1).eta = 0.95;
P.drv(1).v_max = P.plat.v_max;  P.drv(1).a_max = P.plat.a_max;
P.drv(1).Kp = 600;  P.drv(1).Ki = 1500;      % speed loop, V/(m/s), V/m
P.drv(1).tol = 0.003;  P.drv(1).v_stop = 0.02;
P.drv(1).m = P.plat.m;  P.drv(1).isDoor = 0;
P.drv(1).F_coulomb = P.plat.Crr_in * P.plat.m * P.g * P.wx.rail_k;
P.drv(1).F_brk = 1.2*P.drv(1).F_coulomb;     % breakaway
% drv(2:3): inner and outer door (one drive stands for the pair of actuators)
for k = 2:3
    P.drv(k).r = P.door.lead/(2*pi);  P.drv(k).N = 3;  P.drv(k).eta = 0.95;
    P.drv(k).v_max = 0.080;  P.drv(k).a_max = 0.05;
    P.drv(k).Kp = 800;  P.drv(k).Ki = 2000;
    P.drv(k).tol = 0.002;  P.drv(k).v_stop = 0.01;
    P.drv(k).m = P.door.m;  P.drv(k).isDoor = 1;
    P.drv(k).F_coulomb = 300;                % [ASSUMED] screw + seal friction, N
    P.drv(k).F_brk = 1.2*P.drv(k).F_coulomb + P.door.F_seal;
end

%% UAV mission and landing rules
P.uav.span = 3.4;                            % [SPEC] m
P.uav.m    = 35;                             % [SPEC] maximum take-off mass, kg
P.uav.cp   = 1000;                           % J/(kg K), composite + battery
P.uav.p0   = [P.x_land+50; 30; 40];          % [ASSUMED] loiter point, m
P.uav.tilt_max = 20*pi/180;
P.uav.h_hover = 15;                          % hover above the deck before the descent, m
P.uav.v_appr  = 5;                           % approach speed, m/s
P.uav.vz_fast = 1.0;  P.uav.vz_slow = 0.4;   % descent above / below 4 m, m/s
P.uav.gate_hold  = 0.25;                     % below 2 m: hold height if the lateral error is larger, m
P.uav.gate_abort = 0.60;                     % below 2 m: go around if larger, m
P.uav.h_dec   = 4;                           % decision height: below it a precise fix is required, m
P.uav.t_nofix = 4;                           % wait this long for a fix, then go around, s
P.uav.ga_max  = 3;                           % go-arounds before diverting
P.uav.h_wv    = 3;                           % below this the heading follows the wind, m
P.uav.h_level = 0.4;                         % touchdown levelling below this gear height, m
P.uav.lev_max = 3*pi/180;                    % roll / pitch limit while levelling

%% UAV airframe: 35 kg quadplane, 4 fixed lift rotors + pusher
A = struct();
A.CL0 = 0.30;  A.CLa = 5.3;  A.CLq = 6.0;             % [SPEC] CLa = 2 pi AR/(AR+2); CLq [ASSUMED]
A.CDmin = 0.04;  A.CL_CDmin = 0;  A.K = 1/(pi*0.8*10.5);   % [SPEC] e = 0.8, AR = 10.5
A.Cm0 = -0.05;  A.Cma = -0.6;  A.Cmq = -12;           % Cma, Cmq and the lateral set are [ASSUMED]
A.CYb = -0.30;  A.CYp = 0;      A.CYr = 0.15;
A.Clb = -0.05;  A.Clp = -0.45;  A.Clr = 0.10;
A.Cnb = 0.08;   A.Cnp = -0.03;  A.Cnr = -0.10;
A.alpha0 = (1.3 - 0.30)/5.3;                          % [SPEC] CLmax 1.3: stall at about 10.8 deg
A.M = 30;  A.CD90 = 1.2;                              % blend to a flat plate beyond stall
U = struct('aero', A);
U.b = P.uav.span;  U.S = 1.1;  U.AR = U.b^2/U.S;  U.c = U.S/U.b;    % [SPEC]
U.J = diag([9 9 17]);                                 % [SPEC] estimate, +-50 %, kg m2
U.CdA_y = 0.4;                                        % [ASSUMED] side drag area, m2
U.a = 0.85;  U.bb = 0.95;  U.zr = -0.10;              % [SPEC] rotor arms fore/aft, lateral, height, m
U.rx = [ U.a  U.a -U.a -U.a];                         % front-right, front-left, rear-left, rear-right
U.ry = [ U.bb -U.bb -U.bb U.bb];
U.spin = [1 -1 1 -1];
U.D_prop = 0.58;                                      % [SPEC] m
U.T_max  = 150;  U.T_idle = 0.15*U.T_max;             % [SPEC] per rotor, N; idle keeps attitude authority
U.kQ     = 0.04;                                      % [ASSUMED] rotor drag torque / thrust, m
U.Tp_max = 60;                                        % [SPEC] pusher thrust, N
U.tau_rot = 0.05;  U.tau_push = 0.15;                 % thrust response, s
U.D_rot = 1;                                          % rotational damping, N m s
U.Kp_att = [30 30 12];  U.Kd_att = [9 9 6];  U.M_max = [100 100 12];   % attitude loop
U.yaw_rate = 0.6;                                     % rad/s
U.Kph = 0.6;  U.Kvh = 1.5;  U.Kih = 0.15;             % horizontal position / velocity loop
U.tau_cmd = 0.03;  U.tau_wind = 5;                    % command smoothing, wind-direction estimate, s
U.psi0 = P.wind_dir*pi/180;                           % starts facing the wind
% landing gear (4 feet) and deck clamp [ASSUMED]
U.h_gear = 0.40;
U.feet = [0.6 0.6 -0.6 -0.6; 0.95 -0.95 -0.95 0.95; U.h_gear*[1 1 1 1]];   % body axes, NED
U.k_f = 1.5e4;  U.c_f = 600;  U.c_t = 2500;  U.mu = 0.6;
U.t_settle = 0.5;                                     % contact time before "landed", s
U.clamp_on = 1;  U.k_h = 2e4;  U.c_h = 2e3;
U.xme0 = [P.uav.p0(1) -P.uav.p0(2) -P.uav.p0(3)];     % start position, NED
% cold battery: the pack runs about 20 K above ambient and limits the rotor thrust [ASSUMED]
P.batt.T_cell = P.T_out + 20;
P.batt.f_pow  = interp1([-60 -40 -20 0 20], [0.55 0.70 0.85 0.95 1.0], min(max(P.batt.T_cell,-60),20));
U.T_cap = U.T_max * P.batt.f_pow^(2/3);
P.uav3 = U;                                           % the name used by the model
clear A U k

% effect of ice on the airframe [ASSUMED]
P.ice.kT = 1.0;                              % rotor thrust loss
P.ice.kQ = 2.0;                              % rotor drag torque rise
P.ice.kD = 0.4;                              % wing drag rise
P.ice.kL = 1.0;                              % wing lift loss (stall angle loss = 1.5 x)

%% Landing aids
% laser beacon on the deck, detector on the UAV [ASSUMED]
%   SNR = SNR_ref (r_ref/r)^2 tau_air tau_lens tau_window / background,  tau_air: Koschmieder
P.laser.cone = 30*pi/180;                    % detector half-angle
P.laser.range = 40;                          % acquisition range, m
P.laser.sigma = 0.02;  P.laser.bias = 0.01;  % offset noise and bias, m
P.laser.SNR_ref = 1000;  P.laser.r_ref = 10;
P.laser.SNR_min = 10;  P.laser.SNR_lose = 6; % lock / loss thresholds
P.laser.k_blur = 0.05;                       % forward-scatter blur, m per m of range
P.laser.t_acq  = 0.5;                        % re-acquisition time, s
P.laser.heated = 1;                          % heated beacon window and lens
if exist('wxHeated', 'var'), P.laser.heated = wxHeated; end
% standard GNSS [ASSUMED]
P.gnss.sigma = 0.5;  P.gnss.bias = [1.2; -0.8];      % m
% RTK GNSS, base station on the shelter [ASSUMED]
P.rtk.on = 1;  if exist('wxRTK', 'var'), P.rtk.on = wxRTK; end
P.rtk.sigma_fix = 0.025;                     % fixed solution, m
P.rtk.sigma_float = 0.30;  P.rtk.bias_float = 0.20;  % float solution, m
P.rtk.d_mp = 6;                              % multipath: float within this distance of a wall, m
P.rtk.p_loss = P.wx.rtk_loss;                % fix losses per s
P.rtk.t_refix = 20;                          % time to regain a fix, s

%% Shelter wake (after the Wilson / ASHRAE building-wake scaling) [ASSUMED]
% The box is the bay + airlock; the wider hangar drawn around it is scenery only.
P.wake.on = 1;
P.wake.x = [-0.25, 17.125 + P.al_dx] - P.bl.y0;  P.wake.y = [-4.25 4.25];  P.wake.H = 6.25;

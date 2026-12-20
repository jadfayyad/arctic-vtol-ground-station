function [R, Q_heat, diag] = fcn_thermal_ctrl(T, innerFrac, outerFrac, platX, uavLanded, P)
% Computes the variable thermal couplings for the Simscape network and the
% heater powers.
% T = [T_bay T_airlock T_platform T_uav] in degC
% R = [R_inner R_outer R_plat_bay R_plat_al R_plat_out R_uav_bay R_uav_al R_uav_out] K/W
% Q_heat = [Q_bay Q_airlock] W
% diag = [airflow_inner airflow_outer] m3/s
persistent Ib Ia
if isempty(Ib)
    Ib = P.bay.UA * (P.bay.T_set - P.T_out) + P.door.G_leak * (P.bay.T_set - P.al.T_set);
    Ia = P.al.UA * (P.al.T_set - P.T_out) + P.door.G_leak * (P.al.T_set - P.T_out) ...
         - P.door.G_leak * (P.bay.T_set - P.al.T_set);
end
Tb = T(1); Ta = T(2); To = P.T_out;

% ---- air exchange through the open doors --------------------------------
% buoyancy (stack) exchange through a vertical opening, plus single-sided wind
Wd = P.door.W;
hi = innerFrac * P.door.H;
ho = outerFrac * P.door.H;
Qi = stackFlow(Wd, hi, Tb, Ta, P);
Qo = hypot(stackFlow(Wd, ho, Ta, To, P), P.door.Cw * Wd * ho * P.U_wind);
Gi = rhoAir(0.5*(Tb+Ta), P) * P.cp_air * Qi + P.door.G_leak;
Go = rhoAir(0.5*(Ta+To), P) * P.cp_air * Qo + P.door.G_leak;

% ---- platform and UAV exchange with the zone they are in ----------------
w = zoneShare(platX, P);                       % [bay airlock outside]
hAz = [P.plat.hA_in P.plat.hA_in P.plat.hA_out];
Gp = w .* hAz;
if uavLanded > 0.5
    wu = w;
else
    wu = [0 0 1];                              % still flying outside
end
Gu = wu .* [50 50 120];

G = [Gi Go Gp Gu];
R = 1 ./ max(G(:), 1e-3);

% ---- heaters: PI thermostats with anti-windup ---------------------------
[Qb, Ib] = piCtrl(P.bay.T_set - Tb, Ib, 6000, 30, P.bay.Q_heat_max, P.Ts_th);
[Qa, Ia] = piCtrl(P.al.T_set - Ta, Ia, 3000, 15, P.al.Q_heat_max, P.Ts_th);
Q_heat = [Qb; Qa];
diag = [Qi; Qo];
end

function Q = stackFlow(W, h, T1, T2, P)
if h <= 0, Q = 0; return; end
Tm = 0.5 * (T1 + T2) + 273.15;
Q = P.door.Cd / 3 * W * h * sqrt(P.g * h * abs(T1 - T2) / Tm);
end

function r = rhoAir(TdegC, P)
r = P.p_atm / (P.R_air * (TdegC + 273.15));
end

function w = zoneShare(x, P)
a = x - P.plat.L/2; b = x + P.plat.L/2;
ov = @(lo, hi) max(0, min(b, hi) - max(a, lo));
w = [ov(-1e3, P.x_inner) ov(P.x_inner, P.x_outer) ov(P.x_outer, 1e3)] / P.plat.L;
end

function [Q, I] = piCtrl(e, I, Kp, Ki, Qmax, Ts)
Q = Kp * e + I;
if (Q < Qmax || e < 0) && (Q > 0 || e > 0)
    I = I + Ki * e * Ts;                       % integrate only when not saturated
end
Q = max(min(Kp * e + I, Qmax), 0);
end

function [V, brakeP, stopped, Fext] = fcn_drive_ctrl(target, x, v, idx, P)
% Position controller for one electric drive (1 = platform, 2/3 = doors).
% Trapezoidal speed profile -> motor voltage (back-EMF feed-forward + PI on speed).
% The spring brake is applied whenever the drive is parked.
% Fext = external force the 1-D network adds: door counterbalance, or extra
% resistance of the iced outdoor rail for the platform.
persistent braked I
if isempty(braked), braked = true(3,1); I = zeros(3,1); end
D = P.drv(idx);
Ts = P.Ts;
e = target - x;
if braked(idx) && abs(e) < D.tol
    V = 0; I(idx) = 0; release = 0;
else
    braked(idx) = false;
    vref = sign(e) * min(D.v_max, sqrt(2 * D.a_max * abs(e)));
    ev = vref - v;
    I(idx) = max(min(I(idx) + D.Ki * ev * Ts, P.mot.Vmax), -P.mot.Vmax);
    V = P.mot.Kv * vref * D.N / D.r + D.Kp * ev + I(idx);
    % drive current limit: keep |V - back-EMF| <= Ra * I_max
    emf = P.mot.Kv * v * D.N / D.r;
    V = max(min(V, emf + P.mot.Ra * P.mot.I_max), emf - P.mot.Ra * P.mot.I_max);
    V = max(min(V, P.mot.Vmax), -P.mot.Vmax);
    release = 1;
    if abs(e) < D.tol && abs(v) < D.v_stop
        braked(idx) = true; release = 0; V = 0; I(idx) = 0;
    end
end
V = P.mot.sgn * V;                % wiring polarity: + voltage must move the joint +
brakeP = P.brk.p_spring * (1 - release);
stopped = double(braked(idx));
if D.isDoor
    Fext = P.door.cb * P.door.m * P.g;                       % counterbalance, upward
else
    fOut = min(max((x + P.plat.L/2 - P.x_outer) / P.plat.L, 0), 1);
    Fext = -fOut * (P.plat.Crr_out - P.plat.Crr_in) * P.plat.m * P.g * tanh(v / 0.01);
end
end

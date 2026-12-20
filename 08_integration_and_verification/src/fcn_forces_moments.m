function [Fb, Mb, contact, diag] = fcn_forces_moments(Xe, Ve, DCM, pqr, eul, windNED, platX, platV, rot, clamp, wx, P)
% Weather effects: wx(1) = ice (thrust loss, drag rise, lift and stall-angle loss);
% the rotors are limited to P.uav3.T_cap by the cold battery. windNED includes the shelter wake.
% Forces and moments (body axes, NED) on the quadplane for the
% Aerospace Blockset 6DoF block:
%  - aerodynamics from P.uav3.aero (lift, drag, side force, roll/pitch/yaw
%    moments incl. rate damping), blended to a flat plate beyond stall so it stays valid
%    in hover with 10 m/s wind from any direction
%  - 4 fixed lift rotors + rotor drag torque (yaw), pusher thrust rot(5)
%  - gravity
%  - 4 landing-gear feet in contact with the deck / floor, plus the deck clamp
% diag = [wing lift (N, + up); total gear normal force (N); airspeed (m/s); alpha (deg)]
m = P.uav.m; g = P.g; U = P.uav3; A = U.aero;
ice = wx(1);
A.alpha0 = A.alpha0 * (1 - 1.5 * ice);
A.CDmin  = A.CDmin + P.ice.kD * ice;
kCL = 1 - P.ice.kL * ice;
if Xe(1) < P.x_outer
    windNED = [0; 0; 0];                       % inside the shelter
end
rho = P.rho_out;
vA = DCM * (Ve - windNED);                     % body-axis air velocity
u = vA(1); v = vA(2); w = vA(3);
Va = norm(vA); Vxz = sqrt(u^2 + w^2);
al = atan2(w, u);
if Va > 1e-3, be = asin(max(min(v / Va, 1), -1)); else, be = 0; end
S = U.S; b = U.b; c = U.c;
p = pqr(1); q = pqr(2); r = pqr(3);

% ---- longitudinal (uses the airspeed in the x-z plane) ----
e1 = exp(-A.M * (al - A.alpha0)); e2 = exp(A.M * (al + A.alpha0));
sig = (1 + e1 + e2) / ((1 + e1) * (1 + e2));   % 0 attached flow, 1 stalled / flat plate
CLlin = A.CL0 + A.CLa * al;
CL = kCL * ((1 - sig) * CLlin + sig * 2 * sign(al) * sin(al)^2 * cos(al));
CD = (1 - sig) * (A.CDmin + A.K * (CLlin - A.CL_CDmin)^2) + sig * (A.CDmin + A.CD90 * sin(al)^2);
qL = 0.5 * rho * Vxz^2;
L = qL * S * CL + 0.25 * rho * Vxz * S * c * A.CLq * q;
D = qL * S * CD;
Fx = -D * cos(al) + L * sin(al);
Fz = -D * sin(al) - L * cos(al);
My = qL * S * c * (A.Cm0 + A.Cma * 0.5 * sin(2 * al)) + 0.25 * rho * Vxz * S * c^2 * A.Cmq * q;
% ---- lateral ----
qA = 0.5 * rho * Va^2;
Fy = qA * S * A.CYb * be + 0.25 * rho * Va * S * b * (A.CYp * p + A.CYr * r) - 0.5 * rho * U.CdA_y * abs(v) * v;
Mx = qA * S * b * A.Clb * 0.5 * sin(2 * be) + 0.25 * rho * Va * S * b^2 * (A.Clp * p + A.Clr * r);
Mz = qA * S * b * A.Cnb * 0.5 * sin(2 * be) + 0.25 * rho * Va * S * b^2 * (A.Cnp * p + A.Cnr * r);
Fa = [Fx; Fy; Fz];
Ma = [Mx; My; Mz] - U.D_rot * pqr;

% ---- rotors: 4 fixed vertical lift rotors + pusher on the CG line ----
T = min(rot(1:4), U.T_cap) * (1 - P.ice.kT * ice); Tp = rot(5);
Fr = [Tp; 0; -sum(T)];
Mr = [-sum(U.ry(:) .* T(:)); sum(U.rx(:) .* T(:)); U.kQ * (1 + P.ice.kQ * ice) * sum(U.spin(:) .* T(:))];

Fg = DCM * [0; 0; m * g];

% ---- landing gear feet and deck clamp ----
contact = 0; Fc = zeros(3,1); Mc = zeros(3,1); FnSum = 0;
clamped = clamp(1) > 0.5;
for j = 1:4
    rf = U.feet(:, j);
    pf = Xe + DCM' * rf;                            % foot position (NED)
    vf = Ve + DCM' * cross(pqr, rf);
    onD = abs(pf(1) - platX) <= P.plat.L/2 && abs(pf(2)) <= P.plat.Wd/2;
    zs = -P.plat.h * double(onD);
    pen = pf(3) - zs;
    held = clamped && onD;
    if pen > 0 || held
        if pen > 0, contact = 1; end
        Fn = U.k_f * pen + U.c_f * vf(3);
        if ~held, Fn = max(Fn, 0); end              % clamp: also pulls down
        vs = [platV * double(onD); 0];
        Ft = -U.c_t * (vf(1:2) - vs);
        nt = norm(Ft);
        if ~held && nt > U.mu * abs(Fn) && nt > 0, Ft = Ft * U.mu * abs(Fn) / nt; end
        Fw = [Ft; -Fn];                             % on the aircraft, NED
        FbJ = DCM * Fw;
        Fc = Fc + FbJ; Mc = Mc + cross(rf, FbJ);
        FnSum = FnSum + Fn;
    end
end
if clamped                                          % clamp also holds the position on the deck
    eX = [Xe(1) - platX - clamp(2); Xe(2) - clamp(3)];
    eV = [Ve(1) - platV; Ve(2)];
    Fh = -U.k_h * eX - U.c_h * eV;
    Fc = Fc + DCM * [Fh; 0];
end

Fb = Fr + Fa + Fg + Fc;
Mb = Mr + Ma + Mc;
diag = [L; FnSum; Va; al * 180 / pi];
end

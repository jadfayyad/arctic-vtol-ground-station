function [rot, clamp, y] = fcn_flight_controller(Xe, Ve, eul, pqr, windNED, platX, approachEn, landClear, contact, wx, P)
% Landing aids, guidance and flight control of the quadplane. Landing aids:
%  - laser beacon: SNR from range, visibility (incl. the blowing-snow layer and the snow the
%    rotors raise), frost on the detector lens, snow on the beacon window, sun glare; lock with
%    hysteresis and re-acquisition time; snowflake dropouts; forward-scatter blur adds noise
%  - RTK GNSS as the second aid: fixed / float (multipath near the shelter) / lost
%  - below the decision height a precise fix (laser or RTK fixed) is required: hold, then go
%    around; after P.uav.ga_max go-arounds divert to the loiter point (mode 6)
% y(27:32) = [aid in use (0 GNSS, 1 RTK float, 2 RTK fixed, 3 laser); laser SNR; ice; wake D; wake downdraft; diverted]
% Flight controller (hover / lift-rotor mode): the force/moment demand is
% allocated to the 4 fixed lift rotors (yaw by rotor torque) and the pusher
% (fore-aft force). After touchdown the deck clamp is engaged.
% rot   = [T1 T2 T3 T4 Tpush 0]  (N; rotors 1 FR, 2 FL, 3 RL, 4 RR)
% clamp = [on; x anchor rel. to platform (NED); y anchor (NED)]
% y     = [pos(3) vel(3) pitch roll thrust mode landed laserValid estErr(2) tdErr(2) tdVz goArounds offDeck yaw rot(6)]
persistent mode landed pEst gnss gT ivh ivz Tr dl tdErr tdVz nGA offDeck psiC wF tC anc clampOn thF phF
persistent lk tAcq drop rtkFix rtkT rtkM tNoFix div tdSet
if isempty(lk)
    lk = 0; tAcq = 0; drop = 0; rtkFix = 1; rtkT = 0; rtkM = P.uav.p0(1:2); tNoFix = 0; div = 0; tdSet = 0;
end
if isempty(mode)
    mode = 0; landed = 0; pEst = P.uav.p0(1:2); gnss = pEst; gT = 0;
    ivh = [0; 0]; ivz = 0; Tr = P.uav.m * P.g / 4 * ones(4,1); dl = [0; 0];
    tdErr = [0; 0]; tdVz = 0; nGA = 0; offDeck = 0; psiC = P.uav3.psi0; wF = [0; 0]; tC = 0; anc = [0; 0]; clampOn = 0; thF = 0; phF = 0;
end
U = P.uav3;
U.T_max = min(U.T_max, U.T_cap);                   % the autopilot plans with the cold-battery thrust limit
Ts = P.Ts; m = P.uav.m; g = P.g; deck = P.plat.h + U.h_gear;   % CG height when standing on the deck
pos = [Xe(1); -Xe(2); -Xe(3)]; vel = [Ve(1); -Ve(2); -Ve(3)];
phi = eul(1); th = eul(2); psi = eul(3);
plat = [platX; 0];
rel = pos(1:2) - plat;
onDeck = all(abs(rel) <= [P.plat.L; P.plat.Wd] / 2);
h = pos(3) - deck;                                 % gear height above the deck
if pos(1) < P.x_outer, windNED = [0; 0; 0]; end
wF = wF + Ts / U.tau_wind * (windNED(1:2) - wF);
laserValid = 0;

% ---- sensors ----
W = P.wx;
% RTK GNSS quality: 2 fixed, 1 float (multipath near the shelter), 0 none (inside / off)
rtkQ = 0;
if P.rtk.on > 0.5 && pos(1) > P.x_outer
    if rtkFix > 0.5
        if rand < P.rtk.p_loss * Ts, rtkFix = 0; rtkT = P.rtk.t_refix; end
    else
        rtkT = rtkT - Ts; if rtkT <= 0, rtkFix = 1; end
    end
    dxw = max([P.wake.x(1) - pos(1), 0, pos(1) - P.wake.x(2)]);
    dyw = max(abs(pos(2)) - P.wake.y(2), 0);
    mp = hypot(dxw, dyw) < P.rtk.d_mp && pos(3) < P.wake.H + 2;
    rtkQ = 1 + double(rtkFix > 0.5 && ~mp);
end
gT = gT + Ts;
if gT >= 0.1 - 1e-9
    gT = 0; gnss = pos(1:2) + P.gnss.bias + P.gnss.sigma * randn(2,1);
    if rtkQ == 2
        rtkM = pos(1:2) + P.rtk.sigma_fix * randn(2,1);
    else
        rtkM = pos(1:2) + P.rtk.bias_float * [0.7; -0.7] + P.rtk.sigma_float * randn(2,1);
    end
end
% laser beacon signal
hDet = max(h, 0) + 0.3;
r = sqrt(hDet^2 + rel(1)^2 + rel(2)^2);
Llow = min(hDet, W.h_bs) * r / hDet;
tauAir = exp(-(3.912 / W.vis_low * Llow + 3.912 / W.vis * (r - Llow)));
tauRW = exp(-0.4 * W.loose * exp(-max(h, 0) / 1.5) * min(hDet, 2));    % snow raised by the rotors
tau = tauAir * tauRW * (1 - wx(2)) * (1 - wx(3));
SNR = P.laser.SNR_ref * (P.laser.r_ref / r)^2 * tau / (1 + 4 * W.sun * (1 - W.night));
inCone = h < P.laser.range && atan2(norm(rel), hDet) < P.laser.cone;
if drop > 0
    drop = drop - Ts;
elseif rand < W.drop_rate * Ts
    drop = -W.drop_len * log(max(rand, 1e-6));
end
thr = P.laser.SNR_min; if lk > 0.5, thr = P.laser.SNR_lose; end
if inCone && drop <= 0 && SNR >= thr
    tAcq = tAcq + Ts;
    if tAcq >= P.laser.t_acq, lk = 1; end
else
    tAcq = 0; lk = 0;
end
laserValid = lk;
if lk > 0.5
    sL = P.laser.sigma * max(1, sqrt(100 / max(SNR, 1))) + P.laser.k_blur * (1 - tau) * r;
    meas = plat + rel + P.laser.bias + sL * randn(2,1); k = Ts / 0.15; src = 3;
elseif rtkQ == 2
    meas = rtkM; k = Ts / 0.3; src = 2;
elseif rtkQ == 1
    meas = rtkM; k = Ts / 1.0; src = 1;
else
    meas = gnss; k = Ts / 1.0; src = 0;
end
vEst = vel + 0.05 * randn(3,1);
hEst = h + 0.03 * randn;
pEst = pEst + vEst(1:2) * Ts + k * (meas - pEst);

% ---- touchdown / landed ----
if contact > 0.5 && mode < 5
    if onDeck && mode >= 3
        if tC == 0 && tdSet == 0, tdErr = rel; tdVz = vel(3); tdSet = 1; end   % first contact only
        tC = tC + Ts;
        if tC >= 0.1 && clampOn == 0               % gear switch -> deck latch closes
            clampOn = 1; anc = [Xe(1) - platX; Xe(2)];   % anchor (NED, relative to the deck)
        end
        if tC >= U.t_settle, landed = 1; mode = 5; end
    elseif ~onDeck
        offDeck = 1;
    end
else
    if mode < 5, tC = 0; end
end

Tc_i = zeros(4,1); dC = [0; 0];
if ~landed
    land = [P.x_land; 0];
    switch mode
        case 0
            tgt = P.uav.p0(1:2); hT = P.uav.p0(3) - deck; vMax = 2;
            if approachEn > 0.5, mode = 1; end
        case 1
            tgt = land; hT = P.uav.h_hover; vMax = P.uav.v_appr;
            if norm(land - pEst) < 1.0 && abs(hEst - hT) < 1.0, mode = 2; end
        case 2
            tgt = land; hT = P.uav.h_hover; vMax = 1;
            if landClear > 0.5, mode = 3; end
        case 3
            tgt = plat; hT = -1; vMax = 1;
        case 6                                         % divert: back to the loiter point
            tgt = P.uav.p0(1:2); hT = P.uav.p0(3) - deck; vMax = 3; div = 1;
        otherwise
            tgt = plat; hT = 4; vMax = 1;
            if nGA >= P.uav.ga_max
                mode = 6; div = 1;
            elseif hEst >= 3.9 && norm(plat - pEst) < P.uav.gate_hold
                mode = 3;
            end
    end
    eH = tgt - pEst;
    vC = U.Kph * eH; nv = norm(vC); if nv > vMax, vC = vC * vMax / nv; end
    vzC = 0;
    if mode == 3
        vzC = -P.uav.vz_fast; if hEst < 4, vzC = -P.uav.vz_slow; end
        if hEst < P.uav.h_dec && src < 2                % no precise fix below the decision height: hold
            vzC = 0; tNoFix = tNoFix + Ts;
            if tNoFix > P.uav.t_nofix, mode = 4; nGA = nGA + 1; tNoFix = 0; end
        else
            tNoFix = 0;
        end
        if hEst < 2 && mode == 3
            if norm(eH) > P.uav.gate_abort
                mode = 4; nGA = nGA + 1;
            elseif norm(eH) > P.uav.gate_hold
                vzC = 0;
            end
        end
        if mode == 4, vzC = 1; end
    else
        vzC = max(min(0.8 * (hT - hEst), 2), -1.5);
    end
    aMax = g * tan(P.uav.tilt_max);
    ivh = max(min(ivh + U.Kih * (vC - vEst(1:2)) * Ts, aMax), -aMax);
    aC = U.Kvh * (vC - vEst(1:2)) + ivh;
    na = norm(aC); if na > aMax, aC = aC * aMax / na; end
    ivz = max(min(ivz + 0.8 * (vzC - vEst(3)) * Ts, 10), -10);    % wider: wing lift in wind
    azC = 3.0 * (vzC - vEst(3)) + ivz;

    % ---- total-force allocation: rotors + wing ----
    % required force (NED) = m*a_cmd - m*g; choose the roll/pitch where rotor thrust along
    % the rotor axis plus the wing's aerodynamic force (air-data probe: measured airflow)
    % best gives it. In strong wind this pitches nose-down to dump excess wing lift.
    Freq = m * [aC(1); -aC(2); -azC] + [0; 0; -m * g];
    vAirN = [Ve(1); Ve(2); Ve(3)] - windNED;
    best = 1e12; thC = th; phiC = phi;
    for i = 0:40
        thk = -0.45 + 0.0175 * i;
        for j = 0:20
            phk = -0.45 + 0.045 * j;
            C = dcmZYX(phk, thk, psi);
            Fa = C' * aeroBody(C * vAirN, P);
            dT = -C(3,:)';                           % rotor thrust direction (NED)
            R = Freq - Fa;
            Tk = min(max(dot(R, dT), 0), 4 * U.T_max);
            xb = C(1,:)'; rx = dot(R - Tk * dT, xb);           % fore-aft part: the pusher can supply it (forward only)
            rx = min(max(rx, 0), U.Tp_max);
            e = norm(R - Tk * dT - rx * xb) + 15 * (abs(thk) + abs(phk));
            if e < best, best = e; thC = thk; phiC = phk; end
        end
    end
    th0 = thC; ph0 = phiC;                                % fine pass around the best grid point
    for i = -5:5
        thk = th0 + 0.0175 / 5 * i;
        for j = -5:5
            phk = ph0 + 0.045 / 5 * j;
            C = dcmZYX(phk, thk, psi);
            Fa = C' * aeroBody(C * vAirN, P);
            dT = -C(3,:)'; R = Freq - Fa;
            Tk = min(max(dot(R, dT), 0), 4 * U.T_max);
            xb = C(1,:)'; rx = dot(R - Tk * dT, xb);
            rx = min(max(rx, 0), U.Tp_max);
            e = norm(R - Tk * dT - rx * xb) + 15 * (abs(thk) + abs(phk));
            if e < best, best = e; thC = thk; phiC = phk; end
        end
    end
    thF = thF + Ts / U.tau_cmd * (thC - thF); phF = phF + Ts / U.tau_cmd * (phiC - phF);
    thC = thF; phiC = phF;
    if mode == 3 && hEst < P.uav.h_level                % touchdown levelling: all feet together, accept some drift
        thC = max(min(thC, P.uav.lev_max), -P.uav.lev_max);
        phiC = max(min(phiC, P.uav.lev_max), -P.uav.lev_max);
    end
    % thrust: required force minus the wing force at the CURRENT attitude, along the current rotor axis
    C0 = dcmZYX(phi, th, psi);
    R0 = Freq - C0' * aeroBody(C0 * vAirN, P);
    Tc = min(max(dot(R0, -C0(3,:)'), 0), 4 * U.T_max);
    wv = mode == 3 && hEst < P.uav.h_wv;
    if wv
        psiC = psi;                                   % weathervane: let the nose follow the wind, keep the rotor
                                                      % differential for roll/pitch (yaw keeps only rate damping)
    elseif h > 1.0 && norm(wF) > 2
        psiT = atan2(-wF(2), -wF(1));
        dpsi = atan2(sin(psiT - psiC), cos(psiT - psiC));
        psiC = psiC + max(min(dpsi, U.yaw_rate * Ts), -U.yaw_rate * Ts);
    end
    eA = [phiC - phi; thC - th; atan2(sin(psiC - psi), cos(psiC - psi))];
    % attitude PD + feed-forward of the wing's static aerodynamic moments (from the air data)
    C0m = dcmZYX(phi, th, psi);
    mFF = aeroMoment(C0m * vAirN, P);
    if wv, mFF(3) = 0; end                            % weathervane: do not fight the weathercock moment
    Mc = diag(U.J) .* (U.Kp_att(:) .* eA - U.Kd_att(:) .* pqr) - mFF;
    Mc = max(min(Mc, U.M_max(:)), -U.M_max(:));

    % ---- allocation: total thrust, roll and pitch on the 4 rotors ----
    % roll  Mx = -sum(y_i T_i), pitch My = sum(x_i T_i), yaw Mz = kQ*sum(spin_i T_i)
    dM = -Mc(1) ./ (4 * U.ry(:)) + Mc(2) ./ (4 * U.rx(:));
    sp = max(dM) - min(dM);                                   % differential needed for the moments
    if sp > U.T_max - U.T_idle, dM = dM * (U.T_max - U.T_idle) / sp; end
    col = min(max(Tc/4, U.T_idle - min(dM)), U.T_max - max(dM));   % attitude has priority over collective
    Tc_i = col + dM;
    % ---- yaw: rotor drag torque, in the headroom left after roll/pitch (sum of dY is zero) ----
    dY = Mc(3) * U.spin(:) / (4 * U.kQ);
    s = 1;
    for i = 1:4
        if dY(i) > 0, s = min(s, (U.T_max - Tc_i(i)) / dY(i));
        elseif dY(i) < 0, s = min(s, (Tc_i(i) - U.T_idle) / -dY(i)); end
    end
    Tc_i = Tc_i + max(s, 0) * dY;
    % ---- pusher: fore-aft force still needed at the current attitude ----
    dC = [min(max(dot(R0, C0(1,:)'), 0), U.Tp_max); 0];
end
% ---- rotor and pusher dynamics ----
Tr = Tr + Ts / U.tau_rot  * (Tc_i - Tr);
dl = dl + Ts / U.tau_push * (dC - dl);
rot = [Tr; dl];
clamp = [double(clampOn > 0 && U.clamp_on > 0); anc];
y = [pos; vel; -th; -phi; sum(Tr); mode; landed; laserValid; pEst - plat; tdErr; tdVz; nGA; offDeck; psi; rot; ...
     src; min(SNR, 1e4); wx(1); wx(4); wx(5); div];
end

function C = dcmZYX(ph, th, ps)
% NED -> body direction cosine matrix (yaw-pitch-roll)
cf = cos(ph); sf = sin(ph); ct = cos(th); st = sin(th); cp = cos(ps); sp = sin(ps);
C = [ct*cp, ct*sp, -st;
     sf*st*cp - cf*sp, sf*st*sp + cf*cp, sf*ct;
     cf*st*cp + sf*sp, cf*st*sp - sf*cp, cf*ct];
end

function F = aeroBody(vA, P)
% quasi-steady aerodynamic force in body axes (same model as fcn_uav3_forces, no rate terms)
A = P.uav3.aero; U = P.uav3; rho = P.rho_out;
u = vA(1); v = vA(2); w = vA(3);
Va = norm(vA); al = atan2(w, u);
if Va > 1e-3, be = asin(max(min(v / Va, 1), -1)); else, be = 0; end
e1 = exp(-A.M * (al - A.alpha0)); e2 = exp(A.M * (al + A.alpha0));
sig = (1 + e1 + e2) / ((1 + e1) * (1 + e2));
CLlin = A.CL0 + A.CLa * al;
CL = (1 - sig) * CLlin + sig * 2 * sign(al) * sin(al)^2 * cos(al);
CD = (1 - sig) * (A.CDmin + A.K * (CLlin - A.CL_CDmin)^2) + sig * (A.CDmin + A.CD90 * sin(al)^2);
qL = 0.5 * rho * (u^2 + w^2);
L = qL * U.S * CL; D = qL * U.S * CD;
Fy = 0.5 * rho * Va^2 * U.S * A.CYb * be - 0.5 * rho * U.CdA_y * abs(v) * v;
F = [-D * cos(al) + L * sin(al); Fy; -D * sin(al) - L * cos(al)];
end

function M = aeroMoment(vA, P)
% static aerodynamic moments in body axes (Cm0 + Cma*alpha, Clb*beta, Cnb*beta), no rate damping
A = P.uav3.aero; U = P.uav3; rho = P.rho_out;
u = vA(1); v = vA(2); w = vA(3);
Va = norm(vA); al = atan2(w, u);
if Va > 1e-3, be = asin(max(min(v / Va, 1), -1)); else, be = 0; end
qL = 0.5 * rho * (u^2 + w^2); qA = 0.5 * rho * Va^2;
M = [qA * U.S * U.b * A.Clb * 0.5 * sin(2 * be);
     qL * U.S * U.c * (A.Cm0 + A.Cma * 0.5 * sin(2 * al));
     qA * U.S * U.b * A.Cnb * 0.5 * sin(2 * be)];
end

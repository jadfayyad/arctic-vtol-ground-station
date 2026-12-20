function r = landing_harness(Tend, opts)
% Fast stand-alone test of the UAV (fcn_weather + fcn_flight_controller + fcn_forces_moments) without the station.
% Rigid-body 6-DOF in NED, 1 ms Euler integration, steady wind + simple gusts + shelter wake.
% opts.wx: weather case (gs_weather); windDir, rtk, heated: overrides; gust: [] = the case's value
arguments
    Tend = 120
    opts.wx = 'snow'
    opts.windDir = []
    opts.rtk = []
    opts.heated = []
    opts.approachAt = 5
    opts.landClearAt = 45
    opts.platX = []
    opts.gust = []
    opts.seed = 1
    opts.set = struct()
end
here = fileparts(mfilename('fullpath'));
P = []; wxCase = opts.wx; %#ok<NASGU>
if ~isempty(opts.windDir), wxWindDir = opts.windDir; end %#ok<NASGU>
if ~isempty(opts.rtk), wxRTK = opts.rtk; end %#ok<NASGU>
if ~isempty(opts.heated), wxHeated = opts.heated; end %#ok<NASGU>
evalc('run(fullfile(here,''gs_params.m''))');
f = fieldnames(opts.set); for i = 1:numel(f)
    if isfield(P.uav, f{i}), P.uav.(f{i}) = opts.set.(f{i}); else, P.uav3.(f{i}) = opts.set.(f{i}); end
end
r.P = P;
if isempty(opts.platX), opts.platX = P.x_land; end
if isempty(opts.gust), opts.gust = P.wx.gust; end
rng(opts.seed); clear fcn_flight_controller fcn_forces_moments fcn_weather
dt = 1e-3; nC = round(P.Ts/dt); N = round(Tend/dt);
U = P.uav3; m = P.uav.m; J = U.J;
Xe = U.xme0(:); Ve = zeros(3,1); eul = [0; 0; U.psi0]; w = zeros(3,1);
wd = P.wind_dir*pi/180; W0 = -P.U_wind*[cos(wd); sin(wd); 0];
gs = zeros(3,1); contactD = 0; rot = [m*P.g/4*ones(4,1); 0; 0]; clamp = [0;0;0];
wind = W0; wx = [P.wx.ice0; 0; 0; 0; 0; 0];
r.t = zeros(N/nC,1); r.y = zeros(N/nC,32); r.d = zeros(N/nC,4); k = 0;
for n = 0:N-1
    t = n*dt;
    gs = gs + dt/1.0*(-gs) + opts.gust*sqrt(2*dt/1.0)*randn(3,1).*[1;1;0.5];
    C = dcm(eul);
    if mod(n, nC) == 0
        [wind, wx] = fcn_weather(Xe, W0 + gs, opts.platX, P);
        [rot, clamp, y] = fcn_flight_controller(Xe, Ve, eul, w, wind, opts.platX, double(t >= opts.approachAt), ...
            double(t >= opts.landClearAt), contactD, wx, P);
        k = k + 1; r.t(k) = t; r.y(k,:) = y';
    end
    [Fb, Mb, contact, dg] = fcn_forces_moments(Xe, Ve, C, w, eul, wind, opts.platX, 0, rot, clamp, wx, P);
    if mod(n, nC) == 0, r.d(k,:) = dg'; contactD = contact; end
    Ve = Ve + dt * (C' * Fb) / m;
    Xe = Xe + dt * Ve;
    w  = w + dt * (J \ (Mb - cross(w, J*w)));
    ph = eul(1); th = eul(2);
    E = [1 sin(ph)*tan(th) cos(ph)*tan(th); 0 cos(ph) -sin(ph); 0 sin(ph)/cos(th) cos(ph)/cos(th)];
    eul = eul + dt * E * w;
end
end

function C = dcm(e)
cf = cos(e(1)); sf = sin(e(1)); ct = cos(e(2)); st = sin(e(2)); cp = cos(e(3)); sp = sin(e(3));
C = [ct*cp, ct*sp, -st; sf*st*cp - cf*sp, sf*st*sp + cf*cp, sf*ct; cf*st*cp + sf*sp, cf*st*sp - sf*cp, cf*ct];
end

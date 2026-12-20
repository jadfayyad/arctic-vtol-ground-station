function [windEff, wx] = fcn_weather(Xe, windNED, platX, P)
% Weather / environment block, discrete at P.Ts.
% windEff = free-stream wind (Dryden + shear, or the harness gusts) plus the shelter wake:
%   - leeward: velocity deficit and reverse flow in the cavity, a downdraft around the
%     reattachment point (~R behind the lee face), and extra turbulence
%   - windward: slow-down and upwash in front of the face
%   R = Bs^(2/3) BL^(1/3) (Wilson): Bs/BL = smaller/larger of the height and the cross-wind width
% wx = [ice; lens frost; beacon snow cover; wake strength D; wake downdraft (m/s, + down); 0]
% ice and frost build up while the UAV is outside; snow covers the beacon while the deck is outside.
persistent ice frost snowCov turb
if isempty(ice)
    ice = P.wx.ice0; frost = 0; snowCov = 0; turb = [0; 0; 0];
end
W = P.wx; Ts = P.Ts;
outside = Xe(1) > P.x_outer;
if outside
    ice = ice + Ts * W.ice_rate * (1 - ice);
    if P.laser.heated < 0.5, frost = frost + Ts * W.frost * (1 - frost); end
end
deckOut = platX - P.plat.L/2 > P.x_outer;
if deckOut && P.laser.heated < 0.5, snowCov = snowCov + Ts * W.snow * (1 - snowCov); end

% ---- shelter wake ----
D = 0; wDown = 0; dW = [0; 0; 0];
U = P.U_wind;
if P.wake.on > 0.5 && U > 0.5
    wd = P.wind_dir * pi / 180;
    d = -[cos(wd); sin(wd)];                       % direction the air moves (NED, horizontal)
    n = [-d(2); d(1)];
    c = [mean(P.wake.x); 0];                       % box centre (symmetric in y)
    Lx = diff(P.wake.x); Ly = diff(P.wake.y); H = P.wake.H;
    eD = abs(d(1)) * Lx/2 + abs(d(2)) * Ly/2;      % half-depth along the flow
    eW = abs(n(1)) * Lx/2 + abs(n(2)) * Ly/2;      % half-width across the flow
    Bs = min(H, 2*eW); BL = max(H, 2*eW); R = Bs^(2/3) * BL^(1/3);
    p = Xe(1:2) - c; z = -Xe(3);
    sP = dot(p, d); l = dot(p, n);
    fL = exp(-(max(abs(l) - eW, 0) / (0.5*R))^2);
    fZ = exp(-(max(z - H, 0) / (0.5*R))^2);
    s = sP - eD;                                   % distance behind the lee face
    if s > 0
        D = fL * fZ * exp(-s / (3*R));
        wDown = 0.30 * U * D * exp(-((s - R) / R)^2);
        dW = [-1.1 * U * D * d; wDown];
        sig = 0.35 * U * D; tau = max(R / U, 0.2);
        turb = turb + Ts / tau * (-turb) + sig * sqrt(2 * Ts / tau) * randn(3,1) .* [1; 1; 0.7];
    else
        a = -(sP + eD);                            % distance in front of the windward face
        Du = fL * fZ * exp(-max(a, 0) / (0.7*H)) * double(a > 0);
        dW = [-0.5 * U * Du * d; -0.25 * U * Du * double(z < H)];
        turb = turb + Ts / 1.0 * (-turb);
    end
end
windEff = windNED + dW + turb;
wx = [ice; frost; snowCov; D; wDown; 0];
end

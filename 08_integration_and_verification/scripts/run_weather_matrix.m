%% run_weather_matrix.m - UAV landing in ten weather cases with the fast harness (no station)
% Uses src/landing_harness.m: the same weather, flight-controller and force code as the Simulink
% model, with simple gusts instead of Dryden turbulence. Set caseIdx to run only some cases.
% Writes results/weather_matrix_run.txt and .mat after every case (weather_matrix.txt is the
% reference run).
root = fileparts(fileparts(mfilename('fullpath'))); addpath(fullfile(root,'src'));
txtFile = fullfile(root,'results','weather_matrix_run.txt'); matFile = fullfile(root,'results','weather_matrix_run.mat');
cases = { ...  % name            wind from (deg)  RTK  heated optics
    'clear_day',     45, 1, 1;
    'clear_night',   45, 1, 1;
    'fog',           45, 1, 1;
    'snow',          45, 1, 1;
    'freezing_fog',  45, 1, 1;
    'blizzard',      45, 1, 1;
    'snow',         180, 1, 1;   % landing in the lee of the shelter
    'blizzard',     180, 1, 1;
    'snow',          45, 1, 0;   % optics NOT heated
    'blizzard',      45, 0, 1};  % no RTK: laser only
if ~exist('caseIdx', 'var'), caseIdx = 1:size(cases,1); end
fid = fopen(txtFile, 'a');
fprintf(fid, '\n==== %s ====\n%-13s %4s %3s %3s | %6s %6s %6s %5s %3s %3s | %5s %5s %5s %5s | %6s %6s | %5s %5s %5s %5s\n', ...
    datestr(now), 'case', 'wind', 'RTK', 'htd', 'landed', 't_land', 'err_m', 'sink', 'GA', 'div', ...
    'laser', 'RTKfx', 'float', 'GNSS', 'lockH', 'SNRmin', 'ice', 'wakeD', 'wDown', 'sat%');
fprintf(fid, '%-13s %s | rollTD_deg gearPeak_g\n', '', repmat(' ',1,120));
fclose(fid);
if isfile(matFile), load(matFile, 'R'); else, R = struct([]); end
for c = caseIdx
    [nm, wdir, rtk, htd] = cases{c,:};
    r = landing_harness(130, 'wx', nm, 'windDir', wdir, 'rtk', rtk, 'heated', htd);
    y = r.y; t = r.t; P = r.P;
    hd = y(:,3) - P.plat.h - P.uav3.h_gear;                  % gear height above the deck
    i3 = y(:,10) == 3; iF = i3 & hd < 10;                     % final descent below 10 m
    iL = find(y(:,11) > 0.5, 1);
    iLk = find(i3 & y(:,27) == 3, 1);
    lockH = NaN; if ~isempty(iLk), lockH = hd(iLk); end
    iLow = i3 & hd < P.uav.h_dec;
    snrMin = NaN; if any(iLow), snrMin = min(y(iLow,28)); end
    iH = (y(:,10) >= 2) & y(:,11) < 0.5;
    sat = 100*mean(any(y(iH,21:24) < P.uav3.T_idle + 0.5 | y(iH,21:24) > P.uav3.T_cap - 0.5, 2));
    pc = @(v) 100*mean(y(iF,27) == v);
    s = struct('name', nm, 'wind', wdir, 'rtk', rtk, 'heated', htd, 'landed', y(end,11), ...
        't_land', t(max([iL 1])) * (~isempty(iL)), 'err', norm(y(end,15:16)), 'sink', y(end,17), ...
        'GA', y(end,18), 'div', y(end,32), 'offDeck', y(end,19), ...
        'aid', [pc(3) pc(2) pc(1) pc(0)], 'lockH', lockH, 'snrMin', snrMin, 'ice', y(end,29), ...
        'wakeD', max(y(iH,30)), 'wDown', max(y(iH,31)), 'sat', sat, 'T_cap', P.uav3.T_cap);
    iT = find(r.d(:,2) > 1, 1);                               % first gear contact
    s.rollTD = NaN; s.gPk = NaN;
    if ~isempty(iT)
        s.rollTD = abs(y(iT,8))*180/pi;
        s.gPk = max(r.d(iT:min(iT+100,end),2)) / (P.uav.m*P.g);  % peak gear load in the first second, g
    end
    s.t = t; s.y = y; s.d = r.d;
    if isempty(R), R = s; else, R(c) = s; end
    save(matFile, 'R', 'cases');
    fid = fopen(txtFile, 'a');
    fprintf(fid, '%-13s %4d %3d %3d | %6d %6.1f %6.3f %5.2f %3d %3d | %5.0f %5.0f %5.0f %5.0f | %6.1f %6.0f | %5.2f %5.2f %5.2f %5.1f | %5.1f %5.2f\n', ...
        nm, wdir, rtk, htd, s.landed, s.t_land, s.err, s.sink, s.GA, s.div, s.aid, s.lockH, s.snrMin, ...
        s.ice, s.wakeD, s.wDown, s.sat, s.rollTD, s.gPk);
    fclose(fid);
end
type(txtFile);

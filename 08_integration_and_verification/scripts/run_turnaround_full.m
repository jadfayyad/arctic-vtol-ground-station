%% run_turnaround_full.m - full turnaround (landing -> launch) built on the Simulink recovery
% Risk R12 / SR-01 (<= 60 min) / H-16 (<= 30 min).
%
% Station motion (doors, platform, landing, securing) comes from the Simulink v4 run
% (results_v4_<case>.mat, phase log out.log_mission column 6). The service steps inside the
% bay are not in the Simulink model yet, so they are drawn here as triangular distributions
% (min, most likely, max) in a Monte Carlo of N turnarounds. Every service time is [ASSUMED]
% from the design requirements and must be labelled as such on the slide.
%
% Release reuses the sim's own phase durations in the same order as the recovery start:
% inner door opens, platform bay -> airlock, inner door closes, outer door opens, platform out.
%
% Usage:  wxCase = 'snow'; run_turnaround_full      (default case 'snow')
% Needs no toolbox. Saves turnaround_full_<case>.mat and two figures (PNG).

here = fileparts(mfilename('fullpath')); if isempty(here), here = pwd; end
if ~exist('wxCase', 'var'), wxCase = 'snow'; end
N    = 2000;                 % Monte Carlo runs
seed = 1;  rng(seed);

%% 1. Station motion from the Simulink run -----------------------------------------------
% Phase numbers as in run_gs_mission_v4.m:
%  0 Idle  1 Inner door opening  2 Platform bay->airlock  3 Inner door closing
%  4 Outer door opening  5 Platform extending  6 Landing  7 Securing UAV  8 Platform retracting
%  9 Outer door closing  10 Inner door opening  11 Platform airlock->bay  12 Inner door closing  13 Done
dur = NaN(1, 13);                                   % seconds, phases 0..12 -> dur(p+1)
src = 'fallback values from report_v4_snow.txt';
f = fullfile(here, sprintf('results_v4_%s.mat', wxCase));
if exist(f, 'file')
    try
        S = load(f, 'out', 'P');
        t = S.out.log_mission.Time; ph = S.out.log_mission.Data(:, 6);
        for p = 0:12
            idx = find(ph == p);
            if ~isempty(idx), dur(p+1) = t(idx(end)) - t(idx(1)) + S.P.Ts; end
        end
        src = f;
    catch err
        warning('Could not read %s (%s); using fallback values.', f, err.message);
    end
end
fallback = [20.0 13.3 37.1 12.5 13.3 37.1 21.4 10.0 37.1 12.5 13.3 37.1 12.5];   % report_v4_snow.txt
dur(isnan(dur)) = fallback(isnan(dur));
fprintf('Station motion taken from: %s\n', src);

% touchdown -> UAV in the bay, inner door shut
% (phases 7..12: securing, retract, outer door close, inner door open, airlock->bay, inner door close)
t_recover = sum(dur((7:12)+1));
t_release = sum(dur((1:5)+1));                      % bay -> landing spot, doors in the same order

%% 2. Service steps inside the bay [ASSUMED], minutes: [min mode max] ----------------------
% name, [a c b], probability the step happens, design requirement it is checked against
steps = {
  'De-ice and dry (blower)',      [3   6   10 ], 0.30, 'H-04 <= 10 min, only if iced'
  'Inspect + IBIT over clamp',    [4   6   10 ], 1.00, 'C2 check'
  'Battery swap',                 [2   3.5 5  ], 1.00, 'E-01 <= 5 min'
  'Load parcel',                  [1   2   4  ], 0.80, 'H-09, medical / supply flights'
  'Bond + connect nozzle',        [1   2   3  ], 1.00, 'F-05, H-14 interlocks'
  'Pump fuel (5-20 l at 10 l/min)',[NaN NaN NaN], 1.00, 'F-04 10 l/min'
  'Vent after refuel',            [0.5 1   2  ], 1.00, 'H-05 exhaust fans'
  'Mass and CG check',            [0.5 1   2  ], 1.00, 'P-04 load cells'
  'GO/NO-GO + launch authorisation',[1  3   8  ], 1.00, 'H-13, C-03 control centre'
};
nS = size(steps, 1);
p_nogo = 0.05;                                      % [ASSUMED] share of NO-GO results (UAV held)
t_outside = [1 2 4];                                % unclamp, run-up, launch at the landing spot, min

%% 3. Monte Carlo ------------------------------------------------------------------------
tri = @(a, c, b, u) (u <  (c-a)/(b-a)) .* (a + sqrt(u.*(b-a).*(c-a))) + ...
                    (u >= (c-a)/(b-a)) .* (b - sqrt((1-u).*(b-a).*(b-c)));
T = zeros(N, nS);                                   % minutes per step per run
for k = 1:nS
    happens = rand(N, 1) < steps{k, 3};
    if k == 6
        vol = 5 + 15*rand(N, 1);                    % litres
        T(:, k) = vol / 10;
    else
        abc = steps{k, 2};
        T(:, k) = tri(abc(1), abc(2), abc(3), rand(N, 1));
    end
    T(:, k) = T(:, k) .* happens;
end
T_out = tri(t_outside(1), t_outside(2), t_outside(3), rand(N, 1));
nogo  = rand(N, 1) < p_nogo;

t_total = t_recover/60 + sum(T, 2) + t_release/60 + T_out;   % touchdown -> launch, min
t_cold  = dur(5+1)/60 + T_out;                      % battery time outside: platform out + run-up
go = ~nogo;

pct = @(x, q) local_pct(x, q);
fprintf('\n===== FULL TURNAROUND, %s, %d runs (GO only: %d) =====\n', wxCase, N, sum(go));
fprintf('Recovery after touchdown (sim): %5.1f s\n', t_recover);
fprintf('Release to landing spot (sim): %5.1f s\n', t_release);
for k = 1:nS
    x = T(go, k);
    fprintf('%-34s mean %4.1f  P95 %4.1f min   (%s)\n', steps{k,1}, mean(x), pct(x, 95), steps{k,4});
end
fprintf('%-34s mean %4.1f  P95 %4.1f min\n', 'Outside: unclamp, run-up, launch', mean(T_out(go)), pct(T_out(go), 95));
x = t_total(go);
fprintf('\nTurnaround touchdown -> launch: P50 %.1f min, P95 %.1f min, max %.1f min\n', pct(x,50), pct(x,95), max(x));
fprintf('Within SR-01 (60 min): %.1f %%   within H-16 (30 min): %.1f %%\n', 100*mean(x <= 60), 100*mean(x <= 30));
fprintf('Battery time outside before take-off: P95 %.1f min (R1 launch window)\n', pct(t_cold(go), 95));
fprintf('NO-GO (held in the bay): %d of %d\n', sum(nogo), N);

%% 4. Figures ----------------------------------------------------------------------------
% (a) Gantt of the median run
[~, im] = min(abs(t_total - pct(x, 50)) + 1e6*nogo);
lab = [{'Recovery (Simulink)'}; steps(:,1); {'Release (Simulink)'; 'Outside: run-up, launch'}];
d   = [t_recover/60, T(im, :), t_release/60, T_out(im)];
keep = d > 0; lab = lab(keep); d = d(keep);
st  = [0, cumsum(d(1:end-1))];
f1 = figure('Color', 'w', 'Position', [100 100 900 420]); hold on
for k = 1:numel(d)
    isSim = startsWith(lab{k}, 'Recovery') || startsWith(lab{k}, 'Release');
    c = [0.15 0.45 0.75]; if ~isSim, c = [0.85 0.55 0.15]; end
    rectangle('Position', [st(k), k-0.3, d(k), 0.6], 'FaceColor', c, 'EdgeColor', 'none');
end
set(gca, 'YTick', 1:numel(d), 'YTickLabel', lab, 'YDir', 'reverse'); xlabel('minutes after touchdown');
xline(30, '--', 'H-16 30 min'); xline(60, '-', 'SR-01 60 min');
title(sprintf('Median turnaround, %s: %.1f min (blue = Simulink, orange = assumed service times)', wxCase, t_total(im)));
grid on; xlim([0 max(65, sum(d)+2)]); ylim([0.4 numel(d)+0.6]);
exportgraphics(f1, fullfile(here, sprintf('turnaround_gantt_%s.png', wxCase)), 'Resolution', 200);

% (b) distribution against the requirements
f2 = figure('Color', 'w', 'Position', [100 100 700 380]);
histogram(x, 40, 'FaceColor', [0.15 0.45 0.75], 'EdgeColor', 'none'); hold on
xline(30, '--', 'H-16 30 min'); xline(60, '-', 'SR-01 60 min');
xline(pct(x, 95), ':', sprintf('P95 %.1f min', pct(x, 95)));
xlabel('turnaround, touchdown to launch (min)'); ylabel('runs');
title(sprintf('%d Monte Carlo turnarounds, %s', sum(go), wxCase)); grid on
exportgraphics(f2, fullfile(here, sprintf('turnaround_hist_%s.png', wxCase)), 'Resolution', 200);

save(fullfile(here, sprintf('turnaround_full_%s.mat', wxCase)), 'steps', 'T', 'T_out', 't_total', ...
     't_recover', 't_release', 'dur', 'nogo', 'src', 'seed');

function v = local_pct(x, q)
% percentile without the Statistics Toolbox (linear interpolation)
x = sort(x(:)); n = numel(x);
if n == 0, v = NaN; return; end
r = 1 + (n-1)*q/100; lo = floor(r); hi = ceil(r);
v = x(lo) + (r-lo)*(x(hi) - x(lo));
end

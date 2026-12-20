%% run_turnaround.m - simulates one complete UAV turnaround and reports the results
% Press Run. The 3-D animation opens in Mechanics Explorer while the model runs.
%
% Options: set these in the workspace before running
%   wxCase    'snow' (default) 'clear_day' 'clear_night' 'fog' 'freezing_fog' 'blizzard'
%   stopTime  simulated seconds (default 330 = complete turnaround; 170 = up to the landing)
%
% The full run takes over an hour on a typical PC. For a landing test that does not need the
% full model, use scripts/run_weather_matrix.m instead.
root = fileparts(mfilename('fullpath'));
addpath(root, fullfile(root,'src'), fullfile(root,'scripts'), fullfile(root,'cad'), fullfile(root,'model'));
if ~exist('wxCase', 'var'), wxCase = 'snow'; end
if ~exist('stopTime', 'var'), stopTime = 330; end

mdl = 'arctic_vtol_ground_station';
open_system(mdl);
out = sim(mdl, 'StopTime', num2str(stopTime));      % loads gs_params.m (variable P) by itself

resultFile = fullfile(root, 'results', ['results_' wxCase '.mat']);
save(resultFile, 'out', 'P', '-v7.3');
fprintf('Results saved to %s\n\n', resultFile);
if stopTime >= 290, report_turnaround(out, P); end

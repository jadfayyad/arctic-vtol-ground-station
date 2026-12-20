%% run_wx_seeds_v4.m - optional: repeat the landing matrix with several gust seeds
% Put this next to run_wx_matrix_v4.m and run it. About 130 s per run, so 8 seeds x 10 cases is roughly 3 hours.
here = fileparts(mfilename('fullpath')); cd(here); addpath(here, fullfile(here,'src'));
cases = {'clear_day',45,1,1; 'clear_night',45,1,1; 'fog',45,1,1; 'snow',45,1,1; 'freezing_fog',45,1,1; ...
         'blizzard',45,1,1; 'snow',180,1,1; 'blizzard',180,1,1; 'snow',45,1,0; 'blizzard',45,0,1};
seeds = 1:8;
S = nan(size(cases,1), numel(seeds), 3);   % touchdown error m, landed 0/1, beacon share %
for c = 1:size(cases,1)
    [nm, wdir, rtk, htd] = cases{c,:};
    for k = seeds
        r = uav4_harness(130, 'wx', nm, 'windDir', wdir, 'rtk', rtk, 'heated', htd, 'seed', k);
        y = r.y; i3 = y(:,10) == 3;
        S(c,k,:) = [norm(y(end,15:16)), y(end,11), 100*mean(y(i3,27) == 3)];
        save('wx_seeds_v4.mat', 'S', 'cases', 'seeds');
    end
    e = S(c, S(c,:,2) > 0.5, 1);
    fprintf('%-13s %4d  landed %d/%d  mean %.3f  worst %.3f m  beacon %.0f %%\n', nm, wdir, ...
        numel(e), numel(seeds), mean(e), max(e), mean(S(c,:,3)));
end

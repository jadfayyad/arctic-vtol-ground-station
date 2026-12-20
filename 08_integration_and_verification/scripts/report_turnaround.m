function fig = report_turnaround(out, P)
% REPORT_TURNAROUND  Prints the mission report of a simulation run and plots the main signals.
%   out, P: simulation output and parameters, as saved by run_turnaround.m. Example:
%   load results/results_snow.mat, report_turnaround(out, P)
    cadDir = fullfile(fileparts(fileparts(mfilename('fullpath'))), 'cad');
    fprintf('Weather: %s  (%g degC, wind %g m/s from %g deg, visibility %g m / %g m near the ground)\n', ...
        P.wx.name, P.T_out, P.U_wind, P.wind_dir, P.wx.vis, P.wx.vis_low);

    t   = out.log_mission.Time;  M = out.log_mission.Data;
    phase = M(:,6);
    names = {'Idle (call received)','Inner door opening','Platform bay -> airlock','Inner door closing', ...
             'Outer door opening','Platform extending','Landing (laser-aided)','Securing UAV', ...
             'Platform retracting','Outer door closing','Inner door opening','Platform airlock -> bay', ...
             'Inner door closing','Done'};
    fprintf('\n===== TURNAROUND TIMELINE =====\n');
    tStart = NaN; tEnd = NaN;
    for p = 0:13
        idx = find(phase == p);
        if isempty(idx), continue; end
        d = t(idx(end)) - t(idx(1)) + P.Ts;
        if p == 1, tStart = t(idx(1)); end
        if p == 13, tEnd = t(idx(1)); d = NaN; end
        fprintf('%2d  %-28s start %6.1f s   duration %6.1f s\n', p, names{p+1}, t(idx(1)), d);
    end
    fprintf('Station sequence total: %.1f s (%.1f min)\n', tEnd - tStart, (tEnd - tStart)/60);
    fprintf('Outer door open for: %.1f s, inner door open total: %.1f s, interlock faults: %d\n', ...
        sum(out.log_doors.Data(:,2) > 1e-3) * P.Ts, sum(out.log_doors.Data(:,1) > 1e-3) * P.Ts, sum(out.log_doors.Data(:,4) > 0));

    DA = out.log_door_act.Data; tD = out.log_door_act.Time;
    fprintf('\n===== DOOR ACTUATORS (two per door, values are the pair) =====\n');
    dName = {'Inner','Outer'};
    for d = 1:2
        mv = abs(gradient(DA(:,4+d), tD)) > 1e-3;
        fprintf('%s door: max angle %.1f deg, pull force max %.1f kN (%.1f kN per actuator), stroke %.3f -> %.3f m\n', ...
            dName{d}, max(DA(:,d))*180/pi, max(abs(DA(mv,2+d)))/1e3, max(abs(DA(mv,2+d)))/2e3, max(DA(:,4+d)), min(DA(:,4+d)));
    end

    U = out.log_uav.Data; tu = out.log_uav.Time; Ae = out.log_uav_aero.Data;
    fprintf('\n===== LANDING =====\n');
    fprintf('Touchdown error: x %.3f m, y %.3f m (|e| = %.3f m), sink rate %.2f m/s\n', U(end,15), U(end,16), norm(U(end,15:16)), U(end,17));
    fprintf('Go-arounds: %d   off-deck: %d   diverted: %d\n', U(end,18), U(end,19), U(end,32));
    iF = U(:,10) == 3 & U(:,3) - P.plat.h - P.uav3.h_gear < 10;
    if any(iF)
        fprintf('Landing aid in the final 10 m: laser %.0f %%, RTK fixed %.0f %%, RTK float %.0f %%, GNSS %.0f %%; laser SNR min %.0f\n', ...
            100*mean(U(iF,27)==3), 100*mean(U(iF,27)==2), 100*mean(U(iF,27)==1), 100*mean(U(iF,27)==0), min(U(iF,28)));
    end
    fprintf('Icing at the end: %.2f   shelter wake at the UAV: D max %.2f, downdraft max %.1f m/s   rotor cap (cold battery) %.0f N\n', ...
        U(end,29), max(U(:,30)), max(U(:,31)), P.uav3.T_cap);
    fprintf('Door seal breakaway (frozen, with heaters): %.1f kN per door; rail friction x%.1f\n', P.door.F_seal/1e3, P.wx.rail_k);
    iL = find(U(:,12) > 0.5, 1);
    if ~isempty(iL), fprintf('Laser acquired at t = %.1f s\n', tu(iL)); end
    iA = tu > 25 & U(:,11) < 0.5 & U(:,3) > P.plat.h + P.uav3.h_gear + 1;
    fprintf('Hover in wind: wing lift %.0f..%.0f N (weight %.0f N), rotor thrust total %.0f..%.0f N\n', ...
        min(Ae(iA,1)), max(Ae(iA,1)), P.uav.m*P.g, min(U(iA,9)), max(U(iA,9)));
    fprintf('Rotor saturation (any rotor at idle or max) %.1f %% of the hover time; pusher %.0f..%.0f N (max %g N), at limit %.1f %%\n', ...
        100*mean(any(U(iA,21:24) < P.uav3.T_idle + 0.5 | U(iA,21:24) > P.uav3.T_cap - 0.5, 2)), ...
        min(U(iA,25)), max(U(iA,25)), P.uav3.Tp_max, 100*mean(U(iA,25) > P.uav3.Tp_max - 0.5));
    iG = U(:,11) > 0.5 & U(:,1) > P.x_outer;
    if any(iG)
        fprintf('On the deck outside: wing lift up to %.0f N = %.0f %% of the weight (clamp holds it)\n', max(Ae(iG,1)), 100*max(Ae(iG,1))/(P.uav.m*P.g));
    end
    fprintf('Attitude while landed: max tilt %.1f deg\n', max(abs([U(U(:,11)>0.5,7); U(U(:,11)>0.5,8)]))*180/pi);

    % clearance of the UAV through the door openings (mesh vertices, logged pose)
    tr = stlread(fullfile(cadDir, 'UAV_Frame_3p4m.stl')); tr2 = stlread(fullfile(cadDir, 'UAV_Rotors_3p4m.stl'));
    V = [tr.Points; tr2.Points]';
    gapY = inf; gapZ = inf;
    for i = find(U(:,11) > 0.5)'
        for xd = [P.x_inner P.x_outer]
            if abs(U(i,1) - xd) > 3, continue; end
            ps = -U(i,20); th = U(i,7); ph = -U(i,8);
            Rz = [cos(ps) -sin(ps) 0; sin(ps) cos(ps) 0; 0 0 1];
            Ry = [cos(th) 0 sin(th); 0 1 0; -sin(th) 0 cos(th)];
            Rx = [1 0 0; 0 cos(ph) -sin(ph); 0 sin(ph) cos(ph)];
            Vw = Rz*Ry*Rx*V + U(i,1:3)';
            sl = abs(Vw(1,:) - xd) < 0.35;
            if any(sl)
                gapY = min(gapY, 3.40 - max(abs(Vw(2,sl))));
                gapZ = min(gapZ, 4.49 - max(Vw(3,sl)));
            end
        end
    end
    fprintf('Door passage clearance: lateral %.2f m to the frame (opening 6.8 m), %.2f m below the open door panel\n', gapY, gapZ);

    T = out.log_T_degC.Data; tT = out.log_T_degC.Time;
    fprintf('\n===== TEMPERATURES (degC) =====\n');
    lbl = {'Bay air','Airlock air','Platform','UAV','Bay floor','Airlock floor'};
    for k=1:6, fprintf('%-14s min %7.2f   max %7.2f   end %7.2f\n', lbl{k}, min(T(:,k)), max(T(:,k)), T(end,k)); end
    below = tT(T(:,1) < P.bay.T_min);
    if isempty(below), fprintf('Bay stayed above the %g degC minimum.\n', P.bay.T_min);
    else, fprintf('Bay BELOW %g degC for %.1f s (from %.1f s)\n', P.bay.T_min, numel(below)*mean(diff(tT)), below(1)); end

    Pw = out.log_power.Data; tp = out.log_power.Time;
    fprintf('\n===== POWER =====\nPeak %.1f kW of %.0f kW grid limit   (doors %.2f, platform %.2f, heaters %.1f kW peak)\n', ...
        max(Pw(:,1))/1e3, P.grid_limit/1e3, max(Pw(:,3))/1e3, max(Pw(:,4))/1e3, max(Pw(:,5))/1e3);
    fprintf('Energy over %g s: %.1f kWh\n', tp(end), trapz(tp, Pw(:,1)) / 3.6e6);

    % plots
    fig = figure('Name','Ground station turnaround','Color','w','Position',[80 60 1300 900]);
    tl = tiledlayout(3,2,'TileSpacing','compact');
    nexttile; stairs(t, phase,'LineWidth',1.2); grid on; ylabel('phase'); title('Mission phase');
    yticks(0:13); yticklabels(names); xlim([0 tp(end)]);
    nexttile; yyaxis left; plot(tD, DA(:,1:2)*180/pi,'LineWidth',1.2); ylabel('door angle (deg)');
    yyaxis right; plot(out.log_platform.Time, out.log_platform.Data(:,1),'LineWidth',1.2); ylabel('platform x (m)'); grid on
    legend('Inner door','Outer door','Platform','Location','best'); title('Doors and platform');
    nexttile; plot(tD, abs(DA(:,3:4))/2e3,'LineWidth',1.2); grid on; ylabel('kN per actuator'); title('Door actuator force');
    legend('Inner','Outer','Location','best');
    nexttile; plot(tT, T(:,[1 2 3 5 6]),'LineWidth',1.2); hold on; yline(P.T_out,'b--','Outside'); yline(P.bay.T_min,'r:','Bay min'); grid on
    legend(lbl{[1 2 3 5 6]},'Location','best'); ylabel('\circC'); title('Temperatures');
    nexttile; plot(tu, Ae(:,1), tu, U(:,9), 'LineWidth',1.2); yline(P.uav.m*P.g,'k--','weight'); grid on
    legend('wing lift','rotor thrust','Location','best'); ylabel('N'); title('UAV: lift from the wind vs rotors');
    nexttile; iD = tu > t(find(phase==6,1)) - 5 & U(:,11) < 0.5;
    plot(tu(iD), U(iD,3)-P.plat.h-P.uav3.h_gear, tu(iD), U(iD,1)-out.log_platform.Data(iD,1), tu(iD), U(iD,2), tu(iD), U(iD,12)*2,'LineWidth',1.2); grid on
    legend('gear height above deck','x error','y error','laser lock (x2)','Location','best'); xlabel('t (s)'); title('Final descent');
    title(tl, sprintf('Arctic hybrid-VTOL station - weather: %s, %g\\circC, %g m/s wind', strrep(P.wx.name,'_',' '), P.T_out, P.U_wind));
end

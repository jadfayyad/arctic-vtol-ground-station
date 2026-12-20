function W = gs_weather(name)
% Weather cases. All values [ASSUMED], chosen as typical Arctic conditions.
%  T        outside air, degC            U, wind_dir  mean wind m/s, deg (FROM, NED)
%  gust     gust level for the fast harness (the full model uses Dryden turbulence), m/s
%  vis      meteorological visibility, m  vis_low, h_bs  visibility inside the blowing-snow layer, its depth
%  sun      low-sun glare on snow (0..1)  night        1 at night (no sky background)
%  loose    loose snow around the deck that the rotors lift (0/1)
%  drop_rate, drop_len   beam dropouts by snowflakes: events per s, mean length s
%  ice0, ice_rate        icing already on the airframe on arrival, growth per s outside (0..1)
%  frost    frost growth on an UNHEATED lens/window, per s     snow  snow cover growth on an unheated beacon, per s
%  seal_frac  part of the frozen-seal breakaway force left with the threshold heaters on
%  rail_k     rail friction multiplier (snow/ice on the rails)  rtk_loss  RTK fix losses per s
% Note: at -40 degC fog is ice fog (no supercooled droplets), so airframe icing needs ~ -2..-15 degC.
base = struct('name','', 'T',-40, 'U',10, 'wind_dir',45, 'gust',2, 'vis',30e3, 'vis_low',30e3, 'h_bs',0, ...
    'sun',0, 'night',0, 'loose',0, 'drop_rate',0, 'drop_len',0.3, 'ice0',0, 'ice_rate',0, ...
    'frost',0, 'snow',0, 'seal_frac',0.05, 'rail_k',1.2, 'rtk_loss',0.001);
W = base; W.name = name;
switch name
    case 'clear_day'
        W.sun = 1;
    case 'clear_night'
        W.night = 1; W.frost = 0.0005;                      % hoar frost on cold optics
    case 'fog'                                              % ice fog, light wind
        W.U = 5; W.gust = 1; W.vis = 100; W.vis_low = 100; W.frost = 0.002;
    case 'snow'
        W.T = -20; W.U = 12; W.gust = 3; W.vis = 600; W.vis_low = 60; W.h_bs = 2.5; W.loose = 1;
        W.drop_rate = 0.3; W.frost = 0.002; W.snow = 0.003; W.seal_frac = 0.10; W.rail_k = 2.0;
    case 'freezing_fog'                                     % supercooled droplets: airframe icing
        W.T = -8; W.U = 6; W.gust = 1.5; W.vis = 150; W.vis_low = 150;
        W.ice0 = 0.10; W.ice_rate = 0.10/600; W.frost = 0.005; W.seal_frac = 0.20; W.rail_k = 1.5;
    case 'blizzard'
        W.T = -30; W.U = 18; W.gust = 4; W.vis = 200; W.vis_low = 10; W.h_bs = 4; W.loose = 1;
        W.drop_rate = 1.0; W.drop_len = 0.5; W.frost = 0.003; W.snow = 0.005;
        W.seal_frac = 0.15; W.rail_k = 3.0; W.rtk_loss = 0.003;
    otherwise
        error('gs_weather: unknown case "%s"', name);
end
end

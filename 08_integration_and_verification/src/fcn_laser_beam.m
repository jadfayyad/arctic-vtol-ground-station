function pos = fcn_laser_beam(platX, pose, innerFrac, outerFrac, P)
% Display only: position of the drawn laser beam, so that it ends at the first surface above
% the beacon. The beam is a rod of length P.laser.range; the part beyond the surface is hidden
% by lowering the rod through the deck into the ground.
% pose = [x y z -psi -theta phi] of the UAV (sim frame)
% pos  = [x y z] of the rod relative to the bay beacon position (Blender axes, m)
yB  = P.bl.y0 + platX;                    % beacon position along the rails (Blender Y)
z0  = P.plat.h;                           % deck top
top = z0 + P.laser.range;                 % open sky: full beam

% building (heights from the CAD parts)
if yB < P.door.hinge(2,2) + 0.10, top = min(top, 6.0); end            % bay / airlock ceiling
if abs(yB - P.door.hinge(1,2)) < 0.35, top = min(top, 4.5); end       % inner door header
if abs(yB - P.door.hinge(2,2)) < 0.50, top = min(top, 4.5); end       % outer door header
% door panels: hinged at the top, they swing outwards to horizontal
f = [innerFrac, outerFrac];
for k = 1:2
    cq = min(max(1 - (0.99*f(k) + 0.005), 0), 1); sq = sqrt(1 - cq^2);
    d = yB - P.door.hinge(k,2);
    if d >= 0 && d <= P.door.L_panel*sq
        top = min(top, P.door.H_hinge - 0.06 - d*cq/max(sq, 1e-3));
    end
end

% UAV underside (boxes fitted to the display mesh: fuselage, wing, cross tubes)
dx = platX - pose(1); dy = -pose(2);
c = cos(pose(4)); s = sin(pose(4));
xb = c*dx + s*dy; yb = -s*dx + c*dy;
zb = inf;
if xb > -1.2 && xb < 1.25 && abs(yb) < 0.15, zb = -0.15; end
if xb > 0.05 && xb < 0.62 && abs(yb) < 1.70, zb = min(zb, -0.03); end
if (abs(xb + 0.6) < 0.04 || abs(xb - 1.0) < 0.04) && abs(yb) < 1.4, zb = min(zb, -0.14); end
if isfinite(zb)
    zu = pose(3) + zb - xb*sin(pose(5)) + yb*sin(pose(6));
    if zu > z0, top = min(top, zu); end
end
pos = [0; platX; max(top, z0) - (z0 + P.laser.range)];
end

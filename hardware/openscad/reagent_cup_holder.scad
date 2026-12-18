// AmmoniaEye: dark cup holder with a white LED ring and a fixed camera seat for photographing the ammonia test cuvette
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
// Revision 3 (2026-12-18): a 3 mm light-tight sleeve carried by eight outer ribs instead of a solid
// 7.8 mm wall; same cuvette bore, outside diameter, height and camera window. Print in a dark,
// opaque filament (black PETG) so the thinner sleeve still blocks stray light.
cup_d = 20;      // mm, test cuvette outer diameter (measure yours)
cup_h = 50;
wall = 3;
cam_w = 25; cam_h = 24;   // mm, camera board (measure yours)
od = cup_d + 2*wall + 10;          // 36 mm outside diameter (unchanged)
bore = cup_d + 0.4;
sleeve = 3;                        // light-tight wall round the cuvette
ribs = 8; rib_t = 3;
top_band = 4;                      // solid band round the rim, carried on a 45-degree-plus cone
eps = 0.05;
module holder() {
  ri = bore/2 + sleeve;            // sleeve outside radius
  difference() {
    union() {
      // floor: 0.6 mm chamfer on the bed edge
      cylinder(d1=od-1.2, d2=od, h=0.6+eps, $fn=80);
      translate([0,0,0.6]) cylinder(d=od, h=wall-0.6, $fn=80);
      // sleeve
      cylinder(r=ri, h=cup_h+wall, $fn=80);
      // ribs, rounded on the outside
      for (a=[0:360/ribs:359]) rotate([0,0,a]) translate([0,0,wall-eps]) hull() {
        translate([ri-1, -rib_t/2, 0]) cube([1, rib_t, cup_h-top_band+2*eps]);
        translate([od/2-rib_t/2, 0, 0]) cylinder(d=rib_t, h=cup_h-top_band+2*eps, $fn=24);
      }
      // rim band with a cone underneath (prints without support), softened top edge
      translate([0,0,cup_h+wall-top_band-6]) cylinder(r1=ri, r2=od/2, h=6+eps, $fn=80);
      translate([0,0,cup_h+wall-top_band]) cylinder(d=od, h=top_band-0.6, $fn=80);
      translate([0,0,cup_h+wall-0.6]) cylinder(d1=od, d2=od-1.2, h=0.6, $fn=80);
    }
    translate([0,0,wall]) cylinder(d=bore, h=cup_h, $fn=64);
    // camera window in the lid
    translate([0,0,cup_h-1]) cube([cam_w-6, cam_h-6, wall+2], center=true);
  }
}
holder();

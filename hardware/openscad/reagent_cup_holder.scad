// AmmoniaEye: dark cup holder with a white LED ring and a fixed camera seat for photographing the ammonia test cuvette
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
// Revision 3 (2026-12-18): a 3 mm light-tight sleeve carried by eight outer ribs instead of a solid
// 7.8 mm wall; same cuvette bore, outside diameter, height and camera window. Print in a dark,
// opaque filament (black PETG) so the thinner sleeve still blocks stray light.

// ---------- material profile: https://oasisagritech.org/designs/print-guide/ ----------
// Starting values, not print-tested. Export mating parts with the same profile.
material_profile = "PLA_BENCH";  // "PLA_BENCH" (geometry as drawn) | "PETG_FIELD" | "ASA_FIELD"
shrink_comp = -1;                // added size in percent; -1 = profile value (ASA 0.3, others 0)
fit_clearance = -1;              // added radial clearance in mm on sliding and snap fits; -1 = profile value
mat_shrink = shrink_comp >= 0 ? shrink_comp : material_profile == "ASA_FIELD" ? 0.3 : 0;
mat_fit = fit_clearance >= 0 ? fit_clearance : material_profile == "ASA_FIELD" ? 0.2 : material_profile == "PETG_FIELD" ? 0.1 : 0;
assert(material_profile == "PLA_BENCH" || material_profile == "PETG_FIELD" || material_profile == "ASA_FIELD", "unknown material_profile");
module mat_scale() { scale((1 + mat_shrink / 100) * [1, 1, 1]) children(); }
cup_d = 20;      // mm, test cuvette outer diameter (measure yours)
cup_h = 50;
wall = 3;
cam_w = 25; cam_h = 24;   // mm, camera board (measure yours)
od = cup_d + 2*wall + 10;          // 36 mm outside diameter (unchanged)
bore = cup_d + 0.4 + 2*mat_fit;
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
// Revision 4: a light cap carrying the camera and a 16-LED ring above the cuvette.
// Camera: Raspberry Pi Camera Module 3 Wide (holes 21 x 12.5, from its drawing). Ring: 44.5 mm outside, 6.7 thick.
cap_od = 50; chamber_id = 45.2; skirt_id = od + 0.4 + 2*mat_fit;
cap_h = 66;                        // tall enough that the wide lens is at least 5 cm (its closest focus) from the sample
module cap() {                     // modelled the way it sits on the holder; printed top-down
  top = cap_h - 3;
  difference() {
    union() {
      cylinder(d=cap_od, h=cap_h - 0.6, $fn=96);
      translate([0,0,cap_h - 0.6]) cylinder(d1=cap_od, d2=cap_od - 1.2, h=0.6, $fn=96);
    }
    translate([0,0,-1]) cylinder(d=skirt_id, h=11, $fn=96);                       // slides over the holder
    translate([0,0,10-eps]) cylinder(d=34, h=1.5+2*eps, $fn=96);                  // lip that rests on the rim
    translate([0,0,11.5]) cylinder(d1=34, d2=chamber_id, h=(chamber_id-34)/2, $fn=96);
    translate([0,0,11.5+(chamber_id-34)/2-eps]) cylinder(d=chamber_id, h=top-11.5-(chamber_id-34)/2+eps, $fn=96);
    translate([-6,-6,top-1]) cube([12,12,5]);                                     // lens window
    translate([-5,-13,cap_h-1.5]) cube([10,7.2,3]);                               // flex relief
    for (x=[-10.5,10.5], y=[0,-12.4]) translate([x,y,top-1]) cylinder(d=1.8, h=5, $fn=24);
    translate([0,19,top-1]) cylinder(d=5, h=5, $fn=32);                           // ring wires
  }
}
part = "all";  // "all", "holder" or "cap"
mat_scale() if (part == "holder") holder();
mat_scale() if (part == "cap") translate([0,0,cap_h]) rotate([180,0,0]) cap();

mat_scale() if (part == "all") { holder(); translate([55,0,cap_h]) rotate([180,0,0]) cap(); }

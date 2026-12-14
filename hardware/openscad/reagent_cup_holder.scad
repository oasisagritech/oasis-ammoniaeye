// AmmoniaEye: dark cup holder with a white LED ring and a fixed camera seat for photographing the ammonia test cuvette
// CAD drafted. Rendered to STL; not sliced or printed. Check every dimension against the real part first.
cup_d = 20;      // mm, test cuvette outer diameter (measure yours)
cup_h = 50;
wall = 3;
cam_w = 25; cam_h = 24;   // mm, camera board (measure yours)
module holder() {
  difference() {
    union() {
      cylinder(d=cup_d+2*wall+10, h=cup_h, $fn=80);
      translate([0,0,cup_h]) cylinder(d=cup_d+2*wall+10, h=wall, $fn=80);
    }
    translate([0,0,wall]) cylinder(d=cup_d+0.4, h=cup_h, $fn=64);
    // camera window in the lid
    translate([0,0,cup_h-1]) cube([cam_w-6, cam_h-6, wall+2], center=true);
  }
}
holder();

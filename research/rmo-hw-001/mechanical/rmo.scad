// RMO Rev A: 94 mm bench enclosure, units mm. Not a sealed or battery-qualified product.
// Coordinate convention: ring front is +Z; analog cassette removable; no conductors across it.
$fn=128;
part="body";
od=94; inner=82; post_r=44;
body_h=25; face_t=3;
module posts(h) {
    for(a=[45,135,225,315]) rotate([0,0,a]) translate([post_r,0,0]) cylinder(d=6,h=h);
}
module screws(h) {
    for(a=[45,135,225,315]) rotate([0,0,a]) translate([post_r,0,-.1]) cylinder(d=2.7,h=h+.2);
}
module ring(outer,inside,h) {
    difference(){ cylinder(d=outer,h=h); translate([0,0,-.1]) cylinder(d=inside,h=h+.2); }
}
module body() {
    difference(){
        union(){
            ring(od,inner,body_h);
            posts(body_h);
            // PCB sits above this ledge at z=3. Ring PCB OD 80.
            translate([0,0,1]) ring(83,77,2);
        }
        screws(body_h);
        // USB cable/harness relief; controller positioned by removable carrier.
        translate([37,-12,5]) cube([15,24,15]);
    }
}
module face(){
    difference(){
        union(){ cylinder(d=od,h=face_t); for(a=[0,120,240]) rotate([0,0,a]) translate([25,0,-8]) cylinder(d=6,h=8.1); }
        screws(face_t);
        // carrier holes: pilot holes accessible from inside
        for(a=[0,120,240]) rotate([0,0,a]) translate([25,0,-8.1]) cylinder(d=2.1,h=6.0);
        // 12 light-pipe bores. Align PCB labels and case index before fastening.
        for(n=[0:11]) rotate([0,0,75-30*n]) translate([34,0,-.1]) cylinder(d=4,h=face_t+.2);
        // Display opening; use module-specific bezel and carrier, not PCB as a clamp.
        translate([-14,8,-.1]) cube([28,15,face_t+.2]);
        // Central button and reserved thumb-contact region, interchangeable insert below.
        translate([0,0,-.1]) cylinder(d=12,h=face_t+.2);
        translate([0,-18,-.1]) cylinder(d=22,h=face_t+.2);
        // Orientation key
        translate([0,44,-.1]) cylinder(d=2,h=face_t+.2);
    }
}
// Thin removable shelf: mount controller and display with nonconductive standoffs/straps.
// Through-slots adjusted after measuring actual modules; no battery cavity.
module carrier(){
    difference(){
        cylinder(d=56,h=2.4);
        for(a=[0,120,240]) rotate([0,0,a]) translate([25,0,-.1]) cylinder(d=2.7,h=2.6);
        for(y=[-19,-10,10,19]) for(x=[-17,17])
            translate([x-1.5,y-3,-.1]) cube([3,6,2.6]);
        translate([-9,-5,-.1]) cube([18,10,2.6]);
    }
}
// Analog board is retained only at its edge, front and rear openings for probes.
// Remove entire cassette for SGI independent baseline; use dielectric print only.
module cassette(){
    difference(){
        union(){
            ring(od,66,12);
            posts(12);
            translate([0,0,1]) ring(67,61,2);
        }
        screws(12);
        // Access for SMA/test connector, verify coupon edge clearance on real board.
        translate([-12,-50,4]) cube([24,23,9]);
    }
}
module rear(){
    difference(){
        cylinder(d=od,h=face_t);
        screws(face_t);
        // Solid removable transport cover. Remove cassette for bench probes.
    }
}
if(part=="body") body();
else if(part=="face") face();
else if(part=="carrier") carrier();
else if(part=="cassette") cassette();
else if(part=="rear") rear();
else if(part=="assembly"){
    color("dimgray") body();
    translate([0,0,25]) color("crimson") face();
    translate([0,0,-12]) color("gray") cassette();
    translate([0,0,-15]) color("dimgray") rear();
    translate([0,0,3]) color("green") cylinder(d=80,h=1.6);
    translate([0,0,-9]) color("darkgreen") cylinder(d=64,h=1.6);
}

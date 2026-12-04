// Illustrative geometry only; not a structural or pressure-rated design.
arm_length = 600;
bucket_diameter = 300;
plunger_diameter = 75; // Alternate illustrative example: 100 mm.
phase = 0;
stroke = 100;
clearance = 10;
arm_width = 35;
hub_diameter = 90;
bucket_height = 180;
wall = 5;
$fn = 48;

assert(arm_length > 0 && bucket_diameter > 0 && plunger_diameter > 0);
assert(stroke > 0 && clearance > 0 && arm_width > 0 && hub_diameter > 0);
assert(bucket_height > wall && wall > 0 && bucket_diameter > 2 * wall);
assert(arm_length > hub_diameter / 2 + arm_width);
assert(arm_length > bucket_diameter / 2 + plunger_diameter / 2 + clearance);

module bucket() {
    difference() {
        cylinder(d = bucket_diameter, h = bucket_height);
        translate([0, 0, wall])
            cylinder(d = bucket_diameter - 2 * wall, h = bucket_height);
    }
}

module linkage(a, b, diameter) {
    hull() {
        translate(a) sphere(d = diameter);
        translate(b) sphere(d = diameter);
    }
}

// Each arm has a bucket and a separate illustrative piston/linkage assembly.
module arm(angle) {
    rotate([0, 0, angle]) {
        color("SlateGray")
            translate([0, -arm_width / 2, 0])
                cube([arm_length, arm_width, arm_width]);
        color("SteelBlue") translate([arm_length, 0, arm_width]) bucket();
        color("LightGray")
            translate([arm_length / 2, 0, -stroke - clearance])
                cylinder(d = plunger_diameter, h = stroke);
        color("Goldenrod")
            linkage([arm_length / 2, 0, arm_width / 2],
                    [arm_length / 2, 0, -clearance], arm_width / 3);
    }
}

rotate([90, 0, 0]) {
    color("DimGray") cylinder(d = hub_diameter, h = arm_width);
    for (i = [0 : 2]) arm(phase + 120 * i);
}

$fn = 64;

module hex_pod(radius = 72.0, height = 144.0, wall = 6.0) {
    difference() {
        cylinder(r = radius, h = height, $fn = 6);
        translate([0, 0, wall])
            cylinder(r = radius - wall, h = height, $fn = 6);
        translate([radius - wall - 2, 0, height * 0.65])
            rotate([0, 90, 0])
                cylinder(d = 28.0, h = wall + 6);
    }
}

module column_collar(col_diam = 114.0, height = 160.0) {
    difference() {
        cylinder(d = col_diam + 24.0, h = height);
        translate([0, 0, -1])
            cylinder(d = col_diam, h = height + 2);
    }
}

union() {
    color("DimGray") column_collar(114.0, 160.0);
    for (angle = [0 : 60 : 300]) {
        rotate([0, 0, angle])
            translate([115.0, 0, 8.0])
                color("Peru") hex_pod(64.0, 144.0, 6.0);
    }
}

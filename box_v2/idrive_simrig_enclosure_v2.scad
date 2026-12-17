// ============================================================================
// BMW iDrive (6582 9286699-03) + 16x2 I2C LCD + Arduino Leonardo / CAN-BUS Shield
// V2 EXPANDED MOTORSPORT ENCLOSURE (Switches + Rotary Encoders + Push Buttons)
// + 40120 Sigma Profile Adjustable Driver-Facing Mount
// ============================================================================
// Units: millimeters (mm)
// Non-destructive V2 variant — original `box/` files remain completely untouched.
// Print orientation: Each individual STL part is auto-oriented for ZERO supports.
//
// Select what to render/export via `part`:
//   "faceplate"                -> Part 1: Top Faceplate / Bezel (prints face-down)
//   "housing"                  -> Part 2: Bottom Electronics Housing (prints flat)
//   "clevis_box"               -> Part 3: Enclosure Tilt Clevis (prints on side)
//   "sigma40_foot"             -> Part 4: 40120/4080/4040 Profile Foot (prints flat)
//   "assembly"                 -> Full assembled enclosure + mount (no ghost parts)
//   "assembly_with_components" -> Full assembly + ghost iDrive, LCD, Arduino, controls, 40120
//   "front_preview"            -> Flat upright assembly with ghost controls (no tilt)
//   "section_yz"               -> Longitudinal cross-section (Y-Z plane, X=left_col_x)
//   "section_xz"               -> Transverse cross-section (X-Z plane through Y=+4.0)
//   "exploded"                 -> Exploded assembly view
// ============================================================================

/* [Export / View Selection] */
part = "assembly_with_components"; // [faceplate, housing, clevis_box, sigma40_foot, gopro_box_3prong, gopro_foot_2prong, gopro_foot_2prong_90deg, gopro_assembly, assembly, assembly_with_components, front_preview, section_yz, section_xz, exploded]
preview_tilt_deg = 25; // [0:1:35] Driver-facing tilt angle for assembly previews

/* [Fastener & Tolerance Settings] */
use_heatset_inserts = false; // true = 4.2mm bores for M3 inserts; false = 2.9mm direct M3 / M3 nut traps
fit_clearance = 0.30;        // General FDM slip-fit tolerance
$fn = 72;

/* [Enclosure Outer Dimensions — Expanded V2 (Fits 220x220 Print Bed!)] */
box_w = 196.0;        // Outer width (X: -98 to +98)
box_y_min = -88.0;    // Bottom outer edge (Y, MEDIA/MENU/TEL end)
box_y_max = 126.0;    // Top outer edge (Y, LCD / Arduino I/O end)
box_l = box_y_max - box_y_min; // 214.0 mm total length
box_h = 72.0;         // Total outer height (Z: 0 to 72)
wall_t = 4.0;         // Perimeter wall thickness
floor_t = 4.0;        // Bottom floor thickness
face_t = 3.5;         // Top faceplate deck thickness
corner_r = 10.0;      // Outer vertical corner fillet radius
top_chamfer = 2.5;    // Outer 45-deg top bezel chamfer
lip_depth = 4.0;      // Faceplate internal alignment lip depth
lip_t = 2.2;          // Faceplate internal alignment lip thickness

/* [Left Column: iDrive + LCD + Arduino X-Offset] */
left_col_x = -42.0;   // Keeps exact 56.0 mm margin to left outer edge (-98.0)!
divider_x  = 6.0;     // Aesthetic divider groove & center seam screw X

/* [Right Motorsport Wing: Hole Diameters & Layout] */
sw_hole_d        = 12.2; // Standard M12 toggle switch mounting bore
enc_hole_d       = 7.4;  // Standard EC11 rotary encoder M7 shaft bore
start_btn_hole_d = 16.2; // 16mm large Engine Start push button bore
push_btn_hole_d  = 12.2; // 12mm momentary push button bore (PBS-33B style)

wing_col_1_x = 28.0;
wing_col_2_x = 68.0;

// Control coordinates [X, Y, bore_d, kind]
// kind: 0=toggle_cover, 1=toggle_chrome, 2=encoder, 3=start_btn, 4=push_btn
wing_controls = [
    [wing_col_1_x,  93.0, sw_hole_d,        0], // Toggle 1: Ignition (Red safety flip cover)
    [wing_col_2_x,  93.0, sw_hole_d,        1], // Toggle 2: Pit / Aux (Chrome metal toggle)
    [wing_col_1_x,  46.0, enc_hole_d,       2], // Rotary Encoder 1 (Brake Bias)
    [wing_col_2_x,  46.0, enc_hole_d,       2], // Rotary Encoder 2 (TC Level)
    [wing_col_1_x,   4.0, enc_hole_d,       2], // Rotary Encoder 3 (ABS / FFB)
    [wing_col_2_x,   4.0, start_btn_hole_d, 3], // Large 16mm Start Button (Starter)
    [wing_col_1_x, -34.0, push_btn_hole_d,  4], // Push Button 1 (Pit Limiter)
    [wing_col_2_x, -34.0, push_btn_hole_d,  4], // Push Button 2 (Flash / Lights)
    [wing_col_1_x, -66.0, push_btn_hole_d,  4], // Push Button 3 (Wipers / Radio)
    [wing_col_2_x, -66.0, push_btn_hole_d,  4]  // Push Button 4 (Tow / Camera)
];

/* [BMW iDrive 6582 9286699-03 Dimensions — RIGHT-SIDE-UP] */
idrive_center_y = -10.0;
idrive_cutout_top_y = 64.2;
idrive_cutout_bot_y = -43.8;
idrive_w_top = 54.5;
idrive_w_mid = 59.5;
idrive_w_ring = 64.0;
idrive_w_bot = 49.0;
idrive_ear_drop = 10.0;
idrive_top_hole_x = 0.0;
idrive_top_hole_y = 70.8;
idrive_bot_left_back_x = 24.0;
idrive_bot_right_back_x = -21.6;
idrive_bot_hole_y = -53.2;
idrive_boss_od = 11.0;

/* [16x2 (1602A) I2C LCD Screen Dimensions] */
lcd_center_y = 93.0;
lcd_pcb_w = 80.0;
lcd_pcb_h = 36.0;
lcd_hole_dx = 75.0;
lcd_hole_dy = 31.0;
lcd_bezel_w = 72.0;
lcd_bezel_h = 24.8;
lcd_bezel_depth = 8.5;
lcd_recess = 0.5;

/* [Arduino + CAN-BUS Shield Dimensions] */
uno_l = 68.6;
uno_w = 53.4;
uno_standoff_h = 5.0;
uno_front_y = box_y_max - wall_t - 1.5; // +110.5 mm
uno_holes_uv = [
    [13.97,  2.54],
    [15.24, 50.80],
    [66.04,  7.62],
    [66.04, 35.56]
];

/* [40120 / 40-Series Sigma Profile Tilt Mount Parameters] */
mount_center_y = -15.0;
side_mount_y = -32.0;
side_mount_z = 34.5;
mount_bolt_pitch = 48.0;
clevis_inner_w = 24.0;
clevis_ear_t = 6.5;
clevis_pivot_h = 36.0;
clevis_arc_r = 24.0;
clevis_max_tilt = 35.0;
foot_w = 80.0;
foot_l = 70.0;
foot_t = 8.0;

// Derived helpers
m3_bore = use_heatset_inserts ? 4.2 : 2.9;
m4_idrive_bore = use_heatset_inserts ? 4.2 : 3.2;
box_mid_y = (box_y_min + box_y_max) / 2;
face_z_bot = box_h - face_t; // 68.5 mm

// Perimeter M3 fastening boss coordinates (8 points, collision-free across expanded box)
perim_screws = [
    [-box_w/2 + 8.5, box_y_min + 9.0],
    [ divider_x,     box_y_min + 9.0],
    [ box_w/2 - 8.5, box_y_min + 9.0],
    [-box_w/2 + 8.5, 14.0],
    [ box_w/2 - 8.5, 14.0],
    [-box_w/2 + 8.5, box_y_max - 9.0],
    [ divider_x,     box_y_max - 9.0],
    [ box_w/2 - 8.5, box_y_max - 9.0]
];

// ============================================================================
// UTILITY 2D / 3D PRIMITIVES
// ============================================================================

module rrect2d(w, l, r, y_mid=0) {
    translate([0, y_mid])
    offset(r=r) offset(delta=-r)
        square([w, l], center=true);
}

module idrive_cutout_2d(extra=0) {
    offset(r = extra)
    hull() {
        circle(d = idrive_w_ring);
        translate([-(idrive_w_mid/2 - 6), 24]) circle(r = 6);
        translate([ (idrive_w_mid/2 - 6), 24]) circle(r = 6);
        translate([-(idrive_w_top/2 - 7), idrive_cutout_top_y - 8]) circle(r = 7);
        translate([ (idrive_w_top/2 - 7), idrive_cutout_top_y - 8]) circle(r = 7);
        translate([0, idrive_cutout_top_y - 10])
            scale([1.0, 0.42]) circle(r = idrive_w_top/2 - 1.0);
        translate([-(idrive_w_bot/2 - 7), idrive_cutout_bot_y + 7]) circle(r = 7);
        translate([ (idrive_w_bot/2 - 7), idrive_cutout_bot_y + 7]) circle(r = 7);
        translate([0, idrive_cutout_bot_y + 10])
            scale([1.0, 0.42]) circle(r = idrive_w_bot/2 + 0.5);
    }
}

module hex_nut(af, h) {
    cylinder(d = af / cos(30), h = h, $fn = 6);
}

module slot2d(d, len) {
    hull() {
        translate([-len/2, 0]) circle(d=d);
        translate([ len/2, 0]) circle(d=d);
    }
}

// ============================================================================
// PART 1: TOP FACEPLATE / BEZEL (V2 WITH RIGHT MOTORSPORT WING)
// ============================================================================

module top_faceplate_clean() {
    difference() {
        union() {
            translate([0, 0, face_z_bot])
            hull() {
                linear_extrude(height = face_t - top_chamfer)
                    rrect2d(box_w, box_l, corner_r, box_mid_y);
                translate([0, 0, face_t - 0.01])
                linear_extrude(height = 0.01)
                    rrect2d(box_w - 2*top_chamfer, box_l - 2*top_chamfer,
                            max(2, corner_r - top_chamfer), box_mid_y);
            }

            translate([0, 0, face_z_bot - lip_depth])
            difference() {
                linear_extrude(height = lip_depth + 0.5)
                    difference() {
                        rrect2d(box_w - 2*wall_t - 2*fit_clearance,
                                box_l - 2*wall_t - 2*fit_clearance,
                                max(2, corner_r - wall_t), box_mid_y);
                        rrect2d(box_w - 2*wall_t - 2*fit_clearance - 2*lip_t,
                                box_l - 2*wall_t - 2*fit_clearance - 2*lip_t,
                                max(1, corner_r - wall_t - lip_t), box_mid_y);
                    }
                for (p = perim_screws) {
                    translate([p[0], p[1], -1])
                        cylinder(d = 12.5, h = lip_depth + 3);
                }
            }

            idrive_standoff_h = idrive_ear_drop - face_t;
            idrive_pts = [
                [left_col_x + idrive_top_hole_x,       idrive_center_y + idrive_top_hole_y],
                [left_col_x + idrive_bot_left_back_x,  idrive_center_y + idrive_bot_hole_y],
                [left_col_x + idrive_bot_right_back_x, idrive_center_y + idrive_bot_hole_y]
            ];
            for (pt = idrive_pts) {
                translate([pt[0], pt[1], face_z_bot - idrive_standoff_h]) {
                    cylinder(d = idrive_boss_od, h = idrive_standoff_h + 0.5);
                    translate([0, 0, idrive_standoff_h - 2.5])
                        cylinder(d1 = idrive_boss_od, d2 = idrive_boss_od + 3.0, h = 2.7);
                }
            }

            lcd_standoff_h = (lcd_bezel_depth + lcd_recess) - face_t;
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([left_col_x + sx * lcd_hole_dx/2, lcd_center_y + sy * lcd_hole_dy/2,
                           face_z_bot - lcd_standoff_h])
                    cylinder(d = 6.8, h = lcd_standoff_h + 0.5);
            }

            translate([left_col_x, lcd_center_y, face_z_bot - 2.0])
            linear_extrude(height = 2.5)
                difference() {
                    square([lcd_bezel_w + 3.0, lcd_bezel_h + 3.0], center=true);
                    square([lcd_bezel_w, lcd_bezel_h], center=true);
                }

            for (ctrl = wing_controls) {
                translate([ctrl[0], ctrl[1], face_z_bot - 1.5])
                difference() {
                    cylinder(d = ctrl[2] + 7.0, h = 2.0);
                    translate([0, 0, -0.5])
                        cylinder(d = ctrl[2], h = 3.0);
                }
            }
        }

        // 1. BMW iDrive contoured opening
        translate([left_col_x, idrive_center_y, face_z_bot - 2])
        linear_extrude(height = face_t + 4)
            idrive_cutout_2d(extra = 0.0);
        translate([left_col_x, idrive_center_y, box_h - 1.2])
        hull() {
            linear_extrude(height = 0.01)
                idrive_cutout_2d(extra = 0.0);
            translate([0, 0, 1.3])
            linear_extrude(height = 0.01)
                idrive_cutout_2d(extra = 1.3);
        }
        translate([left_col_x, idrive_center_y, face_z_bot - 0.1])
        hull() {
            linear_extrude(height = 0.01)
                idrive_cutout_2d(extra = 1.8);
            translate([0, 0, 1.6])
            linear_extrude(height = 0.01)
                idrive_cutout_2d(extra = 0.0);
        }

        // 2. 1602 LCD viewing window
        translate([left_col_x, lcd_center_y, face_z_bot - 5])
        linear_extrude(height = face_t + 7)
            offset(r=1.0) offset(delta=-1.0)
                square([lcd_bezel_w, lcd_bezel_h], center=true);
        translate([left_col_x, lcd_center_y, box_h - 1.5])
        hull() {
            linear_extrude(height = 0.01)
                offset(r=1.0) offset(delta=-1.0)
                    square([lcd_bezel_w, lcd_bezel_h], center=true);
            translate([0, 0, 1.6])
            linear_extrude(height = 0.01)
                offset(r=1.5) offset(delta=-1.5)
                    square([lcd_bezel_w + 3.0, lcd_bezel_h + 3.0], center=true);
        }

        // 3. Screw pilot bores in 3x iDrive standoffs
        idrive_standoff_h2 = idrive_ear_drop - face_t;
        for (pt = [[left_col_x + idrive_top_hole_x,       idrive_center_y + idrive_top_hole_y],
                   [left_col_x + idrive_bot_left_back_x,  idrive_center_y + idrive_bot_hole_y],
                   [left_col_x + idrive_bot_right_back_x, idrive_center_y + idrive_bot_hole_y]]) {
            translate([pt[0], pt[1], face_z_bot - idrive_standoff_h2 - 0.5])
                cylinder(d = m4_idrive_bore, h = idrive_standoff_h2 + 2.2);
        }

        // 4. Screw pilot bores in 4x LCD standoffs
        lcd_standoff_h2 = (lcd_bezel_depth + lcd_recess) - face_t;
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([left_col_x + sx * lcd_hole_dx/2, lcd_center_y + sy * lcd_hole_dy/2,
                       face_z_bot - lcd_standoff_h2 - 0.5])
                cylinder(d = m3_bore, h = lcd_standoff_h2 + 1.5);
        }

        // 5. Right Motorsport Wing Control Cutouts
        for (ctrl = wing_controls) {
            translate([ctrl[0], ctrl[1], face_z_bot - 3])
                cylinder(d = ctrl[2], h = face_t + 6);
            translate([ctrl[0], ctrl[1], box_h - 0.6])
                cylinder(d1 = ctrl[2], d2 = ctrl[2] + 1.2, h = 0.7);
        }

        // 6. Vertical aesthetic divider groove between iDrive/LCD zone and Motorsport Wing (Y = -66 to +104)
        translate([divider_x, 19.0, box_h - 0.7])
        rotate([0, 0, 90])
        linear_extrude(height = 1.0)
            slot2d(1.6, 170.0);

        // 7. 8x Perimeter M3 SHCS through-holes + recessed counterbores
        for (p = perim_screws) {
            translate([p[0], p[1], face_z_bot - 2])
                cylinder(d = 3.4, h = face_t + 4);
            translate([p[0], p[1], box_h - 1.8])
                cylinder(d = 6.2, h = 2.5);
        }
    }
}

// ============================================================================
// PART 2: BOTTOM ELECTRONICS HOUSING (EXPANDED V2)
// ============================================================================

module bottom_housing() {
    difference() {
        union() {
            hull() {
                linear_extrude(height = 0.01)
                    rrect2d(box_w - 3.0, box_l - 3.0, max(2, corner_r - 1.5), box_mid_y);
                translate([0, 0, 1.5])
                linear_extrude(height = face_z_bot - 1.5)
                    rrect2d(box_w, box_l, corner_r, box_mid_y);
            }
        }

        // Main internal cavity
        translate([0, 0, floor_t])
        linear_extrude(height = face_z_bot - floor_t + 1)
            rrect2d(box_w - 2*wall_t, box_l - 2*wall_t,
                    max(2, corner_r - wall_t), box_mid_y);

        // --- REAR (+Y) I/O CUTOUTS (Shifted to left_col_x with Arduino) ---
        // 1. DC Barrel Jack cutout
        translate([left_col_x - 19.08, box_y_max - wall_t/2, floor_t + uno_standoff_h + 1.0])
        rotate([90, 0, 0])
        linear_extrude(height = wall_t + 6, center=true)
            offset(r=1.5) offset(delta=-1.5)
                translate([0, 7.0]) square([13.0, 14.0], center=true);

        // 2. Unified USB + CAN-BUS DB9 cutout
        translate([left_col_x + 8.5, box_y_max - wall_t/2, 0])
        rotate([90, 0, 0])
        linear_extrude(height = wall_t + 6, center=true)
            polygon([
                [-17.0, floor_t + uno_standoff_h + 1.0],
                [ 17.0, floor_t + uno_standoff_h + 1.0],
                [ 17.0, floor_t + uno_standoff_h + 25.0],
                [ 12.0, floor_t + uno_standoff_h + 30.0],
                [-12.0, floor_t + uno_standoff_h + 30.0],
                [-17.0, floor_t + uno_standoff_h + 25.0]
            ]);

        // 3. Drop-in auxiliary cable grommet U-slot
        translate([left_col_x + 36.0, box_y_max - wall_t/2, 0])
        rotate([90, 0, 0])
        linear_extrude(height = wall_t + 6, center=true)
            hull() {
                translate([0, face_z_bot - 14.0]) circle(d = 10.0);
                translate([0, face_z_bot + 2.0]) square([10.0, 4.0], center=true);
            }

        // --- SIDE COOLING LOUVERS (Left & Right walls) ---
        for (sx = [-1, 1]) {
            for (i = [0:4]) {
                translate([sx * (box_w/2 - wall_t/2), 54.0 + i * 9.0, 22.0])
                rotate([0, 90, 0])
                linear_extrude(height = wall_t + 4, center=true)
                    hull() {
                        translate([-8.0, 0]) circle(d = 3.2);
                        translate([ 8.0, 0]) circle(d = 3.2);
                    }
            }
        }
    }

    // 1. 8x Perimeter M3 Fastening Columns
    for (p = perim_screws) {
        is_side_col = abs(p[0]) > 50.0;
        difference() {
            union() {
                translate([p[0], p[1], floor_t - 0.5])
                    cylinder(d = 10.5, h = face_z_bot - floor_t + 0.5);
                if (is_side_col) {
                    // Bridge rib into nearest X wall
                    translate([p[0] > 0 ? box_w/2 - wall_t - 5 : -box_w/2 + wall_t,
                               p[1] - 4.0, floor_t - 0.5])
                        cube([5.5, 8.0, face_z_bot - floor_t + 0.5]);
                } else {
                    // Center seam column: bridge rib into nearest Y wall (+Y or -Y)
                    translate([p[0] - 4.0,
                               p[1] > box_mid_y ? box_y_max - wall_t - 5.5 : box_y_min + wall_t - 0.5,
                               floor_t - 0.5])
                        cube([8.0, 6.0, face_z_bot - floor_t + 0.5]);
                }
            }
            translate([p[0], p[1], face_z_bot - 18.0])
                cylinder(d = use_heatset_inserts ? 4.2 : 3.3, h = 19.0);
            if (!use_heatset_inserts) {
                if (is_side_col) {
                    translate([p[0], p[1], face_z_bot - 11.5])
                    hull() {
                        hex_nut(5.7, 2.7);
                        translate([p[0] > 0 ? -7.0 : 7.0, 0, 0])
                            hex_nut(5.7, 2.7);
                    }
                } else {
                    translate([p[0], p[1], face_z_bot - 11.5])
                    hull() {
                        hex_nut(5.7, 2.7);
                        translate([0, p[1] > box_mid_y ? -7.0 : 7.0, 0])
                            hex_nut(5.7, 2.7);
                    }
                }
            }
        }
    }

    // 2. 4x Arduino Mounting Standoffs (shifted to left_col_x)
    for (uv = uno_holes_uv) {
        ux = left_col_x + uv[1] - uno_w/2;
        uy = uno_front_y - uv[0];
        difference() {
            translate([ux, uy, floor_t - 0.5]) {
                cylinder(d = 6.2, h = uno_standoff_h + 0.5);
                cylinder(d1 = 8.4, d2 = 6.2, h = 2.0);
            }
            translate([ux, uy, floor_t + 0.5])
                cylinder(d = m3_bore, h = uno_standoff_h + 1.0);
        }
    }

    // 3. Center-balanced Bottom 48x48 mm M5 Mounting Pad + Floor Stiffening Ribs
    difference() {
        union() {
            translate([0, mount_center_y, floor_t - 0.5])
            linear_extrude(height = 5.0)
                rrect2d(62.0, 62.0, 7.0, 0);
            for (sx = [-1, 1]) {
                translate([sx * 24.0 - 2.0, mount_center_y - 45.0, floor_t - 0.5])
                    cube([4.0, 80.0, 4.5]);
            }
        }
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * mount_bolt_pitch/2, mount_center_y + sy * mount_bolt_pitch/2, -1]) {
                cylinder(d = 5.5, h = 12.0);
                translate([0, 0, floor_t + 0.8])
                    hex_nut(8.3, 5.5);
            }
        }
    }

    // 4. Left & Right Side 48x48 mm M5 Mounting Pads
    side_pad_t = 5.0;
    side_pad_y = 62.0;
    for (sx = [-1, 1]) {
        difference() {
            translate([sx * (box_w/2 - wall_t - side_pad_t/2 + 0.25),
                       side_mount_y,
                       floor_t + (side_mount_z + 29.0 - floor_t)/2])
                cube([side_pad_t + 0.5, side_pad_y, side_mount_z + 29.0 - floor_t], center=true);

            for (sy = [-1, 1], sz = [-1, 1]) {
                translate([sx * (box_w/2 - (wall_t + side_pad_t)/2),
                           side_mount_y + sy * mount_bolt_pitch/2,
                           side_mount_z + sz * mount_bolt_pitch/2])
                rotate([0, 90, 0])
                    cylinder(d = 5.5, h = wall_t + side_pad_t + 4.0, center=true);

                translate([sx * (box_w/2 - wall_t - side_pad_t + 2.0),
                           side_mount_y + sy * mount_bolt_pitch/2,
                           side_mount_z + sz * mount_bolt_pitch/2])
                rotate([0, 90, 0])
                    cylinder(d = 8.3 / cos(30), h = 5.2, $fn = 6, center=true);
            }
        }
    }
}

module bottom_housing_final() {
    difference() {
        bottom_housing();
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * mount_bolt_pitch/2, mount_center_y + sy * mount_bolt_pitch/2, -1])
                cylinder(d = 5.5, h = floor_t + 2.0);
        }
        for (sx = [-1, 1], sy = [-1, 1], sz = [-1, 1]) {
            translate([sx * (box_w/2 - wall_t/2),
                       side_mount_y + sy * mount_bolt_pitch/2,
                       side_mount_z + sz * mount_bolt_pitch/2])
            rotate([0, 90, 0])
                cylinder(d = 5.5, h = wall_t + 3.0, center=true);
        }
    }
}

// ============================================================================
// PARTS 3-7: MOUNTING BRACKETS (IDENTICAL TO V1 FOR FULL COMPATIBILITY)
// ============================================================================

module tilt_clevis_box_local() {
    plate_w = 64.0;
    plate_l = 64.0;
    plate_t = 6.0;
    ear_gap = clevis_inner_w + 2 * fit_clearance;
    ear_x_off = ear_gap/2 + clevis_ear_t/2;
    pivot_y = 12.0;
    pivot_z = -clevis_pivot_h;

    difference() {
        union() {
            translate([0, 0, -plate_t])
            linear_extrude(height = plate_t)
                rrect2d(plate_w, plate_l, 7.0, 0);

            for (sx = [-1, 1]) {
                translate([sx * ear_x_off, 0, 0])
                rotate([0, 90, 0])
                linear_extrude(height = clevis_ear_t, center=true)
                    hull() {
                        translate([plate_t/2, 0])
                            square([plate_t, plate_l - 12.0], center=true);
                        translate([clevis_pivot_h, pivot_y])
                            circle(r = 12.0);
                        for (a = [0 : 5 : clevis_max_tilt]) {
                            translate([clevis_pivot_h - clevis_arc_r * sin(a),
                                       pivot_y - clevis_arc_r * cos(a)])
                                circle(r = 10.0);
                        }
                    }

                translate([sx * (ear_gap/2 + clevis_ear_t + 2.0), 0, -plate_t - 4.0])
                    cube([4.0, 24.0, 8.0], center=true);
            }
        }

        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * mount_bolt_pitch/2, sy * mount_bolt_pitch/2, -plate_t - 2])
                cylinder(d = 5.5, h = plate_t + 4);
        }

        translate([0, pivot_y, pivot_z])
        rotate([0, 90, 0])
            cylinder(d = 6.4, h = 80, center=true);

        rotate([0, 90, 0])
        linear_extrude(height = 80, center=true)
            for (a = [0 : 2 : clevis_max_tilt - 2]) {
                hull() {
                    translate([clevis_pivot_h - clevis_arc_r * sin(a),
                               pivot_y - clevis_arc_r * cos(a)])
                        circle(d = 6.4);
                    translate([clevis_pivot_h - clevis_arc_r * sin(a + 2),
                               pivot_y - clevis_arc_r * cos(a + 2)])
                        circle(d = 6.4);
                }
            }
    }
}

module sigma40_profile_foot_local() {
    pivot_y = 12.0;
    base_z = -clevis_pivot_h;

    difference() {
        union() {
            translate([0, 0, base_z])
            linear_extrude(height = foot_t)
                rrect2d(foot_w, foot_l, 7.0, 0);

            rotate([0, 90, 0])
            linear_extrude(height = clevis_inner_w, center=true)
                hull() {
                    translate([clevis_pivot_h - foot_t/2, 0])
                        square([foot_t, foot_l - 12.0], center=true);
                    translate([0, pivot_y])
                        circle(r = 12.0);
                    translate([0, pivot_y - clevis_arc_r])
                        circle(r = 10.5);
                }

            for (sx = [-1, 1]) {
                translate([sx * (clevis_inner_w/2 + 3.0), 0, base_z + foot_t - 0.5])
                rotate([90, 0, 0])
                linear_extrude(height = 10.0, center=true)
                    polygon([
                        [sx * -3.5, 0],
                        [sx *  6.0, 0],
                        [sx * -3.5, 11.0]
                    ]);
            }
        }

        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 20.0, sy * 20.0, base_z - 1])
            rotate([0, 0, 90])
            linear_extrude(height = foot_t + 4)
                slot2d(8.5, 6.0);
        }
        for (sx = [-1, 1]) {
            translate([sx * 30.5, 0, base_z - 1])
                cylinder(d = 8.5, h = foot_t + 4);
        }

        translate([0, pivot_y, 0])
        rotate([0, 90, 0]) {
            cylinder(d = 6.4, h = clevis_inner_w + 10, center=true);
            translate([0, 0, clevis_inner_w/2 - 5.2])
                hex_nut(10.3, 6.0);
        }

        translate([0, pivot_y - clevis_arc_r, 0])
        rotate([0, 90, 0]) {
            cylinder(d = 6.4, h = clevis_inner_w + 10, center=true);
            translate([0, 0, clevis_inner_w/2 - 5.2])
                hex_nut(10.3, 6.0);
        }
    }
}

gopro_prong_t = 3.0;
gopro_gap = 3.2;
gopro_pitch = gopro_prong_t + gopro_gap;
gopro_ear_r = 7.5;
gopro_clear_h = 16.0;

module gopro_single_prong(h_to_axis) {
    rotate([0, 90, 0])
    linear_extrude(height = gopro_prong_t, center = true)
        hull() {
            translate([0, 0]) square([0.1, 18.0], center = true);
            translate([-h_to_axis, 0]) circle(r = gopro_ear_r);
        }
}

module gopro_box_adapter_3prong() {
    plate_w = 64.0;
    plate_l = 64.0;
    plate_t = 6.0;
    axis_z = plate_t + gopro_clear_h;
    nut_boss_t = 4.2;

    difference() {
        union() {
            linear_extrude(height = plate_t)
                rrect2d(plate_w, plate_l, 7.0, 0);
            translate([0, 0, plate_t - 0.1])
            linear_extrude(height = 4.5)
                rrect2d(3 * gopro_prong_t + 2 * gopro_gap + nut_boss_t + 6.0, 22.0, 3.0, 0);
            for (i = [-1, 0, 1]) {
                translate([i * gopro_pitch, 0, plate_t - 0.1])
                    gopro_single_prong(gopro_clear_h + 0.1);
            }
            translate([gopro_pitch + gopro_prong_t/2 + nut_boss_t/2 - 0.1, 0, axis_z])
            rotate([0, 90, 0])
                cylinder(r = gopro_ear_r, h = nut_boss_t + 0.2, center = true);
            translate([gopro_pitch + gopro_prong_t/2 + nut_boss_t/2 - 0.1, 0, plate_t - 0.1])
            rotate([0, 90, 0])
            linear_extrude(height = nut_boss_t + 0.2, center = true)
                hull() {
                    translate([0, 0]) square([0.1, 18.0], center = true);
                    translate([-(gopro_clear_h + 0.1), 0]) circle(r = gopro_ear_r);
                }
        }
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * mount_bolt_pitch/2, sy * mount_bolt_pitch/2, -1])
                cylinder(d = 5.5, h = plate_t + 3);
        }
        translate([0, 0, axis_z])
        rotate([0, 90, 0])
            cylinder(d = 5.3, h = 40, center = true);
        translate([gopro_pitch + gopro_prong_t/2 + nut_boss_t - 1.9, 0, axis_z])
        rotate([0, 90, 0])
            cylinder(d = 8.3 / cos(30), h = 4.4, $fn = 6, center = true);
    }
}

module gopro_sigma40_foot_2prong(rot_z = 0) {
    axis_z = foot_t + gopro_clear_h;

    difference() {
        union() {
            linear_extrude(height = foot_t)
                rrect2d(foot_w, foot_l, 7.0, 0);
            rotate([0, 0, rot_z]) {
                translate([0, 0, foot_t - 0.1])
                linear_extrude(height = 4.5)
                    rrect2d(2 * gopro_prong_t + gopro_gap + 8.0, 22.0, 3.0, 0);
                for (sx = [-1, 1]) {
                    translate([sx * gopro_pitch/2, 0, foot_t - 0.1])
                        gopro_single_prong(gopro_clear_h + 0.1);
                }
            }
        }
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 20.0, sy * 20.0, -1])
            rotate([0, 0, 90])
            linear_extrude(height = foot_t + 3)
                slot2d(8.5, 6.0);
        }
        for (sx = [-1, 1]) {
            translate([sx * 30.5, 0, -1])
                cylinder(d = 8.5, h = foot_t + 3);
        }
        rotate([0, 0, rot_z])
        translate([0, 0, axis_z])
        rotate([0, 90, 0])
            cylinder(d = 5.3, h = 40, center = true);
    }
}

// ============================================================================
// GHOST REFERENCE COMPONENTS (V2 — iDrive + LCD + Arduino + Controls!)
// ============================================================================

module ghost_idrive() {
    ear_top_z = box_h - idrive_ear_drop;
    ear_bot_z = ear_top_z - 4.5;

    translate([left_col_x, idrive_center_y, 0]) {
        color([0.16, 0.16, 0.18])
        translate([0, 0, ear_top_z])
        linear_extrude(height = 13.0)
            idrive_cutout_2d(extra = -1.2);

        color([0.78, 0.78, 0.82])
        translate([0, 0, ear_top_z + 13.0])
            cylinder(d = 60.5, h = 3.5);

        color([0.65, 0.65, 0.70])
        translate([0, 0, ear_top_z + 16.5])
            cylinder(d = 43.0, h = 19.0);
        color([0.12, 0.12, 0.14])
        translate([0, 0, ear_top_z + 35.0])
            cylinder(d = 38.0, h = 1.5);

        color([0.18, 0.18, 0.20])
        for (pt = [[idrive_top_hole_x,       idrive_top_hole_y],
                   [idrive_bot_left_back_x,  idrive_bot_hole_y],
                   [idrive_bot_right_back_x, idrive_bot_hole_y]]) {
            translate([pt[0], pt[1], ear_bot_z])
            difference() {
                cylinder(d = 14.0, h = 4.5);
                translate([0, 0, -1]) cylinder(d = 6.2, h = 6.5);
            }
        }

        color([0.14, 0.14, 0.16])
        translate([-33.0, -37.0, ear_bot_z - 14.0])
            cube([66.0, 74.0, 14.0]);

        color([0.72, 0.73, 0.76])
        translate([-36.0, -37.0, ear_bot_z - 27.0])
            cube([72.0, 74.0, 13.0]);
    }
}

module ghost_lcd1602() {
    pcb_front_z = box_h - lcd_bezel_depth - lcd_recess;
    translate([left_col_x, 0, 0]) {
        color([0.12, 0.55, 0.22])
        translate([-lcd_pcb_w/2, lcd_center_y - lcd_pcb_h/2, pcb_front_z - 1.6])
            cube([lcd_pcb_w, lcd_pcb_h, 1.6]);
        color([0.10, 0.10, 0.12])
        translate([-71.2/2, lcd_center_y - 24.2/2, pcb_front_z])
            cube([71.2, 24.2, 8.5]);
        color([0.08, 0.28, 0.65])
        translate([-64.5/2, lcd_center_y - 14.5/2, pcb_front_z + 8.1])
            cube([64.5, 14.5, 0.6]);
        color([0.15, 0.15, 0.18])
        translate([-24.0, lcd_center_y - 2.0, pcb_front_z - 1.6 - 11.0])
            cube([42.0, 19.0, 11.0]);
    }
}

module ghost_arduino_can() {
    z0 = floor_t + uno_standoff_h;
    translate([left_col_x, 0, 0]) {
        color([0.05, 0.38, 0.68])
        translate([-uno_w/2, uno_front_y - uno_l, z0])
            cube([uno_w, uno_l, 1.6]);
        color([0.78, 0.78, 0.80])
        translate([11.4 - 6.0, uno_front_y - 12.0, z0 + 1.6])
            cube([12.0, 16.0, 10.9]);
        color([0.12, 0.12, 0.14])
        translate([-19.08 - 4.5, uno_front_y - 12.0, z0 + 1.6])
            cube([9.0, 14.0, 11.0]);
        color([0.14, 0.14, 0.16])
        translate([-uno_w/2, uno_front_y - uno_l + 6.0, z0 + 13.0])
            cube([uno_w, uno_l - 6.0, 1.6]);
        color([0.76, 0.76, 0.80])
        translate([8.0 - 15.5, uno_front_y - 12.0, z0 + 14.6])
            cube([31.0, 18.0, 12.5]);
    }
}

module ghost_toggle_cover(x, y) {
    translate([x, y, 0]) {
        // Internal toggle body
        color([0.18, 0.18, 0.22])
        translate([-7.0, -14.0, face_z_bot - 19.0])
            cube([14.0, 28.0, 19.0]);
        // Base mounting plate + nut
        color([0.78, 0.78, 0.82])
        translate([0, 0, box_h])
            cylinder(d = 15.0, h = 2.0, $fn = 6);
        // Red missile flip cover
        color([0.88, 0.12, 0.14])
        translate([-8.5, -10.0, box_h + 0.5])
            cube([17.0, 26.0, 17.5]);
    }
}

module ghost_toggle_chrome(x, y) {
    translate([x, y, 0]) {
        color([0.18, 0.18, 0.22])
        translate([-7.0, -14.0, face_z_bot - 19.0])
            cube([14.0, 28.0, 19.0]);
        color([0.82, 0.84, 0.88])
        translate([0, 0, box_h]) {
            cylinder(d = 15.0, h = 2.5, $fn = 6);
            cylinder(d = 10.5, h = 6.0);
            translate([0, 0, 5.5])
            rotate([-18, 0, 0])
                cylinder(d1 = 3.2, d2 = 5.4, h = 15.0);
        }
    }
}

module ghost_encoder_knob(x, y, cap_color) {
    translate([x, y, 0]) {
        // Internal EC11 encoder body
        color([0.12, 0.45, 0.25])
        translate([-6.2, -6.5, face_z_bot - 7.0])
            cube([12.4, 13.0, 7.0]);
        // Shaft collar + M7 nut
        color([0.78, 0.78, 0.82])
        translate([0, 0, box_h])
            cylinder(d = 11.0, h = 2.5, $fn = 6);
        // Knurled dark aluminum knob (19mm OD x 15mm tall)
        color([0.16, 0.17, 0.20])
        translate([0, 0, box_h + 2.5])
            cylinder(d = 19.0, h = 14.0);
        // Colored top cap insert
        color(cap_color)
        translate([0, 0, box_h + 16.0])
            cylinder(d = 14.5, h = 1.2);
    }
}

module ghost_push_button(x, y, body_d, cap_d, cap_color, cap_h=5.5) {
    translate([x, y, 0]) {
        // Internal switch body
        color([0.15, 0.15, 0.18])
        translate([0, 0, face_z_bot - 20.0])
            cylinder(d = body_d, h = 20.0);
        // Outer metallic bezel nut
        color([0.72, 0.74, 0.78])
        translate([0, 0, box_h])
            cylinder(d = cap_d + 3.5, h = 2.8);
        // Colored plunger cap
        color(cap_color)
        translate([0, 0, box_h + 2.5])
            cylinder(d = cap_d, h = cap_h);
    }
}

module ghost_controls_v2() {
    // Row 1: Toggle switches
    ghost_toggle_cover(wing_col_1_x, 93.0);
    ghost_toggle_chrome(wing_col_2_x, 93.0);

    // Row 2: 2x Rotary encoders (Brake Bias, TC)
    ghost_encoder_knob(wing_col_1_x, 46.0, [0.15, 0.55, 0.95]); // Blue cap
    ghost_encoder_knob(wing_col_2_x, 46.0, [0.95, 0.65, 0.10]); // Amber cap

    // Row 3: 3rd Encoder + Large 16mm Red Start Button
    ghost_encoder_knob(wing_col_1_x, 4.0, [0.10, 0.80, 0.75]);  // Cyan cap
    ghost_push_button(wing_col_2_x, 4.0, 15.5, 16.5, [0.90, 0.12, 0.12], 6.5); // Red Start

    // Row 4 & 5: 4x 12mm Motorsport Push Buttons
    ghost_push_button(wing_col_1_x, -34.0, 11.8, 12.0, [0.95, 0.80, 0.10], 5.0); // Yellow (Pit Limiter)
    ghost_push_button(wing_col_2_x, -34.0, 11.8, 12.0, [0.15, 0.50, 0.95], 5.0); // Blue (Lights/Flash)
    ghost_push_button(wing_col_1_x, -66.0, 11.8, 12.0, [0.15, 0.78, 0.35], 5.0); // Green (Radio/Wiper)
    ghost_push_button(wing_col_2_x, -66.0, 11.8, 12.0, [0.92, 0.92, 0.95], 5.0); // White (Camera/Tow)
}

module ghost_sigma_40120() {
    color([0.72, 0.74, 0.78, 0.65])
    difference() {
        translate([-60, -120, -40])
            cube([120, 240, 40]);
        for (sx = [-20, 20, 60]) {
            translate([sx - 4, -121, -11])
                cube([8, 242, 12]);
        }
    }
}

// ============================================================================
// FULL ASSEMBLY BUILDER
// ============================================================================

module full_assembly(show_components=false, explode=0, tilt=preview_tilt_deg) {
    pivot_y_world = mount_center_y + 12.0;
    pivot_z_world = -clevis_pivot_h;

    translate([0, mount_center_y, pivot_z_world - explode * 0.8]) {
        color([0.22, 0.24, 0.28])
            sigma40_profile_foot_local();
        if (show_components) {
            translate([0, 0, -clevis_pivot_h])
                ghost_sigma_40120();
        }
    }

    translate([0, pivot_y_world, pivot_z_world])
    rotate([tilt, 0, 0])
    translate([0, -pivot_y_world, -pivot_z_world]) {
        color([0.30, 0.34, 0.40])
        translate([0, mount_center_y, -explode * 0.4])
            tilt_clevis_box_local();

        color([0.18, 0.20, 0.24])
            bottom_housing_final();

        if (show_components) {
            ghost_arduino_can();
            translate([0, 0, explode * 0.6]) ghost_idrive();
            translate([0, 0, explode * 0.8]) ghost_lcd1602();
            translate([0, 0, explode * 1.2]) ghost_controls_v2();
        }

        color([0.26, 0.29, 0.34])
        translate([0, 0, explode * 1.2])
            top_faceplate_clean();
    }
}

// ============================================================================
// DISPATCHER
// ============================================================================

if (part == "faceplate") {
    translate([0, -box_mid_y, box_h])
    rotate([180, 0, 0])
        top_faceplate_clean();
}
else if (part == "housing") {
    translate([0, -box_mid_y, 0])
        bottom_housing_final();
}
else if (part == "clevis_box") {
    rotate([180, 0, 0])
        tilt_clevis_box_local();
}
else if (part == "sigma40_foot") {
    translate([0, 0, clevis_pivot_h])
        sigma40_profile_foot_local();
}
else if (part == "gopro_box_3prong") {
    gopro_box_adapter_3prong();
}
else if (part == "gopro_foot_2prong") {
    gopro_sigma40_foot_2prong(rot_z = 0);
}
else if (part == "gopro_foot_2prong_90deg") {
    gopro_sigma40_foot_2prong(rot_z = 90);
}
else if (part == "gopro_assembly") {
    axis_z_foot = foot_t + gopro_clear_h;
    color([0.22, 0.25, 0.30])
        gopro_sigma40_foot_2prong();
    translate([0, 0, axis_z_foot])
    rotate([preview_tilt_deg, 0, 0])
    translate([0, 0, 6.0 + gopro_clear_h])
    rotate([180, 0, 0])
    color([0.34, 0.38, 0.45])
        gopro_box_adapter_3prong();
}
else if (part == "assembly") {
    full_assembly(show_components=false, explode=0, tilt=preview_tilt_deg);
}
else if (part == "assembly_with_components") {
    full_assembly(show_components=true, explode=0, tilt=preview_tilt_deg);
}
else if (part == "front_preview") {
    full_assembly(show_components=true, explode=0, tilt=0);
}
else if (part == "exploded") {
    full_assembly(show_components=true, explode=45, tilt=preview_tilt_deg);
}
else if (part == "section_yz") {
    difference() {
        union() {
            color([0.18, 0.20, 0.24]) bottom_housing_final();
            color([0.28, 0.32, 0.38]) top_faceplate_clean();
            color([0.32, 0.36, 0.42]) translate([0, mount_center_y, 0]) tilt_clevis_box_local();
            color([0.22, 0.24, 0.28]) translate([0, mount_center_y, -clevis_pivot_h]) sigma40_profile_foot_local();
            ghost_idrive();
            ghost_lcd1602();
            ghost_arduino_can();
            ghost_controls_v2();
        }
        translate([-150, -200, -150]) cube([150 + left_col_x, 400, 300]);
    }
}
else if (part == "section_xz") {
    // Transverse cross-section through Y=+4.0 (iDrive knob + EC11 encoder + 16mm Start button!)
    difference() {
        union() {
            color([0.18, 0.20, 0.24]) bottom_housing_final();
            color([0.28, 0.32, 0.38]) top_faceplate_clean();
            ghost_idrive();
            ghost_lcd1602();
            ghost_arduino_can();
            ghost_controls_v2();
        }
        translate([-150, -200, -150]) cube([300, 204.0, 300]);
    }
}

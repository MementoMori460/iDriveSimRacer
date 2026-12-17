// ============================================================================
// BMW iDrive (6582 9286699-03) + 16x2 I2C LCD + Arduino Uno / CAN-BUS Shield
// Simrig Button Box & 40120 Sigma Profile Adjustable Driver-Facing Mount
// ============================================================================
// Units: millimeters (mm)
// Print orientation: Each individual STL part is auto-oriented for ZERO supports.
//
// Select what to render/export via `part`:
//   "faceplate"                -> Part 1: Top Faceplate / Bezel (prints face-down)
//   "housing"                  -> Part 2: Bottom Electronics Housing (prints flat)
//   "clevis_box"               -> Part 3: Enclosure Tilt Clevis (prints on side)
//   "sigma40_foot"             -> Part 4: 40120/4080/4040 Profile Foot (prints flat)
//   "assembly"                 -> Full assembled enclosure + mount (no ghost parts)
//   "assembly_with_components" -> Full assembly + ghost iDrive, LCD, Arduino, 40120
//   "section_yz"               -> Longitudinal cross-section (Y-Z plane, X=0)
//   "section_xz"               -> Transverse cross-section (X-Z plane, Y=0)
//   "exploded"                 -> Exploded assembly view for assembly guide
// ============================================================================

/* [Export / View Selection] */
part = "assembly_with_components"; // [faceplate, housing, clevis_box, sigma40_foot, gopro_box_3prong, gopro_foot_2prong, gopro_foot_2prong_90deg, gopro_assembly, assembly, assembly_with_components, section_yz, section_xz, exploded]
preview_tilt_deg = 25; // [0:1:35] Driver-facing tilt angle for assembly previews

/* [Fastener & Tolerance Settings] */
use_heatset_inserts = false; // true = 4.2mm bores for M3 inserts; false = 2.9mm direct M3 / M3 nut traps
fit_clearance = 0.30;        // General FDM slip-fit tolerance
$fn = 72;

/* [Enclosure Outer Dimensions] */
box_w = 112.0;        // Outer width (X: -56 to +56)
box_y_min = -88.0;    // Bottom outer edge (Y, MEDIA/MENU/TEL end)
box_y_max = 126.0;    // Top outer edge (Y, LCD / Arduino I/O end)
box_l = box_y_max - box_y_min; // 214.0 mm total length (fits 220x220 bed cleanly!)
box_h = 72.0;         // Total outer height (Z: 0 to 72)
wall_t = 4.0;         // Perimeter wall thickness
floor_t = 4.0;        // Bottom floor thickness
face_t = 3.5;         // Top faceplate deck thickness
corner_r = 10.0;      // Outer vertical corner fillet radius
top_chamfer = 2.5;    // Outer 45-deg top bezel chamfer
lip_depth = 4.0;      // Faceplate internal alignment lip depth
lip_t = 2.2;          // Faceplate internal alignment lip thickness

/* [BMW iDrive 6582 9286699-03 Dimensions — RIGHT-SIDE-UP (TEL/MENU/MEDIA at +Y Top, OPTION/BACK at -Y Bottom)] */
// Calibrated directly against real test-print photos (fit_back_grid, fit_side_zoom, fit_front_zoom)!
idrive_center_y = -10.0;        // Shifted -10mm so top single ear (+64mm) clears LCD PCB (+75mm) cleanly!
idrive_cutout_top_y = 64.2;     // Distance from knob center to TOP (TEL/MENU/MEDIA) rim
idrive_cutout_bot_y = -43.8;    // Distance from knob center to BOTTOM (OPTION/BACK) rim (trimmed 1.7mm gap!)
idrive_w_top = 54.5;            // Width at TOP (TEL/MEDIA) corners
idrive_w_mid = 59.5;            // Width at TOP-MID (NAV/RADIO) waist
idrive_w_ring = 64.0;           // Diameter at silver ring (smooth 1.5mm reveal around 60.5mm ring)
idrive_w_bot = 49.0;            // Width at BOTTOM (OPTION/BACK) end
idrive_ear_drop = 10.0;         // Faceplate top -> ear top = 10.0mm (buttons sit +3mm proud like OEM BMW!)
// Exact verified 3-ear coordinates relative to knob center (0, 0) measured on real v3 print!
// NOTE: BMW 6582 9286699-03 bottom ears are intentionally asymmetric (poka-yoke): +24.0mm and -21.6mm in front CAD X!
// (Viewed from BACK with LCD at top: left ear = +X = +24.0mm, right ear = -X = -21.6mm)
idrive_top_hole_x = 0.0;        // 1 TOP (TEL/MENU/MEDIA) ear X
idrive_top_hole_y = 70.8;       // 1 TOP ear Y (moved -3.2mm down from 74.0 -> dead center!)
idrive_bot_left_back_x = 24.0;  // Bottom-LEFT ear in back view (+X in front CAD)
idrive_bot_right_back_x = -21.6;// Bottom-RIGHT ear in back view (-X in front CAD, moved 2.4mm inward/left in back view!)
idrive_bot_hole_y = -53.2;      // Both BOTTOM ears Y (moved +2.3mm up from -55.5 -> dead center!)
idrive_boss_od = 11.0;          // Wide sturdy standoff OD for BMW 6.2mm grommet ears

/* [16x2 (1602A) I2C LCD Screen Dimensions] */
lcd_center_y = 93.0;            // Cleanly above flipped iDrive top single ear (+64mm boss vs +75mm LCD PCB!)
lcd_pcb_w = 80.0;
lcd_pcb_h = 36.0;
lcd_hole_dx = 75.0;             // 75.0 mm horizontal hole pitch
lcd_hole_dy = 31.0;             // 31.0 mm vertical hole pitch
lcd_bezel_w = 72.0;             // 71.2mm black frame + 0.8mm clearance
lcd_bezel_h = 24.8;             // 24.2mm black frame + 0.6mm clearance
lcd_bezel_depth = 8.5;          // Height of black metal frame above LCD PCB front
lcd_recess = 0.5;               // Slight protective recess behind top face

/* [Arduino Uno R3 + Seeed CAN-BUS Shield V2 Dimensions] */
uno_l = 68.6;                   // Length along Y
uno_w = 53.4;                   // Width along X
uno_standoff_h = 5.0;           // Height above inner floor (Z_pcb = floor_t + 5.0 = 9.0)
uno_front_y = box_y_max - wall_t - 1.5; // +110.5 mm (USB/DC/DB9 face +Y rear wall)
// Official Uno R3 holes relative to front-left corner (u=from USB/DC edge, v=from DC side)
uno_holes_uv = [
    [13.97,  2.54],
    [15.24, 50.80],
    [66.04,  7.62],
    [66.04, 35.56]
];

/* [40120 / 40-Series Sigma Profile Tilt Mount Parameters] */
mount_center_y = -15.0;         // Bottom 48x48 M5 mount center (clears profile at full 35 deg!)
side_mount_y = -32.0;           // Left & Right side 48x48 M5 mount center Y (between corner & mid columns)
side_mount_z = 34.5;            // Left & Right side 48x48 M5 mount center Z (10.5..58.5 mm, clears floor & lip)
mount_bolt_pitch = 48.0;        // 48x48 mm square M5 pattern on bottom + left + right faces!
clevis_inner_w = 24.0;          // Central foot block width (clears 40mm-pitch M8 profile slots cleanly!)
clevis_ear_t = 6.5;             // Each box-side clevis ear thickness
clevis_pivot_h = 36.0;          // Distance from base face to pivot center on each half (72mm total standoff)
clevis_arc_r = 24.0;            // Locking bolt distance from pivot center
clevis_max_tilt = 35.0;         // Max driver-facing tilt angle (degrees)
foot_w = 80.0;                  // 40120/4080/4040 universal foot (4x slots at +/-20 + 2x single-slot holes at +/-30.5)
foot_l = 70.0;                  // Plate length along profile
foot_t = 8.0;                   // Heavy-duty base plate thickness

// Derived helpers
m3_bore = use_heatset_inserts ? 4.2 : 2.9;
m4_idrive_bore = use_heatset_inserts ? 4.2 : 3.2; // M3 insert or M3.5/M4 screw (or M3+washer)
box_mid_y = (box_y_min + box_y_max) / 2;
face_z_bot = box_h - face_t;    // 68.5 mm

// Perimeter M3 fastening boss coordinates (6 points, verified collision-free)
perim_screws = [
    [-47.5, box_y_min + 9.0],
    [ 47.5, box_y_min + 9.0],
    [-47.5,  14.0],
    [ 47.5,  14.0],
    [-47.5, box_y_max - 9.0],
    [ 47.5, box_y_max - 9.0]
];

// ============================================================================
// UTILITY 2D / 3D PRIMITIVES
// ============================================================================

module rrect2d(w, l, r, y_mid=0) {
    translate([0, y_mid])
    offset(r=r) offset(delta=-r)
        square([w, l], center=true);
}

// Smooth convex BMW iDrive opening — RIGHT-SIDE-UP (ZERO inward notches so controller inserts cleanly from behind!)
// Centered at local (0, 0) = knob center; caller translates to Y = idrive_center_y
module idrive_cutout_2d(extra=0) {
    offset(r = extra)
    hull() {
        // 1. Silver ring widest circular contour centered at knob (0, 0)
        circle(d = idrive_w_ring);

        // 2. UPPER (+Y) NAV/RADIO -> TEL/MENU/MEDIA rounded contour
        translate([-(idrive_w_mid/2 - 6), 24]) circle(r = 6);
        translate([ (idrive_w_mid/2 - 6), 24]) circle(r = 6);
        translate([-(idrive_w_top/2 - 7), idrive_cutout_top_y - 8]) circle(r = 7);
        translate([ (idrive_w_top/2 - 7), idrive_cutout_top_y - 8]) circle(r = 7);
        translate([0, idrive_cutout_top_y - 10])
            scale([1.0, 0.42]) circle(r = idrive_w_top/2 - 1.0);

        // 3. LOWER (-Y) OPTION/BACK rounded contour
        translate([-(idrive_w_bot/2 - 7), idrive_cutout_bot_y + 7]) circle(r = 7);
        translate([ (idrive_w_bot/2 - 7), idrive_cutout_bot_y + 7]) circle(r = 7);
        translate([0, idrive_cutout_bot_y + 10])
            scale([1.0, 0.42]) circle(r = idrive_w_bot/2 + 0.5);
    }
}

module hex_nut(af, h) {
    // Circumscribed cylinder for hex nut (across flats = af)
    cylinder(d = af / cos(30), h = h, $fn = 6);
}

module slot2d(d, len) {
    hull() {
        translate([-len/2, 0]) circle(d=d);
        translate([ len/2, 0]) circle(d=d);
    }
}

// ============================================================================
// PART 1: TOP FACEPLATE / BEZEL
// Coordinates in assembly space (Z from face_z_bot-lip_depth to box_h)
// ============================================================================

module top_faceplate() {
    difference() {
        union() {
            // Main outer top plate with sleek 45-degree perimeter chamfer
            translate([0, 0, face_z_bot])
            hull() {
                linear_extrude(height = face_t - top_chamfer)
                    rrect2d(box_w, box_l, corner_r, box_mid_y);
                translate([0, 0, face_t - 0.01])
                linear_extrude(height = 0.01)
                    rrect2d(box_w - 2*top_chamfer, box_l - 2*top_chamfer,
                            max(2, corner_r - top_chamfer), box_mid_y);
            }

            // Internal alignment lip stepping down into housing opening
            // (cut away cleanly around the 6 perimeter screw bosses + rear cable notch)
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
                // Relief around the 6 housing corner/side boss columns
                for (p = perim_screws) {
                    translate([p[0], p[1], -1])
                        cylinder(d = 12.0, h = lip_depth + 3);
                }
            }

            // NOTE: Internal stiffening skirt REMOVED so iDrive body seats flush up against underside for proud OEM button height!

            // 3x BMW iDrive Mounting Standoffs (RIGHT-SIDE-UP, verified exact asymmetric coordinates on v3 print!)
            // Drop = idrive_ear_drop - face_t = 10.0 - 3.5 = 6.5 mm below faceplate underside
            idrive_standoff_h = idrive_ear_drop - face_t; // 6.5 mm
            idrive_pts = [
                [idrive_top_hole_x,       idrive_center_y + idrive_top_hole_y],
                [idrive_bot_left_back_x,  idrive_center_y + idrive_bot_hole_y],
                [idrive_bot_right_back_x, idrive_center_y + idrive_bot_hole_y]
            ];
            for (pt = idrive_pts) {
                translate([pt[0], pt[1], face_z_bot - idrive_standoff_h]) {
                    cylinder(d = idrive_boss_od, h = idrive_standoff_h + 0.5);
                    // Gusset base collar against faceplate underside for strength
                    translate([0, 0, idrive_standoff_h - 2.5])
                        cylinder(d1 = idrive_boss_od, d2 = idrive_boss_od + 3.0, h = 2.7);
                }
            }

            // 4x 1602 LCD Mounting Standoffs
            // LCD bezel is 8.5mm tall above PCB; recessed 0.5mm from top face -> PCB front at box_h - 9.0
            lcd_standoff_h = (lcd_bezel_depth + lcd_recess) - face_t; // 5.5 mm below faceplate underside
            for (sx = [-1, 1], sy = [-1, 1]) {
                translate([sx * lcd_hole_dx/2, lcd_center_y + sy * lcd_hole_dy/2,
                           face_z_bot - lcd_standoff_h])
                    cylinder(d = 6.8, h = lcd_standoff_h + 0.5);
            }

            // Subtle light-bleed surround rib around LCD bezel (flush with bezel perimeter, clears PCB tabs)
            translate([0, lcd_center_y, face_z_bot - 2.0])
            linear_extrude(height = 2.5)
                difference() {
                    square([lcd_bezel_w + 3.0, lcd_bezel_h + 3.0], center=true);
                    square([lcd_bezel_w, lcd_bezel_h], center=true);
                }
        }

        // --- CUTOUTS ---
        // 1. BMW iDrive contoured opening (RIGHT-SIDE-UP at Y = idrive_center_y)
        //    Includes 1.2mm front aesthetic bevel AND 1.5mm underside clearance bevel so buttons rise +3mm proud!
        translate([0, idrive_center_y, face_z_bot - 2])
        linear_extrude(height = face_t + 4)
            idrive_cutout_2d(extra = 0.0);
        // Front aesthetic bevel around iDrive opening
        translate([0, idrive_center_y, box_h - 1.2])
        hull() {
            linear_extrude(height = 0.01)
                idrive_cutout_2d(extra = 0.0);
            translate([0, 0, 1.3])
            linear_extrude(height = 0.01)
                idrive_cutout_2d(extra = 1.3);
        }
        // Underside 1.5mm clearance relief so the iDrive factory shoulder never catches on the 3.5mm deck!
        translate([0, idrive_center_y, face_z_bot - 0.1])
        hull() {
            linear_extrude(height = 0.01)
                idrive_cutout_2d(extra = 1.8);
            translate([0, 0, 1.6])
            linear_extrude(height = 0.01)
                idrive_cutout_2d(extra = 0.0);
        }

        // 2. 1602 LCD viewing window with crisp 1.5mm 45-deg front bevel
        translate([0, lcd_center_y, face_z_bot - 5])
        linear_extrude(height = face_t + 7)
            offset(r=1.0) offset(delta=-1.0)
                square([lcd_bezel_w, lcd_bezel_h], center=true);
        translate([0, lcd_center_y, box_h - 1.5])
        hull() {
            linear_extrude(height = 0.01)
                offset(r=1.0) offset(delta=-1.0)
                    square([lcd_bezel_w, lcd_bezel_h], center=true);
            translate([0, 0, 1.6])
            linear_extrude(height = 0.01)
                offset(r=1.5) offset(delta=-1.5)
                    square([lcd_bezel_w + 3.0, lcd_bezel_h + 3.0], center=true);
        }

        // 3. Screw pilot bores in 3x iDrive standoffs (blind, leaves 1.8mm solid front face!)
        idrive_standoff_h2 = idrive_ear_drop - face_t;
        for (pt = [[idrive_top_hole_x,       idrive_center_y + idrive_top_hole_y],
                   [idrive_bot_left_back_x,  idrive_center_y + idrive_bot_hole_y],
                   [idrive_bot_right_back_x, idrive_center_y + idrive_bot_hole_y]]) {
            translate([pt[0], pt[1], face_z_bot - idrive_standoff_h2 - 0.5])
                cylinder(d = m4_idrive_bore, h = idrive_standoff_h2 + 2.2);
        }

        // 4. Screw pilot bores in 4x LCD standoffs (blind, 1.5mm wall left to front face)
        lcd_standoff_h2 = (lcd_bezel_depth + lcd_recess) - face_t;
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * lcd_hole_dx/2, lcd_center_y + sy * lcd_hole_dy/2,
                       face_z_bot - lcd_standoff_h2 - 0.5])
                cylinder(d = m3_bore, h = lcd_standoff_h2 + 1.5);
        }

        // 5. 6x Perimeter M3 SHCS through-holes + recessed counterbores
        for (p = perim_screws) {
            translate([p[0], p[1], face_z_bot - 2])
                cylinder(d = 3.4, h = face_t + 4);
            // Counterbore for M3 socket-head cap screw (OD 5.5mm -> 6.2mm bore, 1.8mm deep)
            translate([p[0], p[1], box_h - 1.8])
                cylinder(d = 6.2, h = 2.5);
        }
    }
}

// ============================================================================
// PART 2: BOTTOM ELECTRONICS HOUSING
// Coordinates in assembly space (Z from 0 to face_z_bot)
// ============================================================================

module bottom_housing() {
    difference() {
        union() {
            // Main outer shell with subtle 1.5mm bottom chamfer (elephants-foot proof!)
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

        // --- REAR (+Y) I/O CUTOUTS (Arduino Uno USB-B, DC Jack, CAN-BUS DB9 + Drop-In Cable Slot) ---
        // 1. DC Barrel Jack cutout (center X = -19.08 mm)
        translate([-19.08, box_y_max - wall_t/2, floor_t + uno_standoff_h + 1.0])
        rotate([90, 0, 0])
        linear_extrude(height = wall_t + 6, center=true)
            offset(r=1.5) offset(delta=-1.5)
                translate([0, 7.0]) square([13.0, 14.0], center=true);

        // 2. Unified USB-B + CAN-BUS DB9 cutout (X = -8.5 to +25.5 mm, Z = 10 to 39 mm)
        // Includes 45-deg top arch bevel for clean support-free bridging!
        translate([8.5, box_y_max - wall_t/2, 0])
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

        // 3. Drop-in auxiliary cable grommet U-slot (X = +36.0 mm, opens cleanly to top seam!)
        // Allows passing pre-crimped 4-pin iDrive / I2C / 12V wires if Arduino is relocated!
        translate([36.0, box_y_max - wall_t/2, 0])
        rotate([90, 0, 0])
        linear_extrude(height = wall_t + 6, center=true)
            hull() {
                translate([0, face_z_bot - 14.0]) circle(d = 10.0);
                translate([0, face_z_bot + 2.0]) square([10.0, 4.0], center=true);
            }

        // --- SIDE COOLING LOUVERS (Left & Right lower walls, motorsport style) ---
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

    // --- INTERNAL FEATURES ADDED BACK (Standoffs, Perimeter Bosses, M5 Mount Bosses) ---

    // 1. 6x Perimeter M3 Fastening Columns (full height with M3 screw bore + side hex-nut trap!)
    for (p = perim_screws) {
        difference() {
            union() {
                // Full-height column anchored into the side walls
                translate([p[0], p[1], floor_t - 0.5])
                    cylinder(d = 10.5, h = face_z_bot - floor_t + 0.5);
                // Bridge rib tying column solidly into nearest outer wall
                translate([p[0] > 0 ? box_w/2 - wall_t - 5 : -box_w/2 + wall_t,
                           p[1] - 4.0, floor_t - 0.5])
                    cube([5.5, 8.0, face_z_bot - floor_t + 0.5]);
            }
            // M3 screw clearance/thread bore from top (18mm deep)
            translate([p[0], p[1], face_z_bot - 18.0])
                cylinder(d = use_heatset_inserts ? 4.2 : 3.3, h = 19.0);
            // Side-inserted M3 hex nut trap (at 9mm below top seam) when not using heat-set inserts
            if (!use_heatset_inserts) {
                translate([p[0], p[1], face_z_bot - 11.5])
                hull() {
                    hex_nut(5.7, 2.7);
                    translate([p[0] > 0 ? -7.0 : 7.0, 0, 0])
                        hex_nut(5.7, 2.7);
                }
            }
        }
    }

    // 2. 4x Arduino Uno R3 Mounting Standoffs (5mm tall, exact official coordinates)
    for (uv = uno_holes_uv) {
        ux = uv[1] - uno_w/2;
        uy = uno_front_y - uv[0];
        difference() {
            translate([ux, uy, floor_t - 0.5]) {
                cylinder(d = 6.2, h = uno_standoff_h + 0.5);
                // Base fillet collar
                cylinder(d1 = 8.4, d2 = 6.2, h = 2.0);
            }
            translate([ux, uy, floor_t + 0.5])
                cylinder(d = m3_bore, h = uno_standoff_h + 1.0);
        }
    }

    // 3. Rear 40x40 mm M5 Mounting Pattern Bosses (Internal floor reinforcement + M5 hex nut traps)
    // Plus 2x Floor Stiffening Ribs transferring simrig button forces across the floor!
    difference() {
        union() {
            // Reinforcing pad around the 48x48 M5 bolt grid (Z = floor_t to floor_t + 4.5 = 8.5mm)
            translate([0, mount_center_y, floor_t - 0.5])
            linear_extrude(height = 5.0)
                rrect2d(62.0, 62.0, 7.0, 0);
            // Longitudinal stiffening ribs
            for (sx = [-1, 1]) {
                translate([sx * 24.0 - 2.0, mount_center_y - 45.0, floor_t - 0.5])
                    cube([4.0, 80.0, 4.5]);
            }
        }
        // Cut 4x M5 through holes + internal captured M5 hex nut traps (AF 8.2mm, depth 4.5mm)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * mount_bolt_pitch/2, mount_center_y + sy * mount_bolt_pitch/2, -1]) {
                cylinder(d = 5.5, h = 12.0);
                translate([0, 0, floor_t + 0.8])
                    hex_nut(8.3, 5.5);
            }
        }
    }
    // 4. Left & Right Side 48x48 mm M5 Mounting Pads (Support-free 45-deg internal ramp + captured M5 hex nuts!)
    // Allows bolting 03_tilt_clevis_box.stl onto Left, Right, OR Bottom face interchangeably!
    side_pad_t = 5.0;   // Internal pad thickness (total wall+pad = 9.0 mm -> 4.5 mm solid wall + 4.5 mm nut trap)
    side_pad_y = 62.0;  // Span along Y (side_mount_y +/- 31 -> -63 to -1 mm, clears all columns!)
    side_pad_z = 60.0;  // Span along Z (side_mount_z +/- 30 -> 4.5 to 64.5 mm, rests cleanly on floor!)
    for (sx = [-1, 1]) {
        difference() {
            // Support-free internal reinforcement pad (extends down to floor_t so ZERO overhang!)
            translate([sx * (box_w/2 - wall_t - side_pad_t/2 + 0.25),
                       side_mount_y,
                       floor_t + (side_mount_z + 29.0 - floor_t)/2])
                cube([side_pad_t + 0.5, side_pad_y, side_mount_z + 29.0 - floor_t], center=true);

            // 4x M5 through-holes + self-supporting captured M5 hex nut pockets on inside face
            // Note: rotate([0,90,0]) puts hex vertices at +Z and -Z -> 60-deg self-supporting roof, 0 supports!
            for (sy = [-1, 1], sz = [-1, 1]) {
                translate([sx * (box_w/2 - (wall_t + side_pad_t)/2),
                           side_mount_y + sy * mount_bolt_pitch/2,
                           side_mount_z + sz * mount_bolt_pitch/2])
                rotate([0, 90, 0])
                    cylinder(d = 5.5, h = wall_t + side_pad_t + 4.0, center=true);

                // Captured M5 hex nut pocket (4.6 mm deep into inner face of pad, leaves 4.4 mm solid outer wall!)
                translate([sx * (box_w/2 - wall_t - side_pad_t + 2.0),
                           side_mount_y + sy * mount_bolt_pitch/2,
                           side_mount_z + sz * mount_bolt_pitch/2])
                rotate([0, 90, 0])
                    cylinder(d = 8.3 / cos(30), h = 5.2, $fn = 6, center=true);
            }
        }
    }
}

// Re-apply the bottom + left/right 4x M5 through holes cleanly through the outer shell
module bottom_housing_final() {
    difference() {
        bottom_housing();
        // Bottom 4x M5 through holes
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * mount_bolt_pitch/2, mount_center_y + sy * mount_bolt_pitch/2, -1])
                cylinder(d = 5.5, h = floor_t + 2.0);
        }
        // Left & Right side 4x M5 through holes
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
// PART 3: ENCLOSURE-SIDE TILT CLEVIS BRACKET (0 - 35 deg locking arc)
// Local origin: Z=0 is mating face against bottom of enclosure; extends in -Z
// ============================================================================

module tilt_clevis_box_local() {
    plate_w = 64.0;
    plate_l = 64.0;
    plate_t = 6.0;
    ear_gap = clevis_inner_w + 2 * fit_clearance; // 24.6 mm
    ear_x_off = ear_gap/2 + clevis_ear_t/2;       // 15.55 mm (outer face at 18.8 mm, clears M5 bolts at 24 mm!)
    pivot_y = 12.0;              // Pivot on +Y side so +tilt lifts LCD end UP toward driver!
    pivot_z = -clevis_pivot_h;   // -36.0 mm below box bottom

    difference() {
        union() {
            // Base plate (bolts to 48x48 mm M5 pattern on back of enclosure)
            translate([0, 0, -plate_t])
            linear_extrude(height = plate_t)
                rrect2d(plate_w, plate_l, 7.0, 0);

            // Twin heavy-duty clevis ears with curved arc-slot body (sweeps UP toward box, never hits profile!)
            for (sx = [-1, 1]) {
                translate([sx * ear_x_off, 0, 0])
                rotate([0, 90, 0])
                linear_extrude(height = clevis_ear_t, center=true)
                    hull() {
                        // Anchor footprint against base plate
                        translate([plate_t/2, 0])
                            square([plate_t, plate_l - 12.0], center=true);
                        // Pivot boss at (local_x = clevis_pivot_h -> Z = -36, local_y = +12)
                        translate([clevis_pivot_h, pivot_y])
                            circle(r = 12.0);
                        // Arc sweep from 0 deg to max_tilt around pivot
                        for (a = [0 : 5 : clevis_max_tilt]) {
                            translate([clevis_pivot_h - clevis_arc_r * sin(a),
                                       pivot_y - clevis_arc_r * cos(a)])
                                circle(r = 10.0);
                        }
                    }

                // Clean central triangular gusset between the two M5 bolts (Y = -12 to +12)
                translate([sx * (ear_gap/2 + clevis_ear_t + 2.0), 0, -plate_t - 4.0])
                    cube([4.0, 24.0, 8.0], center=true);
            }
        }

        // 4x M5 through-holes (fully unobstructed wrench/allen access outside ears!)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * mount_bolt_pitch/2, sy * mount_bolt_pitch/2, -plate_t - 2])
                cylinder(d = 5.5, h = plate_t + 4);
        }

        // M6 Pivot through-bore across both ears
        translate([0, pivot_y, pivot_z])
        rotate([0, 90, 0])
            cylinder(d = 6.4, h = 80, center=true);

        // Curved M6 Locking Arc Slot (0 to clevis_max_tilt degrees)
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

// ============================================================================
// PART 4: 40120 / 4080 / 4040 SIGMA PROFILE MOUNTING FOOT
// Local origin: Pivot axis at Z=0! Foot base lies at Z = -clevis_pivot_h
// ============================================================================

module sigma40_profile_foot_local() {
    pivot_y = 12.0;
    base_z = -clevis_pivot_h; // -32.0 mm below pivot axis

    difference() {
        union() {
            // Heavy-duty 40-series sigma profile base plate (88 x 66 x 8 mm)
            translate([0, 0, base_z])
            linear_extrude(height = foot_t)
                rrect2d(foot_w, foot_l, 7.0, 0);

            // Central mating clevis tongue (32.0mm wide, drops cleanly inside Part 3 ears!)
            rotate([0, 90, 0])
            linear_extrude(height = clevis_inner_w, center=true)
                hull() {
                    // Base anchor
                    translate([clevis_pivot_h - foot_t/2, 0])
                        square([foot_t, foot_l - 12.0], center=true);
                    // Pivot bore boss at (0, +12)
                    translate([0, pivot_y])
                        circle(r = 12.0);
                    // Locking bolt bore boss at (0, +12 - 24 = -12)
                    translate([0, pivot_y - clevis_arc_r])
                        circle(r = 10.5);
                }

            // Side gussets reinforcing the central tongue into the 40120 base plate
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

        // --- 40120 / 4080 / 4040 UNIVERSAL T-NUT BOLT SLOTS ---
        // 1. 4x M8/M6 slots at X = +/-20mm (exact 40.0mm adjacent T-slot pitch on 40120/4080 wide face), Y = +/-20mm
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 20.0, sy * 20.0, base_z - 1])
            rotate([0, 0, 90])
            linear_extrude(height = foot_t + 4)
                slot2d(8.5, 6.0);
        }
        // 2. 2x Centerline M8/M6 holes at X = +/-30.5mm, Y = 0 (61mm inline pitch for single 40mm T-slot!)
        // Mounts directly onto the front 40mm face of a vertical 40120 upright so the hinge swivels 0-35 deg toward driver!
        for (sx = [-1, 1]) {
            translate([sx * 30.5, 0, base_z - 1])
                cylinder(d = 8.5, h = foot_t + 4);
        }

        // M6 Pivot through-bore + recessed M6 hex nut pocket on +X side
        translate([0, pivot_y, 0])
        rotate([0, 90, 0]) {
            cylinder(d = 6.4, h = clevis_inner_w + 10, center=true);
            translate([0, 0, clevis_inner_w/2 - 5.2])
                hex_nut(10.3, 6.0);
        }

        // M6 Locking bolt through-bore + recessed M6 hex nut pocket on +X side
        translate([0, pivot_y - clevis_arc_r, 0])
        rotate([0, 90, 0]) {
            cylinder(d = 6.4, h = clevis_inner_w + 10, center=true);
            translate([0, 0, clevis_inner_w/2 - 5.2])
                hex_nut(10.3, 6.0);
        }
    }
}

// ============================================================================
// PART 5 & 6: STANDARD GOPRO 3-PRONG (BOX) & 2-PRONG (40120 PROFILE FOOT)
// Official GoPro spec: 3.0mm prongs, 3.2mm gaps (6.2mm pitch), R=7.5mm, M5 bore
// Compatible with ALL ready-made GoPro arms, 90-deg elbows, and M5 thumbscrews!
// ============================================================================

gopro_prong_t = 3.0;
gopro_gap = 3.2;               // 3.0mm mating prong + 0.2mm FDM clearance
gopro_pitch = gopro_prong_t + gopro_gap; // 6.2 mm center-to-center
gopro_ear_r = 7.5;             // 15.0 mm standard GoPro ear diameter
gopro_clear_h = 16.0;          // Height from top of base plate to M5 axis (clears Ø26mm thumbscrew!)

module gopro_single_prong(h_to_axis) {
    // Prong centered in X (thickness gopro_prong_t), extends from Z=0 up to h_to_axis + ear_r
    rotate([0, 90, 0])
    linear_extrude(height = gopro_prong_t, center = true)
        hull() {
            // Wide reinforced base at Z=0 (local X=0)
            translate([0, 0]) square([0.1, 18.0], center = true);
            // Circular GoPro ear at Z = h_to_axis (local X = -h_to_axis)
            translate([-h_to_axis, 0]) circle(r = gopro_ear_r);
        }
}

// PART 5: GoPro 3-Prong Box Adapter (Bolts to 48x48mm M5 pattern on bottom, left, OR right of box!)
// Built-in standard M5 hex nut pocket on +X outer prong so GoPro thumbscrew threads right in!
module gopro_box_adapter_3prong() {
    plate_w = 64.0;
    plate_l = 64.0;
    plate_t = 6.0;
    axis_z = plate_t + gopro_clear_h; // 22.0 mm from Z=0 print bed
    nut_boss_t = 4.2; // Extra thickness on +X outer prong for captured M5 hex nut (standard GoPro style)

    difference() {
        union() {
            // Base plate (bolts to 48x48 mm M5 pattern on enclosure, rotatable 90 deg!)
            linear_extrude(height = plate_t)
                rrect2d(plate_w, plate_l, 7.0, 0);

            // Reinforced shoulder pedestal under prongs (leaves 9.0mm radial clearance for mating 2-prong!)
            translate([0, 0, plate_t - 0.1])
            linear_extrude(height = 4.5)
                rrect2d(3 * gopro_prong_t + 2 * gopro_gap + nut_boss_t + 6.0, 22.0, 3.0, 0);

            // 3x Standard GoPro Prongs at X = -6.2, 0.0, +6.2 mm
            for (i = [-1, 0, 1]) {
                translate([i * gopro_pitch, 0, plate_t - 0.1])
                    gopro_single_prong(gopro_clear_h + 0.1);
            }

            // Standard GoPro integrated M5 hex-nut boss on the +X outer prong face
            translate([gopro_pitch + gopro_prong_t/2 + nut_boss_t/2 - 0.1, 0, axis_z])
            rotate([0, 90, 0])
                cylinder(r = gopro_ear_r, h = nut_boss_t + 0.2, center = true);
            // Smooth support-free support column beneath the nut boss down to base plate
            translate([gopro_pitch + gopro_prong_t/2 + nut_boss_t/2 - 0.1, 0, plate_t - 0.1])
            rotate([0, 90, 0])
            linear_extrude(height = nut_boss_t + 0.2, center = true)
                hull() {
                    translate([0, 0]) square([0.1, 18.0], center = true);
                    translate([-(gopro_clear_h + 0.1), 0]) circle(r = gopro_ear_r);
                }
        }

        // 4x M5 mounting holes (48x48 mm square, unobstructed outside prongs!)
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * mount_bolt_pitch/2, sy * mount_bolt_pitch/2, -1])
                cylinder(d = 5.5, h = plate_t + 3);
        }

        // M5 GoPro thumbscrew through-bore across all 3 prongs (Ø5.3 mm)
        translate([0, 0, axis_z])
        rotate([0, 90, 0])
            cylinder(d = 5.3, h = 40, center = true);

        // Captured M5 hex nut pocket on +X outer face (vertices at +Z/-Z -> self-supporting 60 deg!)
        translate([gopro_pitch + gopro_prong_t/2 + nut_boss_t - 1.9, 0, axis_z])
        rotate([0, 90, 0])
            cylinder(d = 8.3 / cos(30), h = 4.4, $fn = 6, center = true);
    }
}

// PART 6 / 7: GoPro 2-Prong 40120 / 4080 / 4040 Sigma Profile Foot (rot_z = 0 or 90 deg!)
// Mates DIRECTLY with Part 5 (3-prong) OR any standard ready-made GoPro 3-prong extension/90-deg arm!
module gopro_sigma40_foot_2prong(rot_z = 0) {
    axis_z = foot_t + gopro_clear_h; // 24.0 mm from Z=0 print bed

    difference() {
        union() {
            // Heavy-duty universal 80 x 70 x 8 mm 40-series sigma profile base plate
            linear_extrude(height = foot_t)
                rrect2d(foot_w, foot_l, 7.0, 0);

            rotate([0, 0, rot_z]) {
                // Reinforced root pedestal (leaves 9.0mm radial clearance for mating 3-prong!)
                translate([0, 0, foot_t - 0.1])
                linear_extrude(height = 4.5)
                    rrect2d(2 * gopro_prong_t + gopro_gap + 8.0, 22.0, 3.0, 0);

                // 2x Standard GoPro Prongs at local X = -3.1, +3.1 mm
                for (sx = [-1, 1]) {
                    translate([sx * gopro_pitch/2, 0, foot_t - 0.1])
                        gopro_single_prong(gopro_clear_h + 0.1);
                }
            }
        }

        // 1. 4x M8/M6 slots at X = +/-20mm (exact 40.0mm adjacent T-slot pitch on 40120/4080 wide face), Y = +/-20mm
        for (sx = [-1, 1], sy = [-1, 1]) {
            translate([sx * 20.0, sy * 20.0, -1])
            rotate([0, 0, 90])
            linear_extrude(height = foot_t + 3)
                slot2d(8.5, 6.0);
        }

        // 2. 2x Centerline M8/M6 holes at X = +/-30.5mm, Y = 0 (61mm inline pitch for single 40mm front T-slot!)
        for (sx = [-1, 1]) {
            translate([sx * 30.5, 0, -1])
                cylinder(d = 8.5, h = foot_t + 3);
        }

        // M5 GoPro thumbscrew through-bore across both prongs
        rotate([0, 0, rot_z])
        translate([0, 0, axis_z])
        rotate([0, 90, 0])
            cylinder(d = 5.3, h = 40, center = true);
    }
}

// ============================================================================
// GHOST REFERENCE COMPONENTS (For visual clearance & section-cut verification)
// ============================================================================

module ghost_idrive() {
    ear_top_z = box_h - idrive_ear_drop; // 62.0 mm (10mm below faceplate top -> buttons +3mm proud!)
    ear_bot_z = ear_top_z - 4.5;         // 57.5 mm

    translate([0, idrive_center_y, 0]) {
        // Upper sculpted black button deck (13.0mm tall above ear top -> +3.0mm proud above faceplate!)
        color([0.16, 0.16, 0.18])
        translate([0, 0, ear_top_z])
        linear_extrude(height = 13.0)
            idrive_cutout_2d(extra = -1.2);

        // Silver outer ring
        color([0.78, 0.78, 0.82])
        translate([0, 0, ear_top_z + 13.0])
            cylinder(d = 60.5, h = 3.5);

        // Rotary knob
        color([0.65, 0.65, 0.70])
        translate([0, 0, ear_top_z + 16.5])
            cylinder(d = 43.0, h = 19.0);
        color([0.12, 0.12, 0.14])
        translate([0, 0, ear_top_z + 35.0])
            cylinder(d = 38.0, h = 1.5);

        // 3 Mounting ears flange (exact verified asymmetric coordinates)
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

        // Lower plastic tapered body
        color([0.14, 0.14, 0.16])
        translate([-33.0, -37.0, ear_bot_z - 14.0])
            cube([66.0, 74.0, 14.0]);

        // Silver metal bottom housing (72 x 74 x 13 mm)
        color([0.72, 0.73, 0.76])
        translate([-36.0, -37.0, ear_bot_z - 27.0])
            cube([72.0, 74.0, 13.0]);
    }
}

module ghost_lcd1602() {
    pcb_front_z = box_h - lcd_bezel_depth - lcd_recess; // 63.0 mm
    // Green 1602 PCB (80 x 36 x 1.6 mm)
    color([0.12, 0.55, 0.22])
    translate([-lcd_pcb_w/2, lcd_center_y - lcd_pcb_h/2, pcb_front_z - 1.6])
        cube([lcd_pcb_w, lcd_pcb_h, 1.6]);
    // Black metal LCD bezel (71.2 x 24.2 x 8.5 mm)
    color([0.10, 0.10, 0.12])
    translate([-71.2/2, lcd_center_y - 24.2/2, pcb_front_z])
        cube([71.2, 24.2, 8.5]);
    // Blue LCD glass window
    color([0.08, 0.28, 0.65])
    translate([-64.5/2, lcd_center_y - 14.5/2, pcb_front_z + 8.1])
        cube([64.5, 14.5, 0.6]);
    // I2C backpack on back upper half (41 x 19 x 11 mm)
    color([0.15, 0.15, 0.18])
    translate([-24.0, lcd_center_y - 2.0, pcb_front_z - 1.6 - 11.0])
        cube([42.0, 19.0, 11.0]);
}

module ghost_arduino_can() {
    z0 = floor_t + uno_standoff_h; // 9.0 mm
    // Arduino Uno blue PCB (53.4 x 68.6 x 1.6)
    color([0.05, 0.38, 0.68])
    translate([-uno_w/2, uno_front_y - uno_l, z0])
        cube([uno_w, uno_l, 1.6]);
    // USB-B port (X = +11.4, protrudes 4mm past +Y front)
    color([0.78, 0.78, 0.80])
    translate([11.4 - 6.0, uno_front_y - 12.0, z0 + 1.6])
        cube([12.0, 16.0, 10.9]);
    // DC Barrel jack (X = -19.08, protrudes 2mm past +Y front)
    color([0.12, 0.12, 0.14])
    translate([-19.08 - 4.5, uno_front_y - 12.0, z0 + 1.6])
        cube([9.0, 14.0, 11.0]);
    // Seeed CAN-BUS Shield V2 black PCB (at z0 + 13.0)
    color([0.14, 0.14, 0.16])
    translate([-uno_w/2, uno_front_y - uno_l + 6.0, z0 + 13.0])
        cube([uno_w, uno_l - 6.0, 1.6]);
    // DB9 Connector on CAN shield (above USB, protrudes ~6mm past +Y front)
    color([0.76, 0.76, 0.80])
    translate([8.0 - 15.5, uno_front_y - 12.0, z0 + 14.6])
        cube([31.0, 18.0, 12.5]);
}

module ghost_sigma_40120() {
    // Representative 40x120 mm aluminum extrusion section (240mm long)
    color([0.72, 0.74, 0.78, 0.65])
    difference() {
        translate([-60, -120, -40])
            cube([120, 240, 40]);
        // 3x top 8mm T-slots at X = -40, 0, +40 (shifted by +20 so two slots are at X = +/-20!)
        for (sx = [-20, 20, 60]) {
            translate([sx - 4, -121, -11])
                cube([8, 242, 12]);
        }
    }
}

// ============================================================================
// FULL ASSEMBLY BUILDER
// ============================================================================

module full_assembly(show_components=false, explode=0) {
    // Rotate the entire enclosure + Part 3 around the pivot axis by preview_tilt_deg!
    // Pivot axis in box coordinates is at (X = 0, Y = mount_center_y + 12.0, Z = -clevis_pivot_h)
    pivot_y_world = mount_center_y + 12.0;
    pivot_z_world = -clevis_pivot_h;

    // Stationary 40120 Sigma Profile Foot (Part 4) + optional 40120 extrusion
    translate([0, mount_center_y, pivot_z_world - explode * 0.8]) {
        color([0.22, 0.24, 0.28])
            sigma40_profile_foot_local();
        if (show_components) {
            translate([0, 0, -clevis_pivot_h])
                ghost_sigma_40120();
        }
    }

    // Tilted Enclosure + Box Clevis Assembly
    translate([0, pivot_y_world, pivot_z_world])
    rotate([preview_tilt_deg, 0, 0])
    translate([0, -pivot_y_world, -pivot_z_world]) {
        // Part 3: Box-side tilt clevis
        color([0.30, 0.34, 0.40])
        translate([0, mount_center_y, -explode * 0.4])
            tilt_clevis_box_local();

        // Part 2: Bottom housing
        color([0.18, 0.20, 0.24])
            bottom_housing_final();

        // Optional Ghost internal electronics
        if (show_components) {
            ghost_arduino_can();
            translate([0, 0, explode * 0.6]) ghost_idrive();
            translate([0, 0, explode * 0.8]) ghost_lcd1602();
        }

        // Part 1: Top faceplate
        color([0.26, 0.29, 0.34])
        translate([0, 0, explode * 1.2])
            top_faceplate();
    }
}

// ============================================================================
// DISPATCHER (Auto-orients individual parts for ZERO-SUPPORT 3D printing!)
// ============================================================================

if (part == "faceplate") {
    // Flip upside down so flat front face lies on Z=0 print bed -> 0 supports!
    translate([0, -box_mid_y, box_h])
    rotate([180, 0, 0])
        top_faceplate();
}
else if (part == "housing") {
    // Already flat bottom on Z=0 print bed -> 0 supports!
    translate([0, -box_mid_y, 0])
        bottom_housing_final();
}
else if (part == "clevis_box") {
    // Flip upside down so flat 56x56 base plate sits on Z=0 print bed, twin ears grow straight UP -> 0 supports!
    rotate([180, 0, 0])
        tilt_clevis_box_local();
}
else if (part == "sigma40_foot") {
    // Already flat base plate on Z=0 print bed -> 0 supports!
    translate([0, 0, clevis_pivot_h])
        sigma40_profile_foot_local();
}
else if (part == "gopro_box_3prong") {
    // Prints flat on 64x64 base plate -> 0 supports! (Recommend 5 walls / 100% infill PETG)
    gopro_box_adapter_3prong();
}
else if (part == "gopro_foot_2prong") {
    // Prints flat on 80x70 sigma profile foot -> 0 supports! (Recommend 5 walls / 100% infill PETG)
    gopro_sigma40_foot_2prong(rot_z = 0);
}
else if (part == "gopro_foot_2prong_90deg") {
    // Same 80x70 sigma profile foot with GoPro 2-prong rotated 90 degrees around Z -> 0 supports!
    gopro_sigma40_foot_2prong(rot_z = 90);
}
else if (part == "gopro_assembly") {
    // Preview of Part 5 (3-prong) directly mated to Part 6 (2-prong) at preview_tilt_deg!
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
    full_assembly(show_components=false, explode=0);
}
else if (part == "assembly_with_components") {
    full_assembly(show_components=true, explode=0);
}
else if (part == "exploded") {
    full_assembly(show_components=true, explode=45);
}
else if (part == "section_yz") {
    // Longitudinal cross-section cutting right through X=0 (keep X >= 0 half)
    difference() {
        union() {
            color([0.18, 0.20, 0.24]) bottom_housing_final();
            color([0.28, 0.32, 0.38]) top_faceplate();
            color([0.32, 0.36, 0.42]) translate([0, mount_center_y, 0]) tilt_clevis_box_local();
            color([0.22, 0.24, 0.28]) translate([0, mount_center_y, -clevis_pivot_h]) sigma40_profile_foot_local();
            ghost_idrive();
            ghost_lcd1602();
            ghost_arduino_can();
        }
        translate([-150, -200, -150]) cube([150, 400, 300]);
    }
}
else if (part == "section_xz") {
    // Transverse cross-section cutting through Y=+63.5 (iDrive upper ears & LCD clearance)
    difference() {
        union() {
            color([0.18, 0.20, 0.24]) bottom_housing_final();
            color([0.28, 0.32, 0.38]) top_faceplate();
            ghost_idrive();
            ghost_lcd1602();
            ghost_arduino_can();
        }
        translate([-150, -200, -150]) cube([300, 263.5, 300]);
    }
}

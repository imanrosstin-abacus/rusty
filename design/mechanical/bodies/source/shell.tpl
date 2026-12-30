partdown 3
part "Body shell" {
  material "PETG"
  color "#c9532c"
  made by print(walls: 3, infill: 15)
  or made by print(process: "SLS"), material "PA12"
  or made by print(process: "MJF"), material "PA12"

  param visor_corner = 9 mm in 3..14 mm "Visor corner radius"
  param gill_w = 4 mm in 2.5..6 mm "Vent slot width"
  param lidar_gap = 1.7 mm in 1..4 mm "Gap around the lidar"
  let wheel_y = -18 mm
  let wheel_z = 40.8 mm

  // why: each ring is a level slice, wide over the wheels and narrow at the crown, so air and furniture slide past
  let outer_rings = @OUTER@
  let inner_rings = @INNER@

  // The smooth outer form
  body = sew([outer_rings])
  // Hollow, 2 mm walls, open below
  hollow = cut(sew: [inner_rings])

  // why: parallel to the display behind it, leaning back 31 degrees to look up at people
  frame visor_in = place(origin: [0, -80.442 mm, 104.485 mm], z: [0, -0.8575, 0.5145], x: [1, 0, 0])
  // Wall of the flat visor
  sketch visor_wall_plan on visor_in { slab = rect(150 mm, 110 mm, center: [0, 6 mm]) }
  visor_wall = extrude(visor_wall_plan, 2.4 mm)

  // Lips that stiffen the wheel arches
  sketch arch_plan on yz(70 mm) { disc = circle(r: 46.8 mm, center: [wheel_y, wheel_z]) }
  arch_right = extrude(arch_plan, 28 mm)
  arch_left = mirror(arch_right, across: yz)

  // why: the front blocks start at 45.3 mm, so that the display board, 44.2 mm to one side, passes between them
  // why: four blocks take the screws that hold the shell on the deck
  sketch front_block_plan on yz(45.3 mm) { block = polygon([[-100 mm, 55.3 mm], [-69 mm, 55.3 mm], [-69 mm, 63 mm], [-100 mm, 94 mm]]) }
  front_block = extrude(front_block_plan, 10.7 mm)
  front_block_left = mirror(front_block, across: yz)
  sketch rear_block_plan on yz(45 mm) { block = polygon([[70 mm, 55.3 mm], [102 mm, 55.3 mm], [102 mm, 95 mm], [70 mm, 63 mm]]) }
  rear_block = extrude(rear_block_plan, 14 mm)
  rear_block_left = mirror(rear_block, across: yz)

  // Trim everything back to the smooth form
  trim = cut(sew: [outer_rings], outside: true)

  // The flat visor
  sketch visor_cut_plan on visor_in { slab = rect(170 mm, 150 mm, center: [0, 6 mm]) }
  visor_flat = cut(visor_cut_plan, depth: 40 mm, from: -42.4 mm)

  // why: under 4 mm round the tyre, so that a small finger is meant to stay out
  sketch wheel_room_plan on yz(66 mm) { disc = circle(r: 44.6 mm, center: [wheel_y, wheel_z]) }
  wheel_room = cut(wheel_room_plan, depth: 40 mm, from: -40 mm)
  wheel_room_left = mirror(wheel_room, across: yz)

  // The visor opening for the display and camera
  sketch visor_plan on visor_in { eye = polygon([[-36 mm, -20 mm], [36 mm, -20 mm], [36 mm, 13 mm], [14 mm, 38 mm], [-14 mm, 38 mm], [-36 mm, 13 mm]], corner: visor_corner) }
  visor = cut(visor_plan, depth: 40 mm, both: true)

  // Nostrils: the ultrasonic sensor looks through these
  sketch nostril_plan on xz(100 mm) { n = circle(d: 18.5 mm, center: [13 mm, 66 mm]) + circle(d: 18.5 mm, center: [-13 mm, 66 mm]) }
  nostrils = cut(nostril_plan, depth: 30 mm, both: true)

  // The mouth, open below: the motion sensor looks out of it
  sketch mouth_plan on xz(95 mm) { m = polygon([[-34 mm, 10 mm], [34 mm, 10 mm], [27 mm, 51 mm], [-27 mm, 51 mm]], corner: [0, 0, 9 mm, 9 mm]) }
  mouth = cut(mouth_plan, depth: 44 mm, both: true)

  // Room for the caster to swing round
  sketch swing_plan on xz(-85 mm) { m = polygon([[-50 mm, 10 mm], [50 mm, 10 mm], [40 mm, 45 mm], [-40 mm, 45 mm]], corner: [0, 0, 12 mm, 12 mm]) }
  swing = cut(swing_plan, depth: 60 mm, both: true)

  // why: the shell drops straight down over the lidar, which stays fixed to the frame
  sketch crown_plan on xy(150 mm) { hole = rect(55.6 mm + 2 * lidar_gap, 55.6 mm + 2 * lidar_gap, center: [0, 2 mm], corner: 5 mm) }
  crown = cut(crown_plan, depth: 20 mm)

  // Swept gills let the speaker out and cool air in
  sketch gill_plan on yz { g = slot(from: [48 mm, 64 mm], to: [55 mm, 80 mm], width: gill_w) + slot(from: [57 mm, 64 mm], to: [64 mm, 80 mm], width: gill_w) }
  gills = cut(gill_plan)
  // Warm air from the Pi leaves here
  // why: about 800 mm2 in all, more than the 30 mm fan's own opening. Each slot is 4 mm, so that a small finger is meant to stay out
  sketch vent_plan on xz(-92 mm) { v = slot(from: [12 mm, 93 mm], to: [43 mm, 93 mm], width: gill_w) + slot(from: [-12 mm, 93 mm], to: [-43 mm, 93 mm], width: gill_w) + slot(from: [13 mm, 102 mm], to: [37 mm, 102 mm], width: gill_w) + slot(from: [-13 mm, 102 mm], to: [-37 mm, 102 mm], width: gill_w) + slot(from: [16 mm, 111 mm], to: [34 mm, 111 mm], width: gill_w) + slot(from: [-16 mm, 111 mm], to: [-34 mm, 111 mm], width: gill_w) + slot(from: [17 mm, 120 mm], to: [31 mm, 120 mm], width: gill_w) + slot(from: [-17 mm, 120 mm], to: [-31 mm, 120 mm], width: gill_w) }
  vents = cut(vent_plan, depth: 60 mm, both: true)
  // Speaker grille at the back
  sketch grille_plan on xz(-100 mm) { g = repeat(circle(d: 3.4 mm), at: spread(rect(62 mm, 26 mm, center: [0, 71 mm], corner: 12 mm), step: 5.6 mm, margin: 2 mm, stagger: true)) }
  grille = cut(grille_plan, depth: 44 mm, both: true)

  // <horned>
  // Flat pads for the horns
  frame horn_right = place(origin: @HP@, z: @HN@, x: [0, 1, 0])
  frame horn_left = place(origin: @HPL@, z: @HNL@, x: [0, -1, 0])
  sketch pad_r on horn_right { d = circle(d: 36 mm) }
  horn_pad = extrude(pad_r, 9.5 mm, from: -7 mm)
  sketch pad_l on horn_left { d = circle(d: 36 mm) }
  horn_pad_left = extrude(pad_l, 9.5 mm, from: -7 mm)
  // The microphone slides up into the ear through this slot
  sketch mic_r on horn_right { s = rect(9 mm, 21 mm, corner: 2 mm) }
  mic_slot = cut(mic_r, depth: 60 mm, both: true)
  sketch mic_l on horn_left { s = rect(9 mm, 21 mm, corner: 2 mm) }
  mic_slot_left = cut(mic_l, depth: 60 mm, both: true)
  // Two screws hold each horn from inside
  horn_screws = hole(horn_right, at: [[12 mm, 0], [-12 mm, 0]], d: 3.4 mm)
  horn_screws_left = hole(horn_left, at: [[12 mm, 0], [-12 mm, 0]], d: 3.4 mm)

  // </horned>
  // <hornless>
  // why: the microphone's plug and lead pass from the ear pod into the body here
  frame mic_place = place(origin: @MP@, z: @MN@, x: @MX@)
  sketch lead_plan on mic_place { s = rect(37 mm, 17 mm, center: [19.5 mm, 0], corner: 3 mm) }
  lead_slot = cut(lead_plan, depth: 24 mm, both: true)
  lead_slot_left = mirror(lead_slot, across: yz)
  // Two screws hold each ear pod from inside
  frame pod_front = place(origin: @FP@, z: @FN@)
  frame pod_rear = place(origin: @RP@, z: @RN@)
  front_screw = hole(pod_front, at: [0, 0], d: 3.4 mm)
  rear_screw = hole(pod_rear, at: [0, 0], d: 3.4 mm)
  front_screw_left = mirror(front_screw, across: yz)
  rear_screw_left = mirror(rear_screw, across: yz)
  // Two screws hold the spoiler from inside
  frame wing_seat = place(origin: @WP@, z: @WN@)
  wing_screw = hole(wing_seat, at: [0, 0], d: 3.4 mm)
  wing_screw_left = mirror(wing_screw, across: yz)
  // </hornless>
  // The servo stop switch on the right, the charging socket on the left
  frame switch_pad = place(origin: @SP@, z: @SN@)
  frame charge_pad = place(origin: @SPL@, z: @SNL@)
  sketch swp on switch_pad { d = circle(d: 26 mm) }
  switch_boss = extrude(swp, 6 mm, from: -5 mm)
  sketch chp on charge_pad { d = circle(d: 26 mm) }
  charge_boss = extrude(chp, 6 mm, from: -5 mm)
  // why: a low round push button in place of a toggle lever, which could hurt someone who falls on it
  // rough: size of a common 16 mm button, none is chosen yet
  switch_hole = hole(switch_pad, at: [0, 0], d: 16.4 mm)
  // The socket that comes with the battery module: 8 mm thread with flat sides about 7.2 mm apart
  charge_hole = hole(charge_pad, at: [0, 0], d: 8.4 mm)
  // why: only about 6 mm of thread is left behind the rim, nut included, so the wall is thinned to 2.6 mm here
  sketch nut_plan on charge_pad { c = circle(d: 19 mm) }
  nut_room = cut(nut_plan, depth: 10 mm, from: 1.6 mm)
  // The battery module's own on and off button, in front of the charging socket
  frame module_pad = place(origin: @UP@, z: @UN@)
  sketch mdp on module_pad { d = circle(d: 21 mm) }
  module_boss = extrude(mdp, 5 mm, from: -4 mm)
  // Its thread measured about 12.4 mm
  module_hole = hole(module_pad, at: [0, 0], d: 12.7 mm)

  // <horned>
  // Pad and screw for the tail
  frame tail_seat = place(origin: @TP@, z: @TN@, x: [1, 0, 0])
  sketch tpad on tail_seat { d = circle(d: 24 mm) }
  tail_pad = extrude(tpad, 6 mm, from: -5 mm)
  tail_screws = hole(tail_seat, at: [[6 mm, 0], [-6 mm, 0]], d: 3.4 mm)

  // </horned>
  // <contacts>
  // why: two raised pads carry the brass contacts for the charging station
  sketch contact_plan on xz(95 mm) { p = rect(24 mm, 38 mm, center: [48 mm, 55 mm], corner: 4 mm) }
  contact_pad = extrude(contact_plan, 7.2 mm)
  contact_pad_left = mirror(contact_pad, across: yz)
  // why: thicker behind, but not where the face frame passes when the shell lifts off
  sketch back_plan on xz(90 mm) { p = rect(18.5 mm, 34 mm, center: [50.75 mm, 55 mm]) }
  contact_back = extrude(back_plan, 6 mm)
  contact_back_left = mirror(contact_back, across: yz)
  contact_edge = fillet(edges(contact_pad.end), 0.6 mm)
  contact_edge_left = fillet(edges(contact_pad_left.end), 0.6 mm)
  // why: the brass sits flush, so its edges are meant not to catch on fingers or on the station's springs
  sketch brass_plan on xz(102.2 mm) { p = rect(18.4 mm, 32.4 mm, center: [48 mm, 55 mm], corner: 1.5 mm) }
  brass_seat = cut(brass_plan, depth: 0.5 mm)
  brass_seat_left = mirror(brass_seat, across: yz)
  // The upper end of the strip is pushed into this slot
  sketch upper_plan on xz(102.2 mm) { p = rect(12.6 mm, 0.9 mm, center: [48 mm, 70.75 mm]) }
  upper_slot = cut(upper_plan, depth: 7.6 mm)
  upper_slot_left = mirror(upper_slot, across: yz)
  // The lower end passes through here and folds up inside
  sketch lower_plan on xz(102.2 mm) { p = rect(12.6 mm, 0.9 mm, center: [48 mm, 39.25 mm]) }
  lower_slot = cut(lower_plan, depth: 14 mm)
  lower_slot_left = mirror(lower_slot, across: yz)
  // why: room behind the pad for the screw and the wire's ring terminal
  sketch terminal_plan on xz(93 mm) { p = rect(13 mm, 16.4 mm, center: [48 mm, 46.7 mm]) }
  terminal_room = cut(terminal_plan, depth: 14 mm)
  terminal_room_left = mirror(terminal_room, across: yz)
  // rough: insert diameter. One M3 x 6 screw holds strip and ring terminal
  sketch insert_plan on xz(93 mm) { c = circle(d: 4 mm, center: [48 mm, 45 mm]) }
  terminal_insert = cut(insert_plan, depth: 5.5 mm, from: -5.5 mm)
  terminal_insert_left = mirror(terminal_insert, across: yz)

  // </contacts>
  // rough: insert diameter, to check against the inserts that arrive
  frame deck_side = place(origin: [0, 0, 55.3 mm], z: [0, 0, -1], x: [1, 0, 0])
  inserts = hole(deck_side, at: [[50.5 mm, 76 mm], [-50.5 mm, 76 mm], [52 mm, -77 mm], [-52 mm, -77 mm]], d: 4 mm, depth: 6 mm)

  frame print_bed = place(origin: [0, 0, 148 mm], z: [0, 0, 1])
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])
}

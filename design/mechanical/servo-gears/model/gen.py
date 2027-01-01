"""Writes the drive model: lower deck, two servos, 3:1 gears, bearings, RC wheels and the small caster."""
import math,json,sys
sys.path.insert(0,'/home/user/geartest')
exec(open('/home/user/rusty/design/mechanical/fit-test/star/gen.py').read().split("hexa=")[0])
from gears import gear
F=lambda P:'polygon(['+', '.join(f'[{x:.3f} mm, {y:.3f} mm]' for x,y in P)+'])'
W=lambda n,t: open(f'project/{n}.txt','w').write(t)
def part(file,name,mat,col,how,body):
    W(file+'.part',f'partdown 3\npart "{name}" {{\n  material {mat}\n  color "{col}"\n{how}\n{body}}}\n')
PR=lambda w,i:f'  made by print(walls: {w}, infill: {i}, supports: false)\n  or made by print(process: "SLS"), material "PA12"'
BUY=lambda d,m=None:(f'  mass {m}\n' if m else '')+f'  bought\n  designation "{d}"'
# why: Iman asked for more room between the gears and the tire, because the tire flexes sideways in turns and the axle tilts a little under load
TIRE_GAP=4.0      # gears to tire, with the hex all the way in
OUT=TIRE_GAP-1.5  # the wheel's parts are drawn for a gap of 1.5
WHEEL_HUB=f'  frame hub = place(origin: [{-OUT} mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])\n'
HUB='  frame hub = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])\n'
O='  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])\n'

part('deck','Lower deck, simplified','"PETG"','#e8e8e4',PR(6,40),f'''  param thick = 4 mm in 3..6 mm "Deck thickness"
  // why: 30.2 mm between the gears ran best in the test print: 30.0 has tight spots, 30.4 is loose
  // why: the user wants the gears well off the floor. The servos sit 15 mm above the wheels' axle, 30 degrees up and back, and the deck above them
  let under = 62 mm
  let axle_z = 36.5 mm
  let axle_y = -38 mm
  let servo_y = -11.846 mm
  // Measured by Iman, 2026-12-30: 29.8 mm from the servo's bottom to the underside of its ears, within about 0.5 mm. The bottom stays 1.5 mm from the middle. The ears must rest on the beams' ends
  let ears = 31.3 mm
  // why: narrow between the gears, and the nose ends before the tires
  sketch plan on xy(under) {{ p = rect(80 mm, 150 mm, center: [0, 2 mm]) + rect(89 mm, 30 mm, center: [0, -47 mm], corner: 3 mm) + rect(104 mm, 15 mm, center: [0, -74.5 mm], corner: 7 mm) + rect(122 mm, 57 mm, center: [0, 59.5 mm], corner: 20 mm) }}
  deck = extrude(plan, thick)
  // why: 41.5 mm apart. The case is about 40 to 40.5 mm long: Iman saw 2 to 2.5 mm of room where the beams were 42.5 mm apart
  // Each servo slides in between these two beams and is screwed to their ends
  sketch beams_plan on xy(under) {{ b = rect(2 * ears, 11 mm, center: [0, servo_y - 16.2 mm]) + rect(2 * ears, 11.5 mm, center: [0, servo_y + 36.55 mm]) }}
  beams = extrude(beams_plan, 20.6 mm, down: true)
  // why: this ties the bearing blocks and the servos' front beam together. It ends above the axles' nuts
  sketch tie_plan on xy(under) {{ t = rect(56.2 mm, 26 mm, center: [0, -44 mm]) }}
  tie = extrude(tie_plan, 18 mm, down: true)
  // The servo's wire leaves here
  // why: the wire turns 90 degrees behind its hard plastic protector and must stay loose, because Rusty shakes. So there are 8 mm or more behind the protector's tip
  sketch wire_plan on xy(under) {{ w = rect(28 mm, 11.4 mm, center: [0, servo_y - 16.3 mm]) }}
  wire_gap = cut(wire_plan, depth: 20.6 mm)
  // why: the hard plastic protector on the servo's wire sticks out 2 to 3.5 mm and is about 5.5 mm wide (measured). It has to slide past the beam's ends on the way in, with the wire ahead of it in the narrow part
  // why: the lower side slopes, so the slot prints without supports, top down
  sketch sleeve_plan on yz {{ s = polygon([[-20.8 mm, 43.7 mm], [-25.4 mm, 48.3 mm], [-27.6 mm, 49.6 mm], [-29.2 mm, 50.9 mm], [-29.2 mm, 54.6 mm], [-25.5 mm, 54.6 mm], [-23.7 mm, 56.4 mm], [-20.8 mm, 56.4 mm]]) }}
  sleeve_slot = cut(sleeve_plan)
  // why: the servo's ears have round holes of about 4.5 mm, so the screws can't move more than 0.7 mm. A print with the front holes 1 mm further out pulled the servo crooked
  // M3 x 10 screws cut their own thread here, as in the test stand
  servo_right = hole(beams.right, at: [[servo_y - 14.6 mm, 46.4 mm], [servo_y - 14.6 mm, 56.8 mm], [servo_y + 34.9 mm, 46.6 mm], [servo_y + 34.9 mm, 56.6 mm]], d: 2.8 mm, depth: 12 mm)
  servo_left = hole(beams.left, at: [[14.6 mm - servo_y, 46.4 mm], [14.6 mm - servo_y, 56.8 mm], [-servo_y - 34.9 mm, 46.6 mm], [-servo_y - 34.9 mm, 56.6 mm]], d: 2.8 mm, depth: 12 mm)
  // Each block holds the two ball bearings of one wheel, so the servo carries no weight
  // why: thick around the bearings and wide at the deck, because a blocked wheel pulls and pushes here with about 50 N
  sketch block_plan on yz(27.5 mm) {{ b = polygon([[-51 mm, 27 mm], [-26 mm, 27 mm], [-26 mm, 36 mm], [-30.6 mm, 40.6 mm], [-30.6 mm, 64 mm], [-57 mm, 64 mm], [-57 mm, 46 mm], [-51 mm, 40 mm]], corner: [5 mm, 5 mm, 3 mm, 4 mm, 0, 0, 5 mm, 5 mm]) }}
  block = extrude(block_plan, 17 mm)
  sketch bore_plan on yz(45 mm) {{ c = circle(d: 9.5 mm, center: [axle_y, axle_z]) }}
  bore = cut(bore_plan, depth: 20 mm)
  // Holes for the 624ZZ bearings, 13 mm across. why: as in test corner 4, where the bearings go in with slight force. Iman wants exactly this fit
  sketch seat_plan on yz(44.5 mm) {{ c = circle(d: 13.1 mm, center: [axle_y, axle_z]) }}
  seat = cut(seat_plan, depth: 5 mm)
  sketch seat2_plan on yz(32.5 mm) {{ c = circle(d: 13.1 mm, center: [axle_y, axle_z]) }}
  seat2 = cut(seat2_plan, depth: 5 mm)
  // why: the inner bearings go in from the middle, past the servo's beam. This rounds the beam and leaves room for a thumb or a flat stick (Iman found the beam in the way)
  sketch way_plan on yz(27.5 mm) {{ w = circle(d: 18 mm, center: [axle_y, axle_z]) }}
  bearing_way = cut(way_plan, depth: 55 mm)
  block_left = mirror(block, across: yz)
  bores_left = mirror(bore + seat + seat2, across: yz)
  // The caster stands on a block that is part of the deck (the user's idea)
  sketch caster_plan on xy(under) {{ p = rect(34 mm, 40 mm, center: [0, 70 mm], corner: 3 mm) }}
  caster_block = extrude(caster_plan, 19.9 mm, down: true)
  // Screws for the caster: M3 x 12 with a washer, from below. They cut their own thread, as the servos' screws do
  // rough: the plate's holes are 31.3 x 25.2 mm apart by photo, and 4.5 mm wide, so the screws can move 0.7 mm
  caster_screws = hole(caster_block.bottom, at: [[12.6 mm, -54.35 mm], [-12.6 mm, -54.35 mm], [12.6 mm, -85.65 mm], [-12.6 mm, -85.65 mm]], d: 2.8 mm, depth: 12 mm)

  // The servo regulator hangs under the deck, right of the caster. A cable tie holds it, through the windows
  // Measured: 27 mm long, 13.4 mm wide, 9.8 mm thick, with soft ends and wires at both ends
  sketch reg_plan on xy(under) {{ w = rect(2 mm, 32 mm, center: [20 mm, 70 mm]) + rect(2 mm, 32 mm, center: [36 mm, 70 mm]) + rect(3 mm, 1.6 mm, center: [21.5 mm, 54.8 mm]) + rect(3 mm, 1.6 mm, center: [34.5 mm, 54.8 mm]) + rect(3 mm, 1.6 mm, center: [21.5 mm, 85.2 mm]) + rect(3 mm, 1.6 mm, center: [34.5 mm, 85.2 mm]) }}
  reg_walls = extrude(reg_plan, 11 mm, down: true)
  // why: two ribs leave room for the cable tie between the regulator and the deck
  sketch reg_rib_plan on xy(under) {{ b = rect(14 mm, 2 mm, center: [28 mm, 62 mm]) + rect(14 mm, 2 mm, center: [28 mm, 78 mm]) }}
  reg_ribs = extrude(reg_rib_plan, 2 mm, down: true)
  sketch reg_tie_plan on xy(under) {{ t = rect(22 mm, 6 mm, center: [28 mm, 70 mm]) }}
  reg_tie = cut(reg_tie_plan, depth: 2 mm)

  // The fuse holder hangs left of the caster, with its cap down, so that the fuse can be changed from below
  // Measured from photos, within about 0.5 mm: 36.5 mm high with the cap, 15.4 mm thick, 40.8 mm long with the round ends, body 29.5 mm long
  // why: lengthways across Rusty, because there both thick wires have room to bend, and the caster can swing past the cap
  let fuse_x = -45 mm
  let fuse_y = 59 mm
  // why: the deck gets a tab here, because the holder is longer than the deck is wide
  sketch fuse_tab_plan on xy(under) {{ p = rect(32 mm, 24 mm, center: [-54 mm, fuse_y], corner: 3 mm) }}
  fuse_tab = extrude(fuse_tab_plan, 4 mm)
  // why: the holder sinks 3 mm into the deck, so that its cap ends 28.5 mm above the floor, higher than the bearings
  sketch fuse_seat_plan on xy(under) {{ p = rect(30.3 mm, 16.2 mm, center: [fuse_x, fuse_y]) }}
  fuse_seat = cut(fuse_seat_plan, depth: 3 mm, from: -3 mm)
  sketch fuse_groove_plan on xy(under) {{ p = rect(46.4 mm, 9.8 mm, center: [fuse_x, fuse_y]) }}
  fuse_groove = cut(fuse_groove_plan, depth: 2 mm, from: -2 mm)
  sketch fuse_wall_plan on xy(under) {{ w = rect(26 mm, 2 mm, center: [fuse_x, fuse_y - 9.1 mm]) + rect(26 mm, 2 mm, center: [fuse_x, fuse_y + 9.1 mm]) }}
  fuse_walls = extrude(fuse_wall_plan, 8 mm, down: true)
  // A cable tie goes through the windows, under each round end, and closes around the walls' lower ends
  sketch fuse_ends_plan on xy(under) {{ w = repeat(rect(7.6 mm, 2.5 mm), at: grid(center: [fuse_x, fuse_y], count: [2, 2], step: [38.8 mm, 12.3 mm])) }}
  fuse_ends = extrude(fuse_ends_plan, 12.6 mm, down: true)
  sketch fuse_window_plan on xz(-fuse_y + 9 mm) {{ w = rect(4.4 mm, 2.6 mm, center: [fuse_x - 19.7 mm, 53.9 mm]) + rect(4.4 mm, 2.6 mm, center: [fuse_x + 19.7 mm, 53.9 mm]) }}
  fuse_windows = cut(fuse_window_plan, depth: 18 mm)

  // Openings for the wires: behind the battery, in front of it, and beside the speaker for the motor stop switch
  sketch openings_plan on xy(66 mm) {{ o = slot(from: [-10 mm, 43 mm], to: [10 mm, 43 mm], width: 9 mm) + slot(from: [-11 mm, -63 mm], to: [11 mm, -63 mm], width: 8 mm) + slot(from: [47 mm, 57 mm], to: [54 mm, 57 mm], width: 7 mm) }}
  openings = cut(openings_plan, depth: 5 mm)
  // why: the servos' wires go forward through this tunnel and up in front of the battery. So they stay away from the turning axle ends below
  sketch tunnel_plan on xz(58 mm) {{ t = rect(16 mm, 8 mm, center: [0, 53.5 mm], corner: 2 mm) }}
  tunnel = cut(tunnel_plan, depth: 25 mm)

  // The cover under each pair of gears is screwed on here: at the back into a post, at the front into the slope of the bearing block
  sketch post_plan on xy(under) {{ p = rect(9.5 mm, 9.5 mm, center: [49.3 mm, 41.3 mm], corner: 2 mm) }}
  post = extrude(post_plan, 10 mm, down: true)
  post_hole = hole(post.bottom, at: [49.3 mm, -41.3 mm], d: 2.8 mm, depth: 10 mm)
  post_left = mirror(post + post_hole, across: yz)
  frame slope = place(origin: [36 mm, -54 mm, 43 mm], z: [0, -1, -1], x: [1, 0, 0])
  sketch slope_plan on slope {{ h = circle(d: 2.8 mm) }}
  slope_hole = cut(slope_plan, depth: 11 mm)
  slope_left = mirror(slope_hole, across: yz)
  battery_holes = hole(deck.top, at: [[23 mm, -53.5 mm], [-23 mm, -53.5 mm], [23 mm, 32.5 mm], [-23 mm, 32.5 mm]], d: 3.4 mm)
  frame axle_r = place(origin: [45.5 mm, axle_y, axle_z], z: [1, 0, 0], x: [0, 1, 0])
  frame axle_l = place(origin: [-45.5 mm, axle_y, axle_z], z: [-1, 0, 0], x: [0, 1, 0])
  frame print_bed = place(deck.top, at: [0, 0])
'''+O)

part('servo','Drive servo','"Nylon" (density: 1150 kg/m3)','#2c2d31',BUY('MG996R servo, 360 degree continuous, owned','55 g'),'''  // The body points to the back
  let sy = -11.846 mm
  let sz = 51.6 mm
  sketch body_plan on yz(1.5 mm) { b = rect(40.7 mm, 20.6 mm, center: [sy + 10.15 mm, sz], corner: 1 mm) }
  body = extrude(body_plan, 37 mm)
  sketch flange_plan on yz(31.3 mm) { f = rect(54.5 mm, 20.6 mm, center: [sy + 10.15 mm, sz], corner: 1 mm) - repeat(circle(d: 4.4 mm), at: grid(center: [sy + 10.15 mm, sz], count: [2, 2], step: [49.5 mm, 10 mm])) }
  flange = extrude(flange_plan, 2.7 mm)
  sketch boss_plan on yz(38 mm) { b = circle(d: 13 mm, center: [sy, sz]) }
  boss = extrude(boss_plan, 4.5 mm)
  frame shaft = place(origin: [45.5 mm, sy, sz], z: [1, 0, 0], x: [0, 1, 0])
'''+O)

part('big_gear','Big gear, 45 teeth','"PETG"','#c8322b',PR(4,30),f'''  // 45 teeth, module 1, pressure angle 25 degrees, as in the test print
  sketch teeth on yz {{ g = {F(gear(45))} }}
  body = extrude(teeth, 7.6 mm)
  // why: this side lies on the bed, where the first layers spread a little, so its teeth start slightly thinner
  sketch foot on yz(7.5 mm) {{ g = {F(gear(45,thin=0.2,add=0.8))} }}
  start = extrude(foot, 0.5 mm)
  frame print_bed = place(origin: [8 mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  // The servo's six-armed star sits in here
  sketch star_plan on yz(2.9 mm) {{ p = {star(0.1,0,0)} }}
  star_pocket = cut(star_plan, depth: 2.9 mm)
  // why: the screw's head must not stick out, because the tire passes only a few mm away
  sketch screw_plan on yz {{ c = circle(d: 3.4 mm) }}
  screw = cut(screw_plan)
  sketch head_plan on yz(8 mm) {{ c = circle(d: 6.6 mm) }}
  head = cut(head_plan, depth: 3.2 mm)
  // A mark for counting turns
  sketch mark_plan on yz {{ c = circle(d: 4 mm, center: [15.6 mm, 9 mm]) }}
  mark = cut(mark_plan)
'''+HUB)

part('star','Servo star and M3 screw','"Nylon" (density: 1150 kg/m3)','#f1f1ec',BUY('Six-armed horn of the servo, owned, with an M3 x 8 screw'),f'''  sketch star_plan on yz(0.1 mm) {{ p = {star(0,0,0)} }}
  arms = extrude(star_plan, 2.7 mm)
  sketch neck_plan on yz(-2.8 mm) {{ c = circle(d: 8.5 mm) }}
  neck = extrude(neck_plan, 3.2 mm)
  sketch shank_plan on yz(2 mm) {{ c = circle(d: 3 mm) }}
  shank = extrude(shank_plan, 3.5 mm)
  sketch head_plan on yz(4.9 mm) {{ c = circle(d: 5.5 mm) - ngon(6, across: 2.5 mm) }}
  head = extrude(head_plan, 3 mm)
  color head "#8d949c"
'''+HUB)

part('small_gear','Small gear and wheel hex, 15 teeth','"PETG"','#2f62b5',PR(4,30),f'''  sketch teeth on yz {{ g = {F(gear(15))} - circle(d: 4.4 mm) }}
  body = extrude(teeth, 8 mm)
  // why: the hex stands on the bed, so the ends of the teeth slope out at 45 degrees and don't hang in the air
  sketch slope_half on xy {{ p = polygon([[8.1 mm, 6.2 mm], [8.1 mm, 9.5 mm], [4.8 mm, 9.5 mm]]) }}
  slope = cut(slope_half, axis: x)
  // Touches only the inner ring of the bearing
  sketch collar_plan on yz(-0.95 mm) {{ c = circle(d: 6 mm) - circle(d: 4.4 mm) }}
  collar = extrude(collar_plan, 1.2 mm)
  // Measured with the peg test: 12 mm across has a tiny wiggle, 12.15 mm is too big. rough: the pocket's floor is 13.5 mm inside the rim, within about 1 mm
  sketch hex_plan on yz(7.9 mm) {{ h = ngon(6, across: 12.05 mm) - circle(d: 4.4 mm) }}
  hex = extrude(hex_plan, 18 mm)
  hex_edge = chamfer(edges(hex.end), 0.4 mm)
  frame print_bed = place(origin: [25.9 mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
'''+HUB)

part('axle','M4 axle screw, washers and lock nut','"304 stainless"','#aeb4bb',BUY('M4 x 60 screw, or 65 mm of M4 threaded rod with two lock nuts'),'''  sketch shank_plan on yz(-31.8 mm) { c = circle(d: 4 mm) }
  shank = extrude(shank_plan, 60.3 mm)
  sketch head_plan on yz(28.1 mm) { c = circle(d: 7 mm) - ngon(6, across: 3 mm) }
  head = extrude(head_plan, 4 mm)
  sketch washer_plan on yz(-19 mm) { c = circle(d: 6 mm) }
  washer = extrude(washer_plan, 0.95 mm)
  sketch nut_plan on yz(-24 mm) { h = ngon(6, across: 7 mm) }
  nut = extrude(nut_plan, 5.1 mm)
'''+HUB)

part('bearing','Ball bearing','"1018 steel"','#c4c9cf',BUY('624ZZ ball bearing, 4 x 13 x 5 mm'),'''  sketch ring_plan on yz { r = circle(d: 13 mm) - circle(d: 4.05 mm) }
  ring = extrude(ring_plan, 5 mm)
  frame hub_near = place(origin: [6 mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame hub_far = place(origin: [18 mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
''')

# rim: back edge at x = 10, front at x = 36
part('rim','RC wheel rim','"ABS"','#1d1e21',BUY('RC wheel, 73 x 27 mm, 12 mm hex, owned','14 g'),'''  // rough: outside sizes are measured, the inside is read from photos
  sketch barrel_half on xy { r = polygon([[10 mm, 21 mm], [36 mm, 21 mm], [36 mm, 24.5 mm], [34 mm, 24.5 mm], [34 mm, 22.5 mm], [12 mm, 22.5 mm], [12 mm, 24.5 mm], [10 mm, 24.5 mm]]) }
  barrel = revolve(barrel_half, axis: x)
  sketch hub_half on xy { r = polygon([[16 mm, 0], [29.8 mm, 0], [29.8 mm, 7.9 mm], [16 mm, 7.9 mm]]) }
  hub_body = revolve(hub_half, axis: x)
  sketch spoke_plan on xy { s = polygon([[24 mm, 7 mm], [29 mm, 7 mm], [35.6 mm, 21.6 mm], [30.5 mm, 21.6 mm]]) }
  spoke = extrude(spoke_plan, 3.6 mm, both: true)
  spokes = spin(spoke, count: 10, about: x)
  sketch pocket_plan on yz(23.5 mm) { h = ngon(6, across: 12.2 mm) }
  pocket = cut(pocket_plan, depth: 7.5 mm)
  sketch hole_plan on yz { c = circle(d: 4.4 mm) }
  axle_hole = cut(hole_plan)
  sketch front_plan on yz(29.8 mm) { c = circle(d: 11 mm) }
  front = cut(front_plan, depth: 4.3 mm)
  sketch ring_half on xy { r = polygon([[35 mm, 19.8 mm], [36.4 mm, 19.8 mm], [36.4 mm, 24.5 mm], [35 mm, 24.5 mm]]) }
  ring = revolve(ring_half, axis: x)
  color ring "#c02a26"
'''+WHEEL_HUB)
knob=lambda i,x,w,t:f'''  sketch knob{i}_plan on yz({x} mm) {{ k = turn(spin(rect(5.5 mm, 3.5 mm, center: [0, 34.7 mm]), count: 20), {t} deg) }}
  knob{i} = extrude(knob{i}_plan, {w} mm)
'''
part('tire','Tire with knobs','"Rubber" (density: 1100 kg/m3)','#35373b',BUY('Soft tire of the RC wheel, owned','26 g'),'''  sketch half on xy { r = polygon([[12.1 mm, 22.6 mm], [33.9 mm, 22.6 mm], [33.9 mm, 24.6 mm], [36.5 mm, 24.6 mm], [36.5 mm, 30 mm], [33 mm, 34 mm], [13 mm, 34 mm], [9.5 mm, 30 mm], [9.5 mm, 24.6 mm], [12.1 mm, 24.6 mm]]) }
  tire = revolve(half, axis: x)
'''+knob(1,12.5,5.5,0)+knob(2,20,6,9)+knob(3,28,5.5,0)+WHEEL_HUB)

part('caster_plate','Small caster, plate','"1018 steel"','#b9bcbf',BUY('Swivel caster with a black wheel, 42.1 mm high, owned','35 g'),'''  sketch plate_plan on xy(40.1 mm) { p = rect(32 mm, 38 mm, center: [0, 70 mm], corner: 3 mm) }
  plate = extrude(plate_plan, 1.95 mm)
  frame swivel = place(origin: [0, 70 mm, 40 mm], z: [0, 0, 1], x: [1, 0, 0])
'''+O)
part('caster_yoke','Small caster, fork','"1018 steel"','#a9adb1',BUY('Part of the caster','20 g'),'''  // rough: read from a photo. The origin is the swivel's axis at z = 40
  sketch ring_plan on xy(-4.6 mm) { p = circle(d: 24 mm) }
  ring = extrude(ring_plan, 4.5 mm)
  sketch side_plan on yz(7.5 mm) { s = polygon([[-10 mm, -4 mm], [10.5 mm, -4 mm], [12.5 mm, -27.5 mm], [4 mm, -27.5 mm]], corner: [0, 0, 4 mm, 4 mm]) - circle(d: 4.1 mm, center: [8 mm, -24 mm]) }
  side = extrude(side_plan, 1.5 mm)
  side_left = mirror(side, across: yz)
  frame swivel = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame pin = place(origin: [0, 8 mm, -24 mm], z: [1, 0, 0], x: [0, 1, 0])
''')
part('caster_wheel','Small caster, wheel','"Rubber" (density: 1100 kg/m3)','#1b1c20',BUY('Part of the caster','12 g'),'''  sketch disc on yz(-6.5 mm) { c = circle(d: 32 mm) }
  disc = extrude(disc, 13 mm)
  sketch pin_plan on yz(-9.5 mm) { c = circle(d: 4 mm) }
  pin = extrude(pin_plan, 19 mm)
  color pin "#b9bcbf"
'''.replace('sketch disc on','sketch disc_plan on').replace('extrude(disc,','extrude(disc_plan,')+HUB)

s='partdown 3\nassembly "Rusty lower deck and gear drive" {\n  use deck = part("deck.part")\n'
for a in('battery_base','battery'):
    s+=f'  use {a} = part("{a}.part")\n  joint {a}_on = fixed(deck.o, {a}.lowered, same_way: true)\n'
for k,m in(('r',''),('l',', mirror: yz')):
    s+=f'''  use servo_{k} = part("servo.part"{m})
  joint servo_{k}_on = fixed(deck.o, servo_{k}.o, same_way: true)
  use bearing_near_{k} = part("bearing.part"{m})
  joint bearing_near_{k}_on = fixed(deck.axle_{k}, bearing_near_{k}.hub_near, same_way: true)
  use bearing_far_{k} = part("bearing.part"{m})
  joint bearing_far_{k}_on = fixed(deck.axle_{k}, bearing_far_{k}.hub_far, same_way: true)
  use big_{k} = part("big_gear.part"{m})
  joint drive_{k} = revolute(servo_{k}.shaft, big_{k}.hub, same_way: true)
  use star_{k} = part("star.part"{m})
  joint star_{k}_on = fixed(big_{k}.hub, star_{k}.hub, same_way: true)
  // 45 and 15 teeth: the wheel turns three times as fast as the servo, the other way round
  use small_{k} = part("small_gear.part"{m})
  joint wheel_{k} = revolute(deck.axle_{k}, small_{k}.hub, same_way: true, follows: drive_{k}, ratio: -3)
'''
    for n in('axle','rim','tire'):
        s+=f'  use {n}_{k} = part("{n}.part"{m})\n  joint {n}_{k}_on = fixed(small_{k}.hub, {n}_{k}.hub, same_way: true)\n'
s+='''  use caster_plate = part("caster_plate.part")
  joint caster_plate_on = fixed(deck.o, caster_plate.o, same_way: true)
  use caster_yoke = part("caster_yoke.part")
  joint swivel = revolute(caster_plate.swivel, caster_yoke.swivel, same_way: true)
  use caster_wheel = part("caster_wheel.part")
  joint roll = revolute(caster_yoke.pin, caster_wheel.hub, same_way: true)
}
'''
W('main.asm',s)
S='/home/user/63bc4948-ab79-4d07-a8f4-f03866151572/project/'
for a in('battery_base','battery'):
    t=open(S+a+'.part.txt').read(); i=t.rindex('}')
    W(a+'.part',t[:i]+'  // why: this deck is 11 mm higher than in the body model\n  frame lowered = place(origin: [0, 0, -11 mm], z: [0, 0, 1], x: [1, 0, 0])\n}\n')
json.dump({"title":"Rusty gear drive, draft","units":"metric","couldInjure":True,"risks":[],"suggest":[{"title":"Try it","about":"See the gears turn and drive a lap"}]},open('project/design.json','w'))

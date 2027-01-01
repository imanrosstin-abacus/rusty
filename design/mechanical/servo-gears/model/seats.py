"""Seats for the temperature, light and flip sensors, from Iman's caliper photos (2026-12-31). Run after front.py: python3 seats.py"""
import os
os.chdir('project')
def ed(f,prs):
    s=open(f).read()
    for a,b in prs:
        assert s.count(a)==1,(f,s.count(a),a[:70]); s=s.replace(a,b)
    open(f,'w').write(s)
O='  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])\n'
DHT='origin: [-74.5 mm, -82.2 mm, 89 mm], z: [-0.7897, -0.4693, 0.3951], x: [0.5109, -0.8597, 0]'
# 1. Temperature: two rails in the shell's front corner on the ESP32's side. The board slides in from below
ed('shell.part.txt',[('  // Trim everything back',f"""  // The DHT11's rails. Its board slides in from below, blue housing towards the slits
  frame dht_at = place({DHT})
  sketch dht_body_plan on dht_at {{ b = rect(20 mm, 32 mm, center: [0, 0.3 mm], corner: 1 mm) }}
  dht_body = extrude(dht_body_plan, 12.6 mm, from: -13.6 mm)

  // Trim everything back"""),
('  // why: the shell drops straight',f"""  sketch dht_room_plan on dht_at {{ r = rect(15.5 mm, 40 mm, center: [0, -5.2 mm]) }}
  dht_room = cut(dht_room_plan, depth: 8.5 mm, from: 3 mm)
  sketch dht_back_plan on dht_at {{ r = rect(12.5 mm, 40 mm, center: [0, -5.2 mm]) }}
  dht_back = cut(dht_back_plan, depth: 8 mm, from: 8 mm)
  // why 2.5 mm wide: narrower than the vents, so that a small finger is meant to stay out
  sketch dht_slit_plan on dht_at {{ s = repeat(slot(from: [0, -0.5 mm], to: [0, 11.5 mm], width: 2.5 mm), at: [[-4.8 mm, 0], [0, 0], [4.8 mm, 0]]) }}
  dht_slits = cut(dht_slit_plan, depth: 7 mm, from: -3 mm)
  // A bump of 0.5 mm on each side is meant to keep the board from sliding out
  sketch dht_nub_plan on dht_at {{ n = rect(1.2 mm, 1 mm, center: [7.65 mm, -15.4 mm]) + rect(1.2 mm, 1 mm, center: [-7.65 mm, -15.4 mm]) }}
  dht_nub = extrude(dht_nub_plan, 4 mm, from: -12.5 mm)

  // why: the shell drops straight""")])
open('dht.part.txt','w').write(f"""partdown 3
part "Temperature sensor" {{
  material "FR4" (density: 1850 kg/m3)
  color "#2c6fb3"
  mass 4 g
  bought
  designation "DHT11 on a board, owned"
  // Measured: 29.5 mm long, about 14.3 mm wide. rough: 6.5 mm thick
  frame at = place({DHT})
  sketch board_plan on at {{ b = rect(14.3 mm, 29.5 mm, center: [0, 0]) }}
  board = extrude(board_plan, 1.6 mm, from: -11 mm)
  sketch house_plan on at {{ h = rect(12 mm, 16 mm, center: [0, 6.5 mm]) }}
  house = extrude(house_plan, 5 mm, from: -9.5 mm)
  sketch plug_plan on at {{ p = rect(7.7 mm, 17 mm, center: [0, -19.5 mm]) }}
  plug = extrude(plug_plan, 2.6 mm, from: -9.5 mm)
  color board "#1d2f4f"
{O}}}
""")
# 2. Light: a clip under the lidar mast holds the board upright below the left roof slots
ed('mast.part.txt',[('  frame print_bed',"""  // The light sensor's clip, below the left slots in the roof. Its board goes in from below, disc first
  sketch light_plan on xy(134 mm) { c = rect(29.5 mm, 10 mm, center: [-17.75 mm, 51.5 mm]) - rect(7 mm, 8 mm, center: [-22.5 mm, 53 mm]) }
  light_arm = extrude(light_plan, 4 mm)
  sketch light_posts_plan on xy(135 mm) { c = rect(3.5 mm, 7 mm, center: [-14.25 mm, 50 mm]) + rect(3.5 mm, 7 mm, center: [-30.75 mm, 50 mm]) }
  light_posts = extrude(light_posts_plan, 18.9 mm, down: true)
  sketch light_slot_plan on xy(136.4 mm) { r = rect(15.5 mm, 2.2 mm, center: [-22.5 mm, 50.5 mm]) }
  light_slot = cut(light_slot_plan, depth: 30 mm)
  sketch light_room_plan on xy(136.4 mm) { r = rect(13 mm, 7 mm, center: [-22.5 mm, 53.5 mm]) }
  light_room = cut(light_room_plan, depth: 30 mm)
  sketch light_nub_plan on xy(117.5 mm) { n = rect(1.2 mm, 1 mm, center: [-15.3 mm, 49.3 mm]) + rect(1.2 mm, 1 mm, center: [-29.7 mm, 49.3 mm]) }
  light_nub = extrude(light_nub_plan, 1 mm, down: true)
  frame print_bed""")])
open('light.part.txt','w').write(f"""partdown 3
part "Light sensor" {{
  material "FR4" (density: 1850 kg/m3)
  color "#c9a13b"
  mass 2 g
  bought
  designation "KY-018 light sensor, owned"
  // Measured: 24.5 mm from the disc's tip to the plug end. By photo: board 18.3 x 14.8 mm
  sketch board_plan on xz(-49.7 mm) {{ b = rect(14.8 mm, 18.3 mm, center: [-22.5 mm, 127.1 mm]) }}
  board = extrude(board_plan, 1.6 mm, down: true)
  sketch disc_plan on xz(-49.9 mm) {{ d = circle(d: 5 mm, center: [-22.5 mm, 139.8 mm]) + rect(3 mm, 5 mm, center: [-22.5 mm, 136.5 mm]) }}
  disc = extrude(disc_plan, 1.5 mm, down: true)
  sketch plug_plan on xz(-51.2 mm) {{ p = rect(7.7 mm, 16.5 mm, center: [-22.5 mm, 113.7 mm]) }}
  plug = extrude(plug_plan, 4 mm, down: true)
  color board "#1b1c20"
  color plug "#1b1c20"
{O}}}
""")
# 3. Flip: a small separate seat on the deck, above the caster. Two M3 x 8 from above, one M2.5 x 6 for the board
ed('deck.part.txt',[('  frame body = place(',"""  // The flip sensor's seat: two M3 x 8 screws from above cut their own thread here, in the thick part over the caster
  flip_screws = hole(deck.top, at: [[0, 57 mm], [0, 83 mm]], d: 2.8 mm, depth: 9 mm)
  frame body = place(""")])
open('flip_seat.part.txt','w').write(f"""partdown 3
part "Flip sensor seat" {{
  material "PETG"
  color "#4b2f45"
  made by print(walls: 3, infill: 30)
  // why: a small separate part, so that its tilt can change without printing the deck again
  sketch base_plan on xy(66 mm) {{ b = rect(34 mm, 18.6 mm, center: [6.75 mm, 70 mm], corner: 1.5 mm) + slot(from: [0, 57 mm], to: [0, 83 mm], width: 9 mm) - circle(d: 3.4 mm, center: [0, 57 mm]) - circle(d: 3.4 mm, center: [0, 83 mm]) }}
  base = extrude(base_plan, 3 mm)
  // why: wire ends of about 2 mm stick out below the board, so it rests on its long edges and around its hole
  sketch rest_plan on xy(68.9 mm) {{ r = rect(31 mm, 1.6 mm, center: [6.75 mm, 63.8 mm]) + rect(31 mm, 1.6 mm, center: [6.75 mm, 76.2 mm]) + circle(d: 6 mm, center: [15.5 mm, 70 mm]) }}
  rest = extrude(rest_plan, 3.3 mm)
  sketch side_plan on xy(68.9 mm) {{ w = rect(12 mm, 1.7 mm, center: [14 mm, 61.85 mm]) + rect(12 mm, 1.7 mm, center: [14 mm, 78.15 mm]) }}
  side = extrude(side_plan, 4.9 mm)
  sketch screw_plan on xy(72.2 mm) {{ c = circle(d: 2.1 mm, center: [15.5 mm, 70 mm]) }}
  screw = cut(screw_plan, depth: 10 mm)
  frame print_bed = place(base.bottom, at: [0, 0])
{O}}}
""")
open('flip.part.txt','w').write(f"""partdown 3
part "Flip sensor" {{
  material "FR4" (density: 1850 kg/m3)
  color "#d2a531"
  mass 4 g
  bought
  designation "Tilt switch on a board, owned"
  // Measured: 45 mm from the tube's tip to the plug end, about 8 mm thick. By photo: board 31.5 x 14 mm, tube 9 degrees up
  sketch board_plan on xy(72.25 mm) {{ b = rect(31.5 mm, 14 mm, center: [6.75 mm, 70 mm]) - circle(d: 2.9 mm, center: [15.5 mm, 70 mm]) }}
  board = extrude(board_plan, 1.6 mm)
  sketch parts_plan on xy(73.8 mm) {{ p = rect(9 mm, 9.5 mm, center: [3 mm, 70 mm]) }}
  parts = extrude(parts_plan, 4.4 mm)
  frame tube_at = place(origin: [-8 mm, 70 mm, 76.6 mm], z: [-0.9877, 0, 0.1564])
  sketch tube_plan on tube_at {{ t = circle(d: 5 mm) }}
  tube = extrude(tube_plan, 14.5 mm, from: -2 mm)
  sketch plug_plan on xy(73.8 mm) {{ p = rect(16 mm, 7.7 mm, center: [27.5 mm, 70 mm]) }}
  plug = extrude(plug_plan, 2.6 mm)
  color board "#1b1c20"
  color parts "#2c6fb3"
  color plug "#1b1c20"
{O}}}
""")
s=open('main.asm.txt').read(); a='  use mic = part("mic.part")'; assert s.count(a)==1
add=''
for n,f in (('dht','deck.body'),('light','deck.body'),('flip_seat','deck.o'),('flip','deck.o')):
    add+=f'  use {n} = part("{n}.part")\n  joint {n}_on = fixed({f}, {n}.o, same_way: true)\n'
open('main.asm.txt','w').write(s.replace(a,add+a))

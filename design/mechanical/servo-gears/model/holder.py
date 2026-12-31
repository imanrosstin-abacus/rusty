"""Adds the holder for the soldered board, and draws the board instead of the breadboard. Run after skirt.py."""
import json
# In both parts: the tray's top is z = 0, the board's middle is x = y = 0, and the USB end is at the back (+y)
HOLDER='''partdown 3
part "Holder for the wiring board" {
  material "PETG"
  color "#4b2f45"
  made by print(walls: 4, infill: 30, supports: false)
  // Read from Iman's caliper photos, 2026-12-31: 70 x 50 mm, within about 0.5 mm. rough: 1.6 mm thick is the usual size, not measured
  param length = 70.8 mm in 70..72 mm "Room for the board's length"
  param width = 50.8 mm in 50..52 mm "Room for the board's width"
  param air = 3 mm in 3..4 mm "Air under the board for the solder joints"
  let front = -35.4 mm

  // The board lies on this frame. why: the inside is open, so that legs and wires below don't touch anything
  sketch frame_plan on xy { f = rect(width + 3.6 mm, length + 1.8 mm, center: [0, front + length / 2 - 0.9 mm], corner: 1 mm) - rect(45.6 mm, 62 mm, corner: 2 mm) }
  base = extrude(frame_plan, air)
  // Low walls keep the board from sliding
  sketch walls_plan on xy { w = rect(1.8 mm, length + 1.8 mm, center: [-width / 2 - 0.9 mm, front + length / 2 - 0.9 mm]) + rect(1.8 mm, length + 1.8 mm, center: [width / 2 + 0.9 mm, front + length / 2 - 0.9 mm]) + rect(width + 3.6 mm, 1.8 mm, center: [0, front - 0.9 mm]) }
  walls = extrude(walls_plan, air + 1.6 mm)

  // Two arms along the back end. Pull them back a little to let the board out.
  // why: they lie flat on the printer, so they bend along the layers instead of across them
  sketch arm_plan on xy { a = rect(21 mm, 1.8 mm, center: [-width / 2 + 8.7 mm, front + length + 1.5 mm]) + rect(4 mm, 6 mm, center: [-width / 2 + 0.2 mm, front + length - 0.6 mm]) }
  arm = extrude(arm_plan, 7.6 mm)
  arm_other = mirror(arm, across: yz)
  // The room for the board, cut out of the arm's root
  sketch room_plan on xy(air) { r = rect(width, length, center: [0, front + length / 2]) }
  room = cut(room_plan, depth: 10 mm, from: -10 mm)
  // why: a sloped top pushes the arm aside when the board is pressed down
  sketch hook_side on yz(-width / 2 + 13.2 mm) { h = polygon([[front + length + 1 mm, 5 mm], [front + length - 0.4 mm, 5 mm], [front + length - 1.4 mm, 6 mm], [front + length + 0.6 mm, 7.6 mm], [front + length + 1 mm, 7.6 mm]]) }
  hook = extrude(hook_side, 6 mm)
  hook_other = mirror(hook, across: yz)

  // The front end slides under these two lips. why: 2 mm of room for a 1.6 mm board, so that it can go in at a slant
  sketch lip_side on yz(-width / 2 - 1.8 mm) { l = polygon([[front - 1.8 mm, 0], [front, 0], [front, 5 mm], [front + 1.6 mm, 6.6 mm], [front + 1.6 mm, 7.6 mm], [front - 1.8 mm, 7.6 mm]]) }
  lip = extrude(lip_side, 9 mm)
  lip_other = mirror(lip, across: yz)

  // Two M3 x 10 screws from above, with nuts under the tray. The back one reaches out between the arms and stays clear of the tray's leg
  sketch ears_plan on xy { e = slot(from: [3 mm, -42 mm], to: [3 mm, -36 mm], width: 9 mm) + rect(8 mm, 14 mm, center: [0, 40.5 mm]) + slot(from: [0, 43.5 mm], to: [12 mm, 43.5 mm], width: 8 mm) }
  ears = extrude(ears_plan, air)
  sketch screws_plan on xy { s = circle(d: 3.4 mm, center: [3 mm, -42 mm]) + circle(d: 3.4 mm, center: [12 mm, 43.5 mm]) }
  screws = cut(screws_plan)
  frame o = place(origin: [36 mm, 1 mm, -95 mm], z: [0, 0, 1])
}
'''
BOARD='''partdown 3
part "ESP32 on the wiring board" {
  material "FR4" (density: 1850 kg/m3)
  color "#1d6b4c"
  mass 30 g
  bought
  designation "Board with holes, 5 x 7 cm, ESP32-DevKitC and plugs"
  // rough: only the board is measured. Heights are from design/wiring/board.md
  sketch plan on xy(3 mm) { b = rect(50 mm, 70 mm) - repeat(circle(d: 2 mm), at: [[-23 mm, -32.9 mm], [23 mm, -32.9 mm], [-23 mm, 32.9 mm], [23 mm, 32.9 mm]]) }
  board = extrude(plan, 1.6 mm)
  sketch sockets_plan on board.top { s = rect(2.5 mm, 51 mm, center: [-12.7 mm, -3.7 mm]) + rect(2.5 mm, 51 mm, center: [12.7 mm, -3.7 mm]) }
  sockets = extrude(sockets_plan, 8.5 mm)
  color sockets "#26272a"
  sketch esp_plan on sockets.top { e = rect(28 mm, 55 mm, center: [0, -2 mm]) }
  esp = extrude(esp_plan, 4 mm)
  color esp "#26272a"
  sketch can_plan on esp.top { e = rect(16 mm, 18 mm, center: [0, -19 mm]) }
  can = extrude(can_plan, 3 mm)
  color can "#c9ccd0"
  sketch plugs_plan on board.top { p = rect(5.8 mm, 9.9 mm, center: [19.05 mm, -24.1 mm]) + rect(5.8 mm, 17.5 mm, center: [19.05 mm, 2.5 mm]) + rect(5.8 mm, 14.9 mm, center: [19.05 mm, 20.3 mm]) }
  plugs = extrude(plugs_plan, 7 mm)
  color plugs "#eceae4"
  frame o = place(origin: [36 mm, 1 mm, -95 mm], z: [0, 0, 1])
}
'''
import os
open('project/board_holder.part.txt','w').write(HOLDER); open('project/wiring_board.part.txt','w').write(BOARD)
if os.path.exists('project/breadboard.part.txt'): os.remove('project/breadboard.part.txt')
m=open('project/main.asm.txt').read()
a='  use breadboard = part("breadboard.part")\n  joint breadboard_on = fixed(deck.body, breadboard.o, same_way: true)\n'; assert a in m
m=m.replace(a,'  use board_holder = part("board_holder.part")\n  joint board_holder_on = fixed(deck.body, board_holder.o, same_way: true)\n  use wiring_board = part("wiring_board.part")\n  joint wiring_board_on = fixed(deck.body, wiring_board.o, same_way: true)\n')
open('project/main.asm.txt','w').write(m)
t=open('project/tray.part.txt').read()
def r(a,b):
    global t; assert t.count(a)==1,a; t=t.replace(a,b)
r('the breadboard on the left','the wiring board on the left, in its own holder')
r('  // Cables pass at the front','''  // The wiring board's holder: M3 screws with nuts below
  // why: a separate part, because the tray is printed upside down on its flat top
  holder_screws = hole(tray.top, at: [[-33 mm, -43 mm], [-24 mm, 42.5 mm]], d: 3.4 mm)
  // Cables pass at the front''')
open('project/tray.part.txt','w').write(t)
json.dump({"title":"Hold the wiring board","reason":"Your board arrived and measures 50 x 70 mm, so the breadboard is gone and the board gets its own holder on the tray."},open('project/change.json','w'))

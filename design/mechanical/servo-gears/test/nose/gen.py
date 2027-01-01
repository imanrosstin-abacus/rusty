"""Nose test 3: the nose area of the shell, upside down like the shell itself, plus a printed stand-in for the M4 x 60 axle screw.
Run after ../../model/front.py and seats.py."""
import json
VERSION='3'
P='/home/user/nosetest/p3/'
s=open('/home/user/drive/project/shell.part.txt').read()
s=s.replace('part "Body shell"','part "Nose test"').replace('#c9532c','#d0342c')
i=s.index('  frame print_bed')
s=s[:i]+'''  // Only the area around the nose is left, from the bar below the first grille row to just above the display's lower edge
  sketch window_plan on xz(99 mm) { a = rect(48 mm, 40.3 mm, center: [0, 69.85 mm]) }
  window = cut(window_plan, outside: true)
  sketch back_plan on xy(60 mm) { a = rect(200 mm, 300 mm, center: [0, 47 mm]) }
  back = cut(back_plan, depth: 300 mm, both: true)
  // why: only here, because the cut ends of the grille's rows would hang in the air
  sketch ends_plan on xy(49.7 mm) { a = rect(7.9 mm, 2.4 mm, center: [20.05 mm, -115.5 mm]) + rect(7.9 mm, 2.4 mm, center: [-20.05 mm, -115.5 mm]) }
  ends = extrude(ends_plan, 7 mm)
  // why: only here. It prints upside down like the whole shell, so it stands on these two legs
  sketch legs_plan on yz(18 mm) { a = polygon([[-121 mm, 88.47 mm], [-99 mm, 88.47 mm], [-99 mm, 85 mm], [-104 mm, 80 mm], [-117 mm, 77 mm], [-121 mm, 82 mm]]) }
  leg_right = extrude(legs_plan, 6 mm)
  leg_left = mirror(leg_right, across: yz)
  frame number_at = place(origin: [-20.4 mm, -113.2 mm, 60 mm], z: [0, 1, 0], x: [-1, 0, 0])
  sketch number_plan on number_at { n = text("'''+VERSION+'''", height: 7 mm, font: sans, at: [0, 0], align: center) }
  number = extrude(number_plan, 3.4 mm, from: -2.6 mm)
  frame print_bed = place(origin: [0, -110 mm, 88.47 mm], z: [0, 0, 1], x: [1, 0, 0])
'''+s[s.index('  frame o = place',i):]
open(P+'nose.part.txt','w').write(s)
# Rods: x = 0 is the underside of the head, the rod points to -x. Two thicknesses, because printers differ by about 0.1 mm
G=[42,44.5,47,49.5,52]     # where each notch starts, from the head
for n,d in (('1',3.7),('2',3.85)):
    notch=' + '.join(f'rect(1.4 mm, 3 mm, center: [{-(g+.7):.2f} mm, {sg}2.85 mm])' for g in G for sg in ('','-'))
    open(P+f'rod{n}.part.txt','w').write(f'''partdown 3
part "Test axle {n}" {{
  material "PETG"
  color "#2f62b5"
  // why: lies flat, so its layers run along the rod. A standing one would snap between two layers
  made by print(walls: 5, infill: 100, supports: false)
  sketch rod_plan on yz(-56 mm) {{ c = circle(d: {d} mm) }}
  rod = extrude(rod_plan, 57 mm)
  tip = chamfer(edges(rod.start), 0.5 mm)
  sketch head_plan on yz {{ c = circle(d: 8 mm) }}
  head = extrude(head_plan, 9 mm)
  // Flat sides, to lie on the plate and to carry the number
  sketch under_plan on xy(-1.5 mm) {{ a = rect(200 mm, 20 mm) }}
  under = cut(under_plan, depth: 10 mm)
  sketch over_plan on xy(3.2 mm) {{ a = rect(200 mm, 20 mm) }}
  over = cut(over_plan, depth: 10 mm, from: -10 mm)
  // Notches on both sides, so that 2.7 mm are left in the middle
  sketch notch_plan on xy {{ a = {notch} }}
  notches = cut(notch_plan, depth: 20 mm, both: true)
  sketch number_plan on xy(3.2 mm) {{ n = text("{n}", height: 4.5 mm, font: sans, at: [4.5 mm, 0], align: center) }}
  number = cut(number_plan, depth: 0.5 mm)
  frame print_bed = place(origin: [-25 mm, 0, -1.5 mm], z: [0, 0, -1], x: [1, 0, 0])
  frame hub = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}}
''')
# Clips: slide into a notch. x = 0 is the clip's face towards the wheel, its collar reaches +x and touches the bearing's inner ring only
for n,b in (('a',1.0),('b',2.25)):
    open(P+f'clip_{n}.part.txt','w').write(f'''partdown 3
part "Clip with {b:g} mm collar" {{
  material "PETG"
  color "#f2f2f0"
  made by print(walls: 4, infill: 100, supports: false)
  // why: it turns with the rod, and the servo's beam is only 6.6 mm from the middle. So it stays within 6 mm
  sketch body_plan on yz(-1.2 mm) {{
    o = rect(8.4 mm, 9.1 mm, center: [0, -0.75 mm], corner: 2 mm)
    i = polygon([[-1.45 mm, -1.7 mm], [1.45 mm, -1.7 mm], [1.45 mm, 2.05 mm], [1.2 mm, 2.4 mm], [1.2 mm, 2.7 mm], [1.9 mm, 4 mm], [-1.9 mm, 4 mm], [-1.2 mm, 2.7 mm], [-1.2 mm, 2.4 mm], [-1.45 mm, 2.05 mm]])
    clip_shape = o - i
  }}
  body = extrude(body_plan, 1.2 mm)
  sketch collar_plan on yz(-0.1 mm) {{ c = circle(d: 6.4 mm) - rect(4.1 mm, 8 mm, center: [0, 2.3 mm]) }}
  collar = extrude(collar_plan, {b+.1:g} mm)
  // why: this slit lets the two legs give way when the clip snaps on
  sketch slit_plan on yz {{ a = rect(1 mm, 2.5 mm, center: [0, -2.8 mm]) }}
  slit = cut(slit_plan, depth: 20 mm, both: true)
  frame print_bed = place(origin: [-1.2 mm, 0, -0.75 mm], z: [-1, 0, 0], x: [0, 1, 0])
  frame hub = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}}
''')
def at(n,x,y,z=90): return f'  use {n} = part("{n}.part")\n  frame at_{n} = place(origin: [{x} mm, {y} mm, {z} mm], z: [1, 0, 0], x: [0, 1, 0])\n  joint j_{n} = fixed(at_{n}, {n}.hub, same_way: true)\n'
open(P+'main.asm.txt','w').write('partdown 3\nassembly "Rusty nose test 3 with test axle" {\n  use nose = part("nose.part")\n'+at('rod1',25,-70)+at('rod2',25,-55)+at('clip_a',-15,-40)+at('clip_b',10,-40)+'}\n')
d=json.load(open(P+'design.json')); d['title']='Rusty nose test 3'; json.dump(d,open(P+'design.json','w'))

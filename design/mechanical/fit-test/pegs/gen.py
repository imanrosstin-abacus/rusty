"""Writes the peg test: four long hex pegs, one for each width."""
import math,json
W=(11.7,11.85,12.0,12.15); X=(-51,-17,17,51)
hexa=lambda w:'polygon(['+', '.join(f'[{w/math.sqrt(3)*math.cos(math.radians(60*k)):.3f} mm, {w/math.sqrt(3)*math.sin(math.radians(60*k)):.3f} mm]' for k in range(6))+'])'
for i,w in enumerate(W,1):
    open(f'project/peg{i}.part.txt','w').write(f'''partdown 3
part "Peg {i}" {{
  material "PETG"
  color "#f4f4f2"
  made by print(walls: 4, infill: 25, supports: false)
  or made by print(process: "SLS"), material "PA12"
  // Round handle that stays outside the wheel
  sketch grip on xy {{ c = circle(d: 28 mm) }}
  handle = extrude(grip, 5 mm)
  // {w} mm across the flats, long enough to reach the pocket deep inside the rim
  sketch six on xy(4 mm) {{ p = {hexa(w)} }}
  peg = extrude(six, 27 mm)
  peg_edge = chamfer(edges(peg.end), 0.5 mm)
  // Way through for the axle screw
  bore = hole(handle.bottom, at: [[0 mm, 0 mm]], d: 4.4 mm)
  sketch names on handle.top {{ t = text("{i}", height: 5.5 mm, font: bold, at: [0 mm, -12.4 mm], align: center) }}
  number = cut(names, depth: 0.6 mm)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
  frame print_bed = place(handle.bottom, at: [0, 0])
}}
''')
s='partdown 3\nassembly "Rusty peg test" {\n'
for i,x in enumerate(X,1):
    s+=f'  use p{i} = part("peg{i}.part")\n'
    if i>1: s+=f'  frame at{i} = place(origin: [{x-X[0]} mm, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n  joint j{i} = fixed(at{i}, p{i}.o, same_way: true)\n'
open('project/main.asm.txt','w').write(s+'}\n')

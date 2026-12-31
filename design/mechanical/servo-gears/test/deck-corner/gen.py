"""Cuts the right front corner out of the deck; the gears are in ../final-gears. Run after ../model/gen.py and body.py."""
import json
VERSION='5'   # printed on the part, raise it with each new corner
s=open('/home/user/drive/project/deck.part.txt').read(); i=s.index('  frame axle_r =')
s=s.replace('part "Lower deck, simplified"','part "Test corner of the deck"').replace('#e8e8e4','#2f62b5')
i=s.index('  frame axle_r =')
s=s[:i]+'''  // Only the corner with one servo and one wheel is left
  sketch away on xy(20 mm) { a = rect(100 mm, 220 mm, center: [-50 mm, 0]) + rect(200 mm, 60 mm, center: [0, -90 mm]) + rect(200 mm, 80 mm, center: [0, 71 mm]) + rect(40 mm, 220 mm, center: [65.5 mm, 0]) }
  corner = cut(away, depth: 60 mm, from: -50 mm)
  // The number of this test corner, on the outside of the servo's back mount, where nothing touches it
  frame number_face = place(origin: [15.6 mm, 30.454 mm, 45.7 mm], z: [0, 1, 0], x: [-1, 0, 0])
  sketch number_plan on number_face { n = text("'''+VERSION+'''", height: 12 mm, font: sans, at: [0, 0], align: center) }
  number = cut(number_plan, depth: 0.8 mm)
'''+s[i:]
open('project/corner.part.txt','w').write(s)
a='partdown 3\nassembly "Rusty wheel corner test" {\n  use corner = part("corner.part")\n'
open('project/main.asm.txt','w').write(a+'}\n')
d=json.load(open('project/design.json')); d['title']='Rusty deck corner'; json.dump(d,open('project/design.json','w'))

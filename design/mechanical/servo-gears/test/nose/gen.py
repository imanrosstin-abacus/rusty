"""Cuts the nose area out of the shell. Run after ../../model/front.py and seats.py."""
import json,shutil
VERSION='2'
P='/home/user/nosetest/project/'
s=open('/home/user/drive/project/shell.part.txt').read()
s=s.replace('part "Body shell"','part "Nose test"').replace('#c9532c','#d0342c')
i=s.index('  frame print_bed')
s=s[:i]+'''  // Only the area around the nose is left, from the bar below the first grille row to just above the display's lower edge
  sketch window_plan on xz(99 mm) { a = rect(48 mm, 40.3 mm, center: [0, 69.85 mm]) }
  window = cut(window_plan, outside: true)
  sketch back_plan on xy(60 mm) { a = rect(200 mm, 300 mm, center: [0, 47 mm]) }
  back = cut(back_plan, depth: 300 mm, both: true)
  // why: only here, so that the test stands on the plate
  sketch stand_plan on xy(49.7 mm) { a = rect(48 mm, 17.5 mm, center: [0, -109.75 mm]) }
  stand = extrude(stand_plan, 1.6 mm)
  sketch ends_plan on xy(49.7 mm) { a = rect(7.9 mm, 2.4 mm, center: [20.05 mm, -115.5 mm]) + rect(7.9 mm, 2.4 mm, center: [-20.05 mm, -115.5 mm]) }
  ends = extrude(ends_plan, 7 mm)
  frame number_at = place(origin: [-20.4 mm, -113.2 mm, 60 mm], z: [0, 1, 0], x: [-1, 0, 0])
  sketch number_plan on number_at { n = text("'''+VERSION+'''", height: 7 mm, font: sans, at: [0, 0], align: center) }
  number = extrude(number_plan, 3.4 mm, from: -2.6 mm)
  frame print_bed = place(origin: [0, -110 mm, 49.7 mm], z: [0, 0, 1], x: [1, 0, 0])
'''+s[s.index('  frame o = place',i):]
open(P+'nose.part.txt','w').write(s)
open(P+'main.asm.txt','w').write('partdown 3\nassembly "Rusty nose test" {\n  use nose = part("nose.part")\n}\n')
d=json.load(open('/home/user/holdertest/project/design.json')); d['title']='Rusty nose test'; json.dump(d,open(P+'design.json','w'))
shutil.copy('/home/user/holdertest/project/printer.txt',P); shutil.copy('/home/user/holdertest/project/manifest.txt',P)

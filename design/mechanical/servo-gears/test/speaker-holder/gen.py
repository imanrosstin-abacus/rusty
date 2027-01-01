"""Cuts the speaker's holder out of the face frame. Run after ../../model/mouth.py."""
import json,shutil
VERSION='1'
P='/home/user/speakertest/project/'
s=open('/home/user/drive/project/face.part.txt').read()
s=s.replace('part "Face frame"','part "Speaker holder test"').replace('#4b2f45','#2f62b5')
i=s.index('  frame o = place')
s=s[:i]+'''  // Only the lower part with the speaker's holder is left. Its back edges end where the tray's front legs begin
  sketch top_away on xy(137.5 mm) { a = rect(200 mm, 200 mm) }
  no_mask = cut(top_away, depth: 120 mm, both: true)
  sketch back_away on xy(60 mm) { a = rect(200 mm, 200 mm, center: [0, 36 mm]) }
  no_feet = cut(back_away, depth: 200 mm, both: true)
  sketch side_away on xy(60 mm) { a = rect(20 mm, 80 mm, center: [56 mm, -70 mm]) + rect(20 mm, 80 mm, center: [-56 mm, -70 mm]) }
  no_screws = cut(side_away, depth: 200 mm, both: true)
  // why: only here, so that the test prints flat on its front without supports
  sketch feet_plan on xz(97.7 mm) { a = rect(2.2 mm, 41.5 mm, center: [44.9 mm, 56.75 mm]) + rect(2.2 mm, 41.5 mm, center: [-44.9 mm, 56.75 mm]) }
  feet = extrude(feet_plan, 5.7 mm, down: true)
  sketch feet2_plan on xz(97.7 mm) { a = repeat(rect(4 mm, 11 mm), at: [[42.5 mm, 41 mm], [-42.5 mm, 41 mm], [42.5 mm, 70 mm], [-42.5 mm, 70 mm]]) }
  feet2 = extrude(feet2_plan, 1.8 mm, down: true)
  frame number_face = place(origin: [46 mm, -86 mm, 66 mm], z: [1, 0, 0], x: [0, 1, 0])
  sketch number_plan on number_face { n = text("'''+VERSION+'''", height: 9 mm, font: sans, at: [0, 0], align: center) }
  number = cut(number_plan, depth: 0.8 mm)
  frame print_bed = place(origin: [0, -97.7 mm, 55 mm], z: [0, -1, 0], x: [1, 0, 0])
'''+s[i:]
open(P+'holder.part.txt','w').write(s)
open(P+'main.asm.txt','w').write('partdown 3\nassembly "Rusty speaker holder test" {\n  use holder = part("holder.part")\n}\n')
d=json.load(open('/home/user/holdertest/project/design.json')); d['title']='Rusty speaker holder test'; json.dump(d,open(P+'design.json','w'))
shutil.copy('/home/user/holdertest/project/printer.txt',P); shutil.copy('/home/user/holdertest/project/manifest.txt',P)

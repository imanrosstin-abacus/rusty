"""The speaker as Rusty's mouth, the motion sensor as its nose, openings above the microphone. Runs last, after cover.py. Body parts are drawn 11 mm lower than they sit."""
import shutil,os,json,sys
V='g'  # a to f were earlier drafts: grins, an A shape, and the motion sensor in a front corner
os.chdir('/home/user/drive/project')
def cut(n,a,b,new):
    s=open(n).read(); assert s.count(a)==1,(n,a); i=s.index(a); j=s.index(b,i); open(n,'w').write(s[:i]+new+s[j:])
SZ=55.5; SF=96.0; NZ=22.5
cut('speaker.part.txt','  sketch plan on','  frame o',f'''  // Measured: 84.5 x 43 x 32.4 mm, with a domed back
  sketch plan on xz({SF} mm) {{ s = rect(84.5 mm, 43 mm, center: [0, {SZ} mm], corner: 21 mm) }}
  box = extrude(plan, 32.4 mm, down: true)
  back = fillet(edges(box.end), 16 mm)
''')
cut('sonar.part.txt','  sketch board_plan','  color board',f'''  frame aim = place(origin: [0, -87 mm, {NZ} mm], z: [0, -0.9848, 0.1736], x: [1, 0, 0])
  sketch board_plan on aim {{ b = rect(45 mm, 20 mm) }}
  board = extrude(board_plan, 1.6 mm)
  sketch cans_plan on aim {{ c = circle(d: 16 mm, center: [13 mm, 0]) + circle(d: 16 mm, center: [-13 mm, 0]) }}
  cans = extrude(cans_plan, 12 mm, from: 1.5 mm)
''')
# why: the sensor sits in the shell, in a front corner above the tire, because its back carries parts of up to about 10 mm (rough)
# and its dome sticks out of the shell, which lifts straight up. The stop switch and charging socket sit in the shell too
P='origin: [62 mm, -75 mm, 74 mm], z: [0.707, -0.7072, 0], x: [0.7072, 0.707, 0]'
if V=='g': P='origin: [0, -107.6 mm, 75 mm], z: [0, -1, 0], x: [1, 0, 0]'  # Iman: the motion sensor as a nose
PL='origin: [-62 mm, -75 mm, 74 mm], z: [-0.707, -0.7072, 0], x: [0.7072, -0.707, 0]'
cut('pir.part.txt','  sketch board_plan','  color board',f'''  frame aim = place({P})
  sketch board_plan on aim {{ b = rect(32.5 mm, 24 mm) }}
  board = extrude(board_plan, 1.6 mm)
  sketch dome_plan on aim {{ c = circle(d: 22.8 mm) }}
  dome = extrude(dome_plan, 13 mm, from: 1.5 mm)
  dome_round = fillet(edges(dome.end), 9 mm)
  // rough: room for the parts and plugs on the back
  sketch parts_plan on aim {{ p = rect(24 mm, 20 mm) }}
  parts = extrude(parts_plan, 9.5 mm, from: -9.4 mm)
''')
s=open('drop.part.txt').read(); a='origin: [39 mm, -75.75 mm, 42.1 mm]'; assert a in s
open('drop.part.txt','w').write(s.replace(a,'origin: [35.7 mm, -80 mm, 31 mm]'))
cut('face.part.txt','  // Upright plate for the two lower','  // The picture is 48.96',f'''  // Cheeks beside the speaker carry the mask
  sketch cheek_plan on yz(43.8 mm) {{ c = polygon([[-95 mm, 50 mm], [-95 mm, 78 mm], [-92 mm, 83 mm], [-84 mm, 96.5 mm], [-74 mm, 96.5 mm], [-74 mm, 65 mm], [-56 mm, 65 mm], [-56 mm, 55.1 mm], [-83 mm, 55.1 mm], [-83 mm, 36 mm], [-92.5 mm, 36 mm], [-92.5 mm, 47.5 mm]]) }}
  cheek = extrude(cheek_plan, 2.2 mm)
  // One M3 x 16 screw on each side goes from below through the sensor bar and the deck into this foot, and cuts its own thread
  sketch foot_plan on xy(55.1 mm) {{ f = rect(11 mm, 11 mm, center: [50.5 mm, -61.5 mm], corner: 1.5 mm) - circle(d: 2.8 mm, center: [50.5 mm, -61.5 mm]) }}
  foot = extrude(foot_plan, 9.9 mm)
  cheek_left = mirror(cheek + foot, across: yz)
  sketch ear_plan on lean {{ e = rect(7 mm, 18 mm, center: [42.3 mm, -17 mm]) + rect(7 mm, 18 mm, center: [-42.3 mm, -17 mm]) }}
  ear = extrude(ear_plan, 3 mm, down: true)
  // A lip of 2 mm holds the speaker's rim from the front
  sketch rim_plan on xz({SF+.1} mm) {{ r = rect(85.9 mm, 44.4 mm, center: [0, {SZ} mm], corner: 21.7 mm) + rect(8 mm, 11 mm, center: [37 mm, 41 mm]) + rect(8 mm, 11 mm, center: [-37 mm, 41 mm]) + rect(8 mm, 10 mm, center: [37 mm, 69.5 mm]) + rect(8 mm, 10 mm, center: [-37 mm, 69.5 mm]) - rect(80.5 mm, 39 mm, center: [0, {SZ} mm], corner: 19.4 mm) }}
  rim = extrude(rim_plan, 1.6 mm)
  // why: four wedges follow the speaker's round ends, so that it can't drop or turn, and join the cheeks. The tray's front legs keep it from sliding back
  sketch cradle_plan on xz({SF+.1} mm) {{ r = rect(11.1 mm, 11 mm, center: [38.45 mm, 41 mm]) + rect(11.1 mm, 11 mm, center: [-38.45 mm, 41 mm]) + rect(11.1 mm, 11 mm, center: [38.45 mm, 70 mm]) + rect(11.1 mm, 11 mm, center: [-38.45 mm, 70 mm]) - rect(85.3 mm, 43.8 mm, center: [0, {SZ} mm], corner: 21.4 mm) }}
  cradle = extrude(cradle_plan, 12.5 mm, down: true)
''')
s=open('face.part.txt').read(); i=s.index('  sketch sonar_plan'); j=s.index('  frame o =',i); open('face.part.txt','w').write(s[:i]+s[j:])
open('sensor_bar.part.txt','w').write(f'''partdown 3
part "Sensor bar" {{
  material "PETG"
  color "#4b2f45"
  made by print(walls: 3, infill: 30)
  // Hangs under the deck's two arms and carries the distance sensor and the two drop sensors. rough: the boards' own fixings come once their holes are measured
  frame aim = place(origin: [0, -87 mm, {NZ} mm], z: [0, -0.9848, 0.1736], x: [1, 0, 0])
  // The sensor's two eyes go through this plate, 16.5 mm as in the fit test
  sketch plate_plan on aim {{ p = rect(49 mm, 20.5 mm, center: [0, -0.25 mm], corner: 2 mm) - circle(d: 16.5 mm, center: [13 mm, 0]) - circle(d: 16.5 mm, center: [-13 mm, 0]) }}
  plate = extrude(plate_plan, 2.5 mm, from: 1.7 mm)
  sketch beam_plan on aim {{ p = rect(28 mm, 6 mm, center: [37.5 mm, -3.5 mm]) + rect(28 mm, 6 mm, center: [-37.5 mm, -3.5 mm]) }}
  beam = extrude(beam_plan, 8.7 mm, from: -4.5 mm)
  // why: clamped between the screw's head and the deck's arms, with the face frame's feet on top
  sketch flange_plan on xy(46.9 mm) {{ f = rect(11 mm, 20 mm, center: [50.5 mm, -66 mm], corner: 1.5 mm) + rect(11 mm, 20 mm, center: [-50.5 mm, -66 mm], corner: 1.5 mm) - circle(d: 3.4 mm, center: [50.5 mm, -61.5 mm]) - circle(d: 3.4 mm, center: [-50.5 mm, -61.5 mm]) }}
  flange = extrude(flange_plan, 4 mm)
  sketch leg_plan on yz(48.4 mm) {{ l = polygon([[-85 mm, {NZ-6} mm], [-85 mm, {NZ-1} mm], [-77 mm, 50.9 mm], [-69 mm, 50.9 mm], [-78 mm, {NZ-6} mm]]) }}
  leg = extrude(leg_plan, 3 mm)
  leg_left = mirror(leg, across: yz)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
''')
s=open('deck.part.txt').read(); k=s.index('  face_screws = hole'); s=s[:k]+s[s.index('\n',k)+1:]; i=s.index('  // Wedges aim'); j=s.index("  // The body's parts are drawn",i)
s=s[:i]+'''  // The speaker stands in this notch. Two arms beside it hold the shell and the sensors
  sketch notch_plan on xy(66.5 mm) { n = rect(86 mm, 30.6 mm, center: [0, -79.3 mm]) + rect(63 mm, 31.6 mm, center: [0, -78.8 mm]) }
  notch = cut(notch_plan, depth: 5 mm)
  sketch arm_plan on xy(under) { a = rect(13 mm, 38 mm, center: [50 mm, -63 mm], corner: 2 mm) + rect(13 mm, 38 mm, center: [-50 mm, -63 mm], corner: 2 mm) }
  arms = extrude(arm_plan, 4 mm)
  arm_screws = hole(deck.top, at: [[50.5 mm, -61.5 mm], [-50.5 mm, -61.5 mm]], d: 3.4 mm)
'''+s[j:]; open('deck.part.txt','w').write(s)
CR='path([-40 mm, 75 mm], arc([40 mm, 75 mm], through: [0, 61 mm]), arc([-40 mm, 75 mm], through: [0, 37.5 mm]))'
if V=='a':
    G=f'''  // A wide grin: upright slits look like teeth
  sketch grin_plan on xz(99 mm) {{ g = {CR} & repeat(rect(4 mm, 60 mm), at: grid(center: [0, 58 mm], count: [15, 1], step: [5.8 mm, 1 mm])) }}
'''
elif V in 'cd':
    # why: the shell prints upside down, so each bar is a bridge. Two uprights keep the bridges under 30 mm
    SH=CR if V=='c' else 'rect(78 mm, 34 mm, center: [0, 55.5 mm], corner: 16 mm)'
    GC,GN=(54.5,6) if V=='c' else (56.5,7)
    G=f"""  // Level slits of 4 mm, with two thin uprights that carry the bars
  sketch grin_plan on xz(99 mm) {{ g = {SH} & repeat(rect(90 mm, 4 mm), at: grid(center: [0, {GC} mm], count: [1, {GN}], step: [1 mm, 6 mm])) - rect(1.8 mm, 60 mm, center: [13 mm, 56 mm]) - rect(1.8 mm, 60 mm, center: [-13 mm, 56 mm]) }}
"""
elif V=='g':
    G="""  // Level slits of 4 mm in a plain rectangle, below the nose
  sketch grin_plan on xz(99 mm) { g = repeat(rect(24 mm, 4 mm), at: grid(center: [0, 48 mm], count: [3, 4], step: [25.8 mm, 6 mm])) }
"""
elif V=='f':
    # Iman, 2026-12-31: "Let's just go with good old rectangular grill"
    G=f"""  // Level slits of 4 mm in a plain rectangle. Two uprights keep the bars short, because they print as bridges
  sketch grin_plan on xz(99 mm) {{ g = repeat(rect(24 mm, 4 mm), at: grid(center: [0, 56 mm], count: [3, 6], step: [25.8 mm, 6 mm])) }}
"""
elif V=='e':
    # Iman: the outline copies Rusty's own A shape from the front. Sides almost upright up to the knee, then
    # leaning in at the body's own angle. The two uprights bend the same way, at a third of the width.
    OUT=[(38.5,39),(37.5,55),(23.5,73)]
    def pg(p): return 'polygon(['+', '.join(f'[{x:.2f} mm, {z} mm]' for x,z in p)+'])'
    def rib(k): return pg([(k*x/3-.9,z) for x,z in OUT]+[(k*x/3+.9,z) for x,z in OUT[::-1]])
    G=f"""  // Level slits of 4 mm in an outline that follows the body
  sketch grin_plan on xz(99 mm) {{ g = {pg(OUT+[(-x,z) for x,z in OUT[::-1]])} & repeat(rect(90 mm, 4 mm), at: grid(center: [0, 56 mm], count: [1, 6], step: [1 mm, 6 mm])) - {rib(1)} - {rib(-1)} }}
"""
else:
    import math
    lo,hi=[],[]
    N=14
    for k in range(N+1):
        x=-42+84*k/N; m=47.5+25*(x/42)**2   # the middle line between the two lips
        a=(6.5 if k%2 else -6.5)*(1-.55*abs(x)/42)
        hi.append((x,m+a+1.3)); lo.append((x,m+a-1.3))
    band=', '.join(f'[{x:.2f} mm, {y:.2f} mm]' for x,y in hi+lo[::-1])
    G=f'''  // A jagged grin: one zigzag line makes sharp upper and lower teeth
  sketch grin_plan on xz(99 mm) {{ g = {CR} - polygon([{band}]) }}
'''
cut('shell.part.txt','  // Nostrils: the','  // why: the shell drops straight',G+f'''  grin = cut(grin_plan, depth: 30 mm, both: true)
  // A small chin around the distance sensor
  sketch chin_plan on xz(105.4 mm) {{ c = rect(50 mm, 6 mm, center: [0, 16.5 mm], corner: 2 mm) }}
  chin = extrude(chin_plan, 2.6 mm)
  sketch nostril_plan on xz(100 mm) {{ n = circle(d: 18.5 mm, center: [13 mm, {NZ+2} mm]) + circle(d: 18.5 mm, center: [-13 mm, {NZ+2} mm]) }}
  nostrils = cut(nostril_plan, depth: 20 mm, both: true)
  // The motion sensor's dome sticks out of the right one, 23.6 mm as in the fit test. The left one can take the light sensor
  dimple_hole = cut(dimple_plan, depth: 40 mm, both: true)
  dimple_hole_l = cut(dimple_plan_l, depth: 40 mm, both: true)

''')
cut('shell.part.txt','  // Speaker grille at the back','  // Flat pads','')
cut('shell.part.txt','  // Flat pads for the horns','  frame horn_right',"""  // Openings above the microphone in the Pi (x 17, y 50). Its sound holes sit on a flat side, which is meant to face up.
  // The left row only matches. why 4 mm: as the vents, so that a small finger is meant to stay out
  sketch ear_slits_plan on xy(152 mm) { r = repeat(slot(from: [14 mm, 0], to: [31 mm, 0], width: 4 mm) + slot(from: [-31 mm, 0], to: [-14 mm, 0], width: 4 mm), at: [[0, 43.5 mm], [0, 50.5 mm], [0, 57.5 mm]]) }
  ear_slits = cut(ear_slits_plan, depth: 36 mm)

  // Flat pads for the horns
""")
s=open('shell.part.txt').read()
a='slab = rect(170 mm, 150 mm, center: [0, 6 mm])'; assert s.count(a)==1; s=s.replace(a,'slab = rect(170 mm, 105 mm, center: [0, 28.5 mm])')
a='  // Trim everything back to the smooth form'; assert s.count(a)==1
s=s.replace(a,f'''  // A flat seat behind each front corner, for the motion sensor's board
  frame dimple = place({P})
  frame dimple_l = place({PL})
  sketch seat_plan on dimple {{ r = rect(35 mm, 26 mm, corner: 2 mm) }}
  seat = extrude(seat_plan, 12 mm, from: 1.7 mm)
  sketch seat_plan_l on dimple_l {{ r = rect(35 mm, 26 mm, corner: 2 mm) }}
  seat_l = extrude(seat_plan_l, 12 mm, from: 1.7 mm)
  sketch dimple_plan on dimple {{ c = circle(d: 23.6 mm) }}
  sketch dimple_plan_l on dimple_l {{ c = circle(d: 23.6 mm) }}
  // Below the eyes the smooth form stays round, like a snout. This closes its top
  sketch snout_plan on visor_in {{ l = rect(190 mm, 3 mm, center: [0, -25.4 mm]) }}
  snout = extrude(snout_plan, 19 mm, from: -0.5 mm)

'''+a)
a='on yz(45.3 mm)'; assert s.count(a)==1; s=s.replace(a,'on yz(46.8 mm)')
a='[-69 mm, 63 mm], [-100 mm, 94 mm]'; assert s.count(a)==1; s=s.replace(a,'[-69 mm, 61.8 mm], [-88 mm, 61.8 mm], [-100 mm, 73.8 mm]')
a='  // Flat pads for the horns'; s=s.replace(a,f'''  // Room for the speaker's top edge
  sketch spk_room_plan on xz(98.2 mm) {{ r = rect(86.5 mm, 45 mm, center: [0, {SZ} mm], corner: 22 mm) }}
  spk_room = cut(spk_room_plan, depth: 30 mm)

'''+a); open('shell.part.txt','w').write(s)
open('mic.part.txt','w').write('''partdown 3
part "USB microphone" {
  material "ABS"
  color "#1098ad"
  bought
  designation "Mini USB microphone, plugged into the Pi"
  // Measured: head 18.9 mm wide, 9.8 mm high, 7.5 mm thick
  sketch plan on xy(103 mm) { p = rect(18.9 mm, 9.8 mm, center: [17 mm, 50.2 mm], corner: 3 mm) }
  head = extrude(plan, 7.5 mm)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])
}
''')
m=open('main.asm.txt').read(); i=m.rindex('}'); open('main.asm.txt','w').write(m[:i]+'  use sensor_bar = part("sensor_bar.part")\n  joint sensor_bar_on = fixed(deck.body, sensor_bar.o, same_way: true)\n  use mic = part("mic.part")\n  joint mic_on = fixed(deck.body, mic.o, same_way: true)\n'+m[i:])
json.dump({"title":"Speaker as the mouth, draft","reason":"Draft."},open('change.json','w'))
s=open('tray.part.txt').read(); a='  leg_inserts = hole'; assert s.count(a)==1
open('tray.part.txt','w').write(s.replace(a,"""  // Flat fronts on the two front legs leave about 1 mm behind the speaker
  sketch leg_flat_plan on xy(79 mm) { f = rect(84 mm, 3 mm, center: [0, -65.5 mm]) }
  leg_flat = cut(leg_flat_plan, depth: 30 mm)
"""+a))
if V=='g':
    s=open('shell.part.txt').read()
    i=s.index('  // A flat seat behind each front corner'); j=s.index('  // Trim everything back',i); s=s[:i]+s[j:]
    i=s.index("  // The motion sensor's dome sticks out of the right one"); j=s.index('\n',s.index('  dimple_hole_l =',i))+1
    s=s[:i]+f"""  // The nose: a housing for the motion sensor. Its board goes in from inside, and its dome comes out at the front
  // why: it stands out, because the speaker is right behind it and the sensor's back carries parts of up to about 10 mm (rough)
  sketch nose_plan on xz(103 mm) {{ n = rect(37.5 mm, 28.6 mm, center: [0, 75 mm], corner: 5 mm) }}
  nose = extrude(nose_plan, 9.4 mm)
  nose_round = fillet(edges(nose.end), 3 mm)
  sketch nose_in_plan on xz(109.4 mm) {{ n = rect(33.3 mm, 24.8 mm, center: [0, 75 mm], corner: 1 mm) }}
  nose_in = cut(nose_in_plan, depth: 20 mm)
  sketch nose_hole_plan on xz(104 mm) {{ c = circle(d: 23.6 mm, center: [0, 75 mm]) }}
  nose_hole = cut(nose_hole_plan, depth: 30 mm, both: true)
"""+s[j:]
    open('shell.part.txt','w').write(s)
json.dump({"title":"Hold the speaker at its round ends","reason":"Four wedges now follow the speaker's round ends, so that it is meant to stay put without cable ties."},open("change.json","w"))

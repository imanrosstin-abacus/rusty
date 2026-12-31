"""Puts the horned body on the raised gear deck. Run after gen.py. The body's own files stay as they are: this writes changed copies."""
import re,shutil,json
S='/home/user/rusty/design/mechanical/bodies/horned/project/'
R=lambda n:open(S+n+'.part.txt').read()
def rep(s,a,b):
    assert s.count(a)==1,(a[:60],s.count(a)); return s.replace(a,b)
UP=11  # the deck's underside is at 62 mm, and at 51 mm in the body
same=['mast','fan_bracket','fan','pi','breadboard','speaker','face','display','eyes','camera','sonar','pir','lidar','stop_switch','module_switch','charge_socket','horn','tail']
for n in same: shutil.copy(S+n+'.part.txt','project/')

# shell: wheels 20 mm further forward and smaller, and a skirt that reaches as low as before
s=R('shell')
s=rep(s,'let wheel_y = -18 mm','// why: the body sits 11 mm higher than it is drawn here, so the axle at 36.5 mm is at 25.5 mm\n  let wheel_y = -38 mm')
s=rep(s,'let wheel_z = 40.8 mm','let wheel_z = 25.5 mm')
s=rep(s,'circle(r: 46.8 mm','circle(r: 42.6 mm'); s=rep(s,'circle(r: 44.6 mm','circle(r: 40.4 mm')
P=re.compile(r'\[(-?[\d.]+) mm, (-?[\d.]+) mm, (-?[\d.]+) mm\]')
def lower(s,name,zs,drop):
    i=s.index(f'let {name} = ['); j=s.index('\n]',i)
    lines=s[i:j].split('\n'); rings=lines[1:]
    if drop: rings=rings[1:]
    a,b=([tuple(map(float,p)) for p in P.findall(r)] for r in rings[:2])
    new=[]
    for z in zs:
        t=(z-a[0][2])/(b[0][2]-a[0][2])
        new.append('  ['+', '.join(f'[{p[0]+(q[0]-p[0])*t:.2f} mm, {p[1]+(q[1]-p[1])*t:.2f} mm, {z:.2f} mm]' for p,q in zip(a,b))+'],')
    return s[:i]+'\n'.join([lines[0]]+new+rings)+s[j:]
s=lower(s,'outer_rings',[17],False)
s=lower(s,'inner_rings',[9],True)
s=rep(s,'[[-50 mm, 10 mm], [50 mm, 10 mm], [40 mm, 45 mm], [-40 mm, 45 mm]]','[[-50 mm, 5 mm], [50 mm, 5 mm], [42 mm, 40 mm], [-42 mm, 40 mm]]')
s=rep(s,'[[-34 mm, 10 mm], [34 mm, 10 mm]','[[-34 mm, 5 mm], [34 mm, 5 mm]')
open('project/shell.part.txt','w').write(s)

# tray: its side skirts move in from the gears
t=R('tray')
t=rep(t,'center: [47 mm, -18 mm]) + rect(2 mm, 88 mm, center: [-47 mm, -18 mm])','center: [42 mm, -18 mm]) + rect(2 mm, 88 mm, center: [-42 mm, -18 mm])')
open('project/tray.part.txt','w').write(t)
d=R('drop'); d=rep(d,'origin: [41 mm','origin: [39 mm'); open('project/drop.part.txt','w').write(d)

# deck: the places that hold the body
k=open('project/deck.part.txt').read()
k=rep(k,'  // why: narrow between the gears, and the nose ends before the tires\n','  // why: narrow between the gears. The nose is as wide as in the body, because the tires curve away below it\n')
k=rep(k,'rect(104 mm, 15 mm, center: [0, -74.5 mm], corner: 7 mm)','rect(114 mm, 12 mm, center: [0, -76 mm], corner: 5 mm)')
k=rep(k,'  frame axle_r =','''  tray_screws = hole(deck.top, at: [[34 mm, -60 mm], [-34 mm, -60 mm], [34 mm, 46 mm], [-34 mm, 46 mm]], d: 3.4 mm)
  shell_screws = hole(deck.top, at: [[50.5 mm, -76 mm], [-50.5 mm, -76 mm], [52 mm, 77 mm], [-52 mm, 77 mm]], d: 3.4 mm)
  face_screws = hole(deck.top, at: [[29 mm, -76 mm], [-29 mm, -76 mm]], d: 3.4 mm)
  // Wedges aim the two drop sensors 30 degrees forward of straight down
  sketch wedge_plan on yz(26 mm) { w = polygon([[-82 mm, under + 1 mm], [-82 mm, 57 mm], [-69 mm, 49.2 mm], [-69 mm, under + 1 mm]]) }
  wedge = extrude(wedge_plan, 26 mm)
  wedge_left = mirror(wedge, across: yz)
  // The body's parts are drawn for a deck 11 mm lower
  frame body = place(origin: [0, 0, 11 mm], z: [0, 0, 1], x: [1, 0, 0])
  frame axle_r =''')
open('project/deck.part.txt','w').write(k)

m=open('project/main.asm.txt').read(); i=m.rindex('}')
m=m.replace('"Rusty lower deck and gear drive"','"Rusty with horns and gears"')
i=m.rindex('}'); a='  // The horned body, 11 mm higher than in its own model\n'
for n in ['tray']+[x for x in same if x!='horn']+['shell']:
    a+=f'  use {n} = part("{n}.part")\n  joint {n}_on = fixed(deck.body, {n}.o, same_way: true)\n'
for n in ('horn','drop'):
    for q,x in(('r',''),('l',', mirror: yz')):
        a+=f'  use {n}_{q} = part("{n}.part"{x})\n  joint {n}_{q}_on = fixed(deck.body, {n}_{q}.o, same_way: true)\n'
open('project/main.asm.txt','w').write(m[:i]+a+'}\n')
json.dump({"views":[{"name":"See the gears inside","ghost":True},{"name":"Exploded","explode":0.6}]},open('project/saved-views.json','w'))
json.dump({"title":"Bring the horned body back","reason":"The user wants the horns back. The body now sits on the raised gear deck."},open('project/change.json','w'))
s=open('project/shell.part.txt').read()
s=rep(s,'sketch wheel_room_plan on yz(66 mm)','sketch wheel_room_plan on yz(53 mm)')
open('project/shell.part.txt','w').write(s)
t=open('project/tray.part.txt').read()
t=rep(t,'rect(2 mm, 88 mm, center: [42 mm, -18 mm]) + rect(2 mm, 88 mm, center: [-42 mm, -18 mm])','rect(2 mm, 68 mm, center: [42 mm, -8 mm]) + rect(2 mm, 68 mm, center: [-42 mm, -8 mm])')
open('project/tray.part.txt','w').write(t)

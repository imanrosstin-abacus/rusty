"""The cover under each pair of gears: one strip that follows the teeth from below, with two M3 screws. Run after holder.py."""
import re,math,json
t=open('project/small_gear.part.txt').read(); t=t[t.index('teeth on yz'):t.index('body =')]
tip=max(math.hypot(float(a),float(b)) for a,b in re.findall(r'\[(-?[\d.]+) mm, (-?[\d.]+) mm\]',t)); print('small tip',tip)
GAP,WALL=1.0,1.6
A=(-38,36.5,tip+GAP+WALL/2); B=(-11.846,51.6,23.5+GAP+WALL/2)
tan=lambda c,p,s:(lambda d,L:(d+s*math.acos(c[2]/L)))(math.atan2(p[1]-c[1],p[0]-c[0]),math.hypot(p[0]-c[0],p[1]-c[1]))
P0=(-52.6,38.8); P1=(41,50.4)            # ends, in the two flanges
# front end to the small gear, then the common tangent, then the big gear, then up to the back post
a0=tan(A,P0,+1)
d=math.atan2(B[1]-A[1],B[0]-A[0]); L=math.hypot(B[0]-A[0],B[1]-A[1]); n=d-math.acos((A[2]-B[2])/L)
a1=tan(B,P1,-1)
def arc(c,s,e):
    while e<s: e+=2*math.pi
    k=max(2,int((e-s)/math.radians(5)))
    return [(c[0]+c[2]*math.cos(s+(e-s)*i/k),c[1]+c[2]*math.sin(s+(e-s)*i/k)) for i in range(k+1)]
C=[P0]+arc(A,a0,n)+arc(B,n,a1)+[P1]
up,lo=[],[]
for i,p in enumerate(C):
    q,r=C[max(0,i-1)],C[min(len(C)-1,i+1)]
    u=(r[0]-q[0],r[1]-q[1]); l=math.hypot(*u); nx,ny=-u[1]/l,u[0]/l
    up.append((p[0]+nx*WALL/2,p[1]+ny*WALL/2)); lo.append((p[0]-nx*WALL/2,p[1]-ny*WALL/2))
F=lambda pts:'polygon(['+', '.join(f'[{a:.3f} mm, {b:.3f} mm]' for a,b in pts)+'])'
print('lowest',min(p[1] for p in lo))
s=math.sqrt(.5); T=2.6; G=0.1
# tab on the 45 degree slope of the bearing block, from (-51,40) to (-57,46)
o=(-51-G*s,40-G*s); e=(-56.6-G*s,45.6-G*s)
tab=[o,e,(e[0]-T*s,e[1]-T*s),(o[0]-T*s,o[1]-T*s)]
back=[(37,52-G),(46,52-G),(46,52-G-T),(37,52-G-T)]
part=f'''partdown 3
part "Gear cover" {{
  material "PETG"
  color "#e8e8e4"
  made by print(walls: 4, infill: 40, supports: false)
  or made by print(process: "SLS"), material "PA12"
  // Meant to keep carpet and hair away from the gears from below. It does not close the sides. It stays {GAP} mm away from the teeth
  // why: no wall between the gears and the tire, so that the tire keeps its room to bend
  sketch strip_plan on yz(45.1 mm) {{ s = {F(up+lo[::-1])} }}
  strip = extrude(strip_plan, 8.9 mm)
  // Flat against the slope of the bearing block
  sketch tab_plan on yz(30 mm) {{ t = {F(tab)} }}
  tab = extrude(tab_plan, 24 mm)
  sketch back_plan on yz(45.1 mm) {{ b = {F(back)} }}
  back = extrude(back_plan, 8.9 mm)
  // M3 x 8 screws from below
  frame slope = place(origin: [36 mm, -54 mm, 43 mm], z: [0, -1, -1], x: [1, 0, 0])
  sketch slope_plan on slope {{ h = circle(d: 3.4 mm) }}
  slope_hole = cut(slope_plan, depth: 20 mm, both: true)
  sketch back_hole_plan on xy(52 mm) {{ h = circle(d: 3.4 mm, center: [49.3 mm, 41.3 mm]) }}
  back_hole = cut(back_hole_plan, depth: 10 mm)
  frame print_bed = place(origin: [54 mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])
}}
'''
open('project/gear_cover.part.txt','w').write(part)
B=lambda n,title,col,mass,d,body:open(f'project/{n}.part.txt','w').write(f'partdown 3\npart "{title}" {{\n  material "ABS"\n  color "{col}"\n  mass {mass} g\n  bought\n  designation "{d}"\n{body}  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])\n}}\n')
B('regulator','Servo regulator','#2a5f8f',12,'5 V, 3 A step-down converter (UBEC), owned','''  // Measured from photos, within about 0.5 mm
  sketch plan on xy(59.9 mm) { p = rect(13.4 mm, 27 mm, center: [28 mm, 70 mm]) }
  body = extrude(plan, 9.8 mm, down: true)
''')
B('fuse_holder','Fuse holder with cap','#26272a',15,'In-line holder for a blade fuse, with a 2 A fuse, owned','''  // Measured from photos, within about 0.5 mm. rough: the shape of the strap and the wires
  sketch body_plan on xy(64.9 mm) { p = rect(29.5 mm, 15.4 mm, center: [-45 mm, 59 mm], corner: 2 mm) }
  body = extrude(body_plan, 15.7 mm, down: true)
  sketch cap_plan on xy(49.3 mm) { p = rect(26 mm, 15 mm, center: [-45 mm, 59 mm], corner: 4 mm) }
  cap = extrude(cap_plan, 20.8 mm, down: true)
  sketch ends_plan on yz(-65.4 mm) { c = circle(d: 8.8 mm, center: [59 mm, 59.1 mm]) }
  ends = extrude(ends_plan, 40.8 mm)
  sketch wire_plan on yz(-69 mm) { c = circle(d: 4 mm, center: [59 mm, 59.1 mm]) }
  wire = extrude(wire_plan, 48 mm)
  sketch strap_plan on xz(-56 mm) { s = polygon([[-61.5 mm, 56 mm], [-63.5 mm, 56 mm], [-63.5 mm, 47 mm], [-69 mm, 46 mm], [-69 mm, 38 mm], [-57 mm, 40 mm], [-57 mm, 42 mm], [-67 mm, 40.5 mm], [-67 mm, 44.5 mm], [-61.5 mm, 45.5 mm]]) }
  strap = extrude(strap_plan, 6 mm, down: true)
  color wire "#c8322b"
''')
m=open('project/main.asm.txt').read(); i=m.rindex('}'); a=''
if 'gear_cover' not in m:
    for k,x in(('r',''),('l',', mirror: yz')): a+=f'  use cover_{k} = part("gear_cover.part"{x})\n  joint cover_{k}_on = fixed(deck.o, cover_{k}.o, same_way: true)\n'
    for n in('regulator','fuse_holder'): a+=f'  use {n} = part("{n}.part")\n  joint {n}_on = fixed(deck.o, {n}.o, same_way: true)\n'
    open('project/main.asm.txt','w').write(m[:i]+a+m[i:])
json.dump({"title":"Fit the fuse holder that you measured","reason":"It now hangs with its cap down, so you can change the fuse from below. Your cable ties hold it."},open('project/change.json','w'))

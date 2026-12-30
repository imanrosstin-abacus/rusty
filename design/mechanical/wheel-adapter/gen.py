import json,math
O='  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])\n}\n'
H='partdown 3\npart "%s" {\n  material "%s"\n  color "%s"\n'
def star(g,z=0):
    # tapered arms: half width 3.6 near the middle, 2.6 at the tip, 32 mm tip to tip
    R=16+g; s=[f'circle(r: {7+g} mm)']
    arm=f'polygon([[4 mm, {-(3.7+g)} mm], [{13.4} mm, {-(2.6+g)} mm], [{13.4} mm, {2.6+g} mm], [4 mm, {3.7+g} mm]]) + circle(r: {2.6+g} mm, center: [13.4 mm, 0])'
    return s[0]+f' + spin({arm}, count: 6)'
P={}
P['servo']=H%('Servo','Nylon','#2f3036')+'''  sketch b on yz(-46.3 mm) { b = rect(40.4 mm, 20.6 mm, center: [-10 mm, 0], corner: 1 mm) }
  body = extrude(b, 37.5 mm)
  sketch f on yz(-19.7 mm) { f = rect(54.5 mm, 20.4 mm, center: [-10 mm, 0], corner: 1 mm) - repeat(circle(d: 4.4 mm), at: grid(center: [-10 mm, 0], count: [2, 2], step: [49.5 mm, 10 mm])) }
  flange = extrude(f, 2.5 mm)
  sketch c on yz(-8.8 mm) { b = circle(d: 18 mm) }
  boss = extrude(c, 4 mm)
  sketch s on yz(-4.8 mm) { b = gear(25, module: 0.22 mm) - circle(d: 2.6 mm) }
  shaft = extrude(s, 4.8 mm)
  color shaft "#d9a52b"
'''+O
P['star']=H%('Star','Nylon','#5a5d66')+f'''  sketch p on yz {{ p = ({star(0)}) - circle(d: 3.1 mm) - spin(repeat(circle(d: 1.4 mm), at: [[8 mm, 0], [11 mm, 0], [14 mm, 0]]), count: 6) }}
  arms = extrude(p, 2.7 mm)
  sketch h on yz(-3.2 mm) {{ p = circle(d: 9.2 mm) - circle(d: 5.9 mm) }}
  hub = extrude(h, 3.3 mm)
'''+O
P['adapter']=H%('Adapter','PETG','#e0542f')+f'''  sketch d on yz {{ p = circle(d: 39 mm) }}
  disc = extrude(d, 6 mm)
  sketch p on disc.start {{ p = {star(0.2)} }}
  pocket = cut(p, depth: 2.8 mm)
  sketch x on yz(6 mm) {{ p = polygon([{', '.join(f"[{6.93*math.cos(math.radians(60*k)):.3f} mm, {6.93*math.sin(math.radians(60*k)):.3f} mm]" for k in range(6))}]) }}
  hex = extrude(x, 5 mm)
  sketch s on hex.end {{ p = circle(d: 3.4 mm) }}
  screw_hole = cut(s, depth: 11 mm)
'''+O
P['wheel']=H%('Wheel','ABS','#c9cdd2')+f'''  sketch r on xy {{ r = polygon([[0, 24 mm], [26 mm, 24 mm], [26 mm, 27 mm], [0, 27 mm]]) }}
  rim = revolve(r, axis: x)
  sketch w on yz(9 mm) {{ p = circle(d: 50 mm) - spin(slot(from: [13.5 mm, 0], to: [18.5 mm, 0], width: 8 mm), count: 6) - circle(d: 3.6 mm) }}
  web = extrude(w, 4 mm)
  sketch h on yz(4 mm) {{ p = circle(d: 19 mm) - polygon([{', '.join(f"[{7.05*math.cos(math.radians(60*k)):.3f} mm, {7.05*math.sin(math.radians(60*k)):.3f} mm]" for k in range(6))}]) }}
  hub = extrude(h, 5.2 mm)
  sketch t on xy {{ r = polygon([[0, 26.8 mm], [26 mm, 26.8 mm], [26 mm, 34 mm], [23 mm, 35 mm], [3 mm, 35 mm], [0, 34 mm]]) }}
  tyre = revolve(t, axis: x)
  sketch l on yz(1.5 mm) {{ l = spin(rect(4 mm, 3 mm, center: [0, 35 mm]), count: 24) }}
  lugs = extrude(l, 10.5 mm)
  sketch l2 on yz(14 mm) {{ l = turn(spin(rect(4 mm, 3 mm, center: [0, 35 mm]), count: 24), 7.5 deg) }}
  lugs2 = extrude(l2, 10.5 mm)
  color tyre "#3b3e42"
  color lugs "#3b3e42"
  color lugs2 "#3b3e42"
'''+O
P['screw']=H%('M3 screw','1018 steel','#8d949c')+'''  sketch h on yz { p = circle(d: 5.5 mm) }
  head = extrude(h, 3 mm)
  sketch k on yz(3 mm) { p = regular(6, across: 2.5 mm) }
  key = cut(k, depth: 2 mm)
  sketch s on yz(-20 mm) { p = circle(d: 3 mm) }
  shank = extrude(s, 20.1 mm)
'''+O
P['screw']=P['screw'].replace('p = regular(6, across: 2.5 mm)','p = polygon(['+', '.join(f"[{1.44*math.cos(math.radians(60*k)):.3f} mm, {1.44*math.sin(math.radians(60*k)):.3f} mm]" for k in range(6))+'])')
def asm(d,title,items):
    s=f'partdown 3\nassembly "{title}" {{\n'
    for i,(n,pos,rot) in enumerate(items):
        s+=f'  use {n} = part("{n}.part")\n  joint {n}_on = fixed(world, {n}.o, same_way: true, offset_a: place(origin: [{pos[0]} mm, {pos[1]} mm, {pos[2]} mm], z: {rot[0]}, x: {rot[1]}))\n'
        open(f'{d}/project/{n}.part.txt','w').write(P[n])
    open(f'{d}/project/main.asm.txt','w').write(s+'}\n')
    json.dump({"v":1,"title":title,"units":"metric","couldInjure":False,"hideNote":True,"risks":[],"suggest":[]},open(f'{d}/project/design.json','w'))
N=('[0, 0, 1]','[1, 0, 0]')
asm('a','Wheel adapter, exploded',[('servo',(0,0,0),N),('star',(30,0,0),N),('adapter',(66,0,0),N),('wheel',(118,0,0),N),('screw',(196,0,0),N)])
# axis up, pocket facing up: part x -> -z
U=('[1, 0, 0]','[0, 0, -1]')
asm('b','Pocket',[('adapter',(0,0,0),U),('star',(0,0,20),U)])

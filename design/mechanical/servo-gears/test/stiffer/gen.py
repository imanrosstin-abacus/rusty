import math,json
exec(open('/home/user/rusty/design/mechanical/fit-test/star/gen.py').read().split("hexa=")[0])
from gears import gear
F=lambda P:'polygon(['+', '.join(f'[{x:.3f} mm, {y:.3f} mm]' for x,y in P)+'])'
HEAD='''partdown 3
part "%s" {
  material "PETG"
  color "%s"
  made by print(walls: %d, infill: %d, supports: false)
  or made by print(process: "SLS"), material "PA12"
'''
def gearpart(name,col,z,w,extra):
    return HEAD%(name,col,4,30)+f'''
  // {z} teeth, module 1, pressure angle 25 degrees, 0.05 mm taken off each side of a tooth
  sketch teeth on xy {{ g = {F(gear(z))} }}
  // why: the first layers spread a little on the bed, so the teeth start slightly thinner
  sketch foot on xy {{ g = {F(gear(z,thin=0.2,add=0.8))} }}
  start = extrude(foot, 0.4 mm)
  body = extrude(teeth, {w-0.4} mm, from: 0.4 mm)
'''+extra+'  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])\n}\n'
big=gearpart('Big gear, 45 teeth','#c8322b',45,8,f'''  // The servo's six-armed star drops in here, with 0.1 mm of play, the tightest pocket of the star test
  sketch star_plan on xy(8 mm) {{ p = {star(0.1,0,0)} }}
  star_pocket = cut(star_plan, depth: 2.9 mm)
  screw = hole(xy(8 mm), at: [[0 mm, 0 mm]], d: 3.4 mm)
  // A mark for counting turns, seen from the outside
  mark = hole(xy(8 mm), at: [[15.6 mm, 9 mm]], d: 4 mm)
''')
small=gearpart('Small gear, 15 teeth','#2f62b5',15,14,'''  bore = hole(xy(14 mm), at: [[0 mm, 0 mm]], d: 7.1 mm)
''')
B=6.0        # base thickness
EAR=28.6     # rough: servo's bottom to the underside of its ears, from a photo. To be measured
TOP=B+EAR
POSTS=[(1,30.0,45),(2,30.2,100),(3,30.4,-45)]
P=[(n,D,D*math.cos(math.radians(a)),D*math.sin(math.radians(a))) for n,D,a in POSTS]
base=HEAD%('Test stand','#f4f4f2',4,25)+f'''
  // The servo stands upright on the base. Its shaft is at the origin
  sketch plan on xy {{ p = rect(63 mm, 30 mm, center: [-12.5 mm, 0 mm], corner: 5 mm) + rect(46 mm, 71 mm, center: [8.5 mm, 3.5 mm], corner: 8 mm) }}
  base = extrude(plan, {B} mm)
  // The servo's ears rest on these two blocks
  sketch blocks_plan on xy {{ b = rect(12 mm, 24 mm, center: [-36.85 mm, 0 mm]) + rect(7.5 mm, 24 mm, center: [14.35 mm, 0 mm]) }}
  blocks = extrude(blocks_plan, {TOP} mm)
  // why: the wire leaves the servo near its bottom at this end
  sketch wire_plan on yz(20 mm) {{ w = rect(10 mm, 13 mm, center: [0 mm, {B+6.5} mm]) }}
  wire = cut(wire_plan, depth: 12 mm)
  // M3 screws cut their own thread in these
  ears = hole(blocks.end, at: [[-34.9 mm, -5 mm], [-34.9 mm, 5 mm], [14.6 mm, -5 mm], [14.6 mm, 5 mm]], d: 2.8 mm, depth: 12 mm)
'''
for n,D,x,y in P:
    base+=f'''  // Post {n}: {D} mm from the servo's shaft
  sketch tower{n}_plan on xy {{ c = circle(d: 16 mm, center: [{x:.3f} mm, {y:.3f} mm]) }}
  tower{n} = extrude(tower{n}_plan, {40+B} mm)
  sketch pin{n}_plan on xy({40+B} mm) {{ c = circle(d: 6.8 mm, center: [{x:.3f} mm, {y:.3f} mm]) }}
  pin{n} = extrude(pin{n}_plan, 16 mm, from: -1 mm)
  pin{n}_edge = chamfer(edges(pin{n}.end), 0.6 mm)
'''
x1,y1=P[0][2:]; x2,y2=P[1][2:]; x3,y3=P[2][2:]
import math as _m
def wall(ax,ay,bx,by,t): 
    L=_m.hypot(bx-ax,by-ay); nx,ny=-(by-ay)/L*t/2,(bx-ax)/L*t/2
    return 'polygon(['+', '.join(f'[{x:.3f} mm, {y:.3f} mm]' for x,y in((ax+nx,ay+ny),(bx+nx,by+ny),(bx-nx,by-ny),(ax-nx,ay-ny)))+'])'
base+=f'''  // why: in the first test the posts swung away and the teeth skipped. These walls tie them to each other
  sketch walls_plan on xy {{ w = rect(9 mm, {y1-y3:.3f} mm, center: [23.5 mm, {(y1+y3)/2:.3f} mm]) + {wall(x1,y1,x2,y2,8)} }}
  walls = extrude(walls_plan, {40+B} mm)
  // The servo's wire goes out here
  sketch way_plan on yz(29 mm) {{ w = polygon([[-7 mm, {B} mm], [7 mm, {B} mm], [7 mm, {B+10} mm], [0, {B+17} mm], [-7 mm, {B+10} mm]]) }}
  way = cut(way_plan, depth: 12 mm)
'''
base+='  sketch names on xy(6 mm) { t = text("1", height: 6 mm, font: bold, at: [9 mm, 16 mm], align: center) + text("2", height: 6 mm, font: bold, at: [-5 mm, 13 mm], align: center) + text("3", height: 6 mm, font: bold, at: [9 mm, -22 mm], align: center) }\n  numbers = cut(names, depth: 0.6 mm)\n  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n  frame print_bed = place(origin: [0, 0, 0], z: [0, 0, -1], x: [1, 0, 0])\n}\n'
asm='''partdown 3
assembly "Rusty gear test" {
  use stand = part("stand.part")
  use big = part("big.part")
  joint big_at = fixed(stand.print_bed, big.o, same_way: true, offset: [0, 0, 0])
  use small = part("small.part")
}
'''
for n,t in(('stand',base),('big',big),('small',small)): open(f'project/{n}.part.txt','w').write(t)
json.dump({"v":1,"title":"Rusty gear test","units":"metric","couldInjure":False,"hideNote":True,"risks":[],"suggest":[{"title":"Build it","about":"Print it and try the gears"}]},open('project/design.json','w'))
open('project/manifest.txt','w').write('{"kernel":3,"assets":1}\n')
servo='''partdown 3
part "Servo" {
  material "Nylon" (density: 1150 kg/m3)
  color "#3a3c42"
  mass 55 g
  bought
  designation "MG996R servo, 360 degree continuous, owned"
  sketch body_plan on xy(6 mm) { b = rect(40.7 mm, 20.6 mm, center: [-10.15 mm, 0 mm], corner: 1 mm) }
  body = extrude(body_plan, 37 mm)
  sketch flange_plan on xy(34.6 mm) { f = rect(54.5 mm, 20.6 mm, center: [-10.15 mm, 0 mm], corner: 1 mm) - repeat(circle(d: 4.4 mm), at: grid(center: [-10.15 mm, 0 mm], count: [2, 2], step: [49.5 mm, 10 mm])) }
  flange = extrude(flange_plan, 2.5 mm)
  sketch boss_plan on xy(42 mm) { b = circle(d: 13 mm) }
  boss = extrude(boss_plan, 5 mm)
  sketch shaft_plan on xy(46 mm) { b = circle(d: 5.8 mm) }
  shaft = extrude(shaft_plan, 6.3 mm)
  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])
}
'''
Z=52.9   # top of the star: the bottom of the pocket
P1=P[0]
asm=f'''partdown 3
assembly "Rusty gear test" {{
  use stand = part("stand.part")
  use servo = part("servo.part")
  joint servo_on = fixed(stand.o, servo.o, same_way: true)
  frame shaft_top = place(origin: [0, 0, {Z+5.1} mm], z: [0, 0, -1], x: [1, 1, 0])
  use big = part("big.part")
  joint drive = revolute(shaft_top, big.o, same_way: true, limit: -360..360 deg)
  frame pin_1 = place(origin: [{P1[2]:.3f} mm, {P1[3]:.3f} mm, 46.2 mm], z: [0, 0, 1], x: [1, 1, 0])
  use small = part("small.part")
  joint driven = revolute(pin_1, small.o, same_way: true, follows: drive, ratio: 3)
}}
'''
open('project/servo.part.txt','w').write(servo); open('project/main.asm.txt','w').write(asm)

import math,json
r0,r1,h=4.74,2.51,13.49
def star(g,x0,y0):
    # one outline: six tapered arms with rounded tips, meeting in sharp valleys
    a,c=r0+g,r1+g;b=(a-c)/h;t=math.acos(b)
    v=(a/(b*math.cos(math.pi/6)+math.sqrt(1-b*b)*math.sin(math.pi/6)))
    Q=[]
    for k in range(6):
        z=k*math.pi/3
        L=[(h+c*math.cos(-t+2*t*i/14),c*math.sin(-t+2*t*i/14)) for i in range(15)]+[(v*math.cos(math.pi/6),v*math.sin(math.pi/6))]
        Q+=[(x0+x*math.cos(z)-y*math.sin(z),y0+x*math.sin(z)+y*math.cos(z)) for x,y in L]
    return 'polygon(['+', '.join(f'[{x:.3f} mm, {y:.3f} mm]' for x,y in Q)+'])'
hexa=lambda w:'polygon(['+', '.join(f'[{w/math.sqrt(3)*math.cos(math.radians(60*k)):.3f} mm, {w/math.sqrt(3)*math.sin(math.radians(60*k)):.3f} mm]' for k in range(6))+'])'
G=(0.1,0.25,0.4);W=(11.7,11.85,12.0);X=(-36.5,0,36.5)
s='''partdown 3
part "Star and hex test" {
  material "PETG"
  color "#f4f4f2"
  made by print(walls: 3, infill: 20, supports: false)
  or made by print(process: "SLS"), material "PA12"

  // Three pockets for the servo's six-armed star, and three pegs for the wheel's six-sided hole
  sketch plan on xy { p = rect(111 mm, 59 mm, center: [0, 9.5 mm], corner: 5 mm) }
  plate = extrude(plan, 4.1 mm)
'''
for i,(g,x) in enumerate(zip(G,X),1):
    s+=f'''  // {g} mm of play all around the star
  sketch star{i} on plate.top {{ p = {star(g,x,-1)} }}
  pocket{i} = cut(star{i}, depth: 2.9 mm)
'''
for i,(w,x) in enumerate(zip(W,X),1):
    s+=f'''  // {w} mm across the flats
  sketch hex{i} on xy(4 mm) {{ p = move({hexa(w)}, by: [{x} mm, 29 mm]) }}
  peg{i} = extrude(hex{i}, 5.1 mm)
  peg{i}_edge = chamfer(edges(peg{i}.end), 0.4 mm)
'''
s+='  screw_holes = hole(plate.bottom, at: ['+', '.join(f'[{x} mm, {-y} mm]' for y in(-1,29) for x in X)+'], d: 3.4 mm)\n'
lab=' + '.join(f'text("{i}", height: 5 mm, font: bold, at: [{x+12.5} mm, 26.5 mm], align: center)' for i,x in enumerate(X,1))
s+=f'''  sketch names on plate.top {{ t = {lab} }}
  numbers = cut(names, depth: 0.6 mm)
  frame print_bed = place(plate.bottom, at: [0, 0])
}}
'''
open('project/main.part.txt','w').write(s)
json.dump({"v":1,"title":"Rusty star and hex test","units":"metric","couldInjure":False,"hideNote":True,"risks":[],"suggest":[{"title":"Build it","about":"Print it and try the star"}]},open('project/design.json','w'))

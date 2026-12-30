import json
s='partdown 3\nassembly "Rusty gear and peg test" {\n  use stand = part("stand.part")\n'
for n,f,x,y in [('big','big',120,0),('small','small',120,60)]+[(f'p{i}',f'peg{i}',-60+40*i,-100) for i in(1,2,3,4)]:
    s+=f'  use {n} = part("{f}.part")\n  frame at_{n} = place(origin: [{x} mm, {y} mm, 0], z: [0, 0, 1], x: [1, 0, 0])\n  joint j_{n} = fixed(at_{n}, {n}.o, same_way: true)\n'
open('project/main.asm.txt','w').write(s+'}\n')
json.dump({"title":"Rusty gear and peg test","units":"metric","couldInjure":False,"hideNote":True,"risks":[],"suggest":[{"title":"Build it","about":"Print it and try both fits"}],"v":1},open('project/design.json','w'))

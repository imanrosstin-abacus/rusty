import sys,math,json,os,subprocess
sys.path.insert(0,'/home/user/geartest')
from gears import gear
F=lambda P:'polygon(['+', '.join(f'[{x:.3f} mm, {y:.3f} mm]' for x,y in P)+'])'
def head(n,c): return f'partdown 3\npart "{n}" {{\n  material "PETG"\n  color "{c}"\n  made by print(walls: 4, infill: 30)\n'
END='  frame o = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n}\n'
RED,BLUE='#c8322b','#2f62b5'
def straight(n,c,z,m,w,ph=0,bore=4.3,extra=''):
    return head(n,c)+f'  sketch t on xy {{ g = {F(gear(z,m=m,phase=ph))} - circle(d: {bore} mm) }}\n  b = extrude(t, {w} mm)\n'+extra+END
def herring(n,c,z,w,ph,hand,bore=4.3,ang=30):
    # each half: a loft whose outline turns. Turn = w/2*tan(ang)/r
    t=hand*(w/2)*math.tan(math.radians(ang))/(z/2)*z/(2*math.pi)
    N=5; s=head(n,c)
    for i in range(N): s+=f'  sketch a{i} on xy({w/2*i/(N-1):.3f} mm) {{ g = {F(gear(z,n=4,phase=ph+t*i/(N-1)))} }}\n'
    for i in range(N): s+=f'  sketch b{i} on xy({w/2+w/2*i/(N-1):.3f} mm) {{ g = {F(gear(z,n=4,phase=ph+t*(1-i/(N-1))))} }}\n'
    s+='  lower = loft(sections: ['+', '.join(f'a{i}' for i in range(N))+'])\n  upper = loft(sections: ['+', '.join(f'b{i}' for i in range(N))+'])\n'
    s+=f'  sketch bo on xy {{ c = circle(d: {bore} mm) }}\n  hole1 = cut(bo)\n'
    return s+END
def project(name,parts):
    d=f'/home/user/gearopts/{name}/project'; os.makedirs(d,exist_ok=True); ln=f'/home/user/gearopts/{name}/artifact-type'
    if not os.path.exists(ln): os.symlink('/home/user/dtest/artifact-type',ln)
    a='partdown 3\nassembly "Gear option" {\n'
    for i,(p,txt,x,y,z) in enumerate(parts):
        open(f'{d}/{p}.part.txt','w').write(txt)
        a+=f'  use {p} = part("{p}.part")\n'
        a+=f'  frame at_{p} = place(origin: [{x} mm, {y} mm, {z} mm], z: [0, 0, 1], x: [1, 0, 0])\n  joint j_{p} = fixed({"world" if i==0 else "at_"+p}, {p}.o, same_way: true)\n'
    open(f'{d}/main.asm.txt','w').write(a+'}\n')
    json.dump({"v":1,"title":"Gear option","units":"metric","couldInjure":False,"hideNote":True,"risks":[],"suggest":[]},open(f'{d}/design.json','w')); open(f'{d}/manifest.txt','w').write('{"kernel":3,"assets":1}\n')
project('now',[('big',straight('Big',RED,45,1,8),0,0,0),('small',straight('Small',BLUE,15,1,8),30,0,0)])
project('wide',[('big',straight('Big',RED,45,1,14),0,0,0),('small',straight('Small',BLUE,15,1,14),30,0,0)])
project('large',[('big',straight('Big',RED,36,1.5,8),0,0,0),('small',straight('Small',BLUE,12,1.5,8,ph=.5),36,0,0)])
project('herring',[('big',herring('Big',RED,45,12,0,1),0,0,0),('small',herring('Small',BLUE,15,12,0,-1),30,0,0)])

ring=head('Ring',RED)+"""  sketch t on xy { g = circle(d: 56 mm) - gear(45, module: 1 mm, inside: true, pressure_angle: 25 deg, backlash: 0.1 mm) }
  b = extrude(t, 10 mm)
  sketch f on xy(-3 mm) { c = circle(d: 56 mm) }
  floor = extrude(f, 3 mm)
"""+END
pin=head('Pin gear',BLUE)+"""  sketch t on xy { g = gear(15, module: 1 mm, pressure_angle: 25 deg, backlash: 0.1 mm, turn: 0 deg) - circle(d: 4.3 mm) }
  b = extrude(t, 14 mm, from: 0.5 mm)
"""+END
project('ring',[('big',ring,0,0,0),('small',pin,15,0,0)])
R,r=22.5,7.5
cog=head('Cog',RED)+"  sketch t on xy(2.5 mm) { c = circle(d: 47.4 mm) - circle(d: 4.3 mm) - "+" - ".join(f"circle(d: 3.8 mm, center: [{(R)*math.cos(2*math.pi*(k+.0)/27):.3f} mm, {(R)*math.sin(2*math.pi*(k)/27):.3f} mm]) - rect(3 mm, 3.0 mm, center: [{(R+1.4):.3f} mm, 0 mm], turn: 0 deg)" if k==0 else f"circle(d: 3.8 mm, center: [{R*math.cos(2*math.pi*k/27):.3f} mm, {R*math.sin(2*math.pi*k/27):.3f} mm])" for k in range(27))+" }\n  b = extrude(t, 6 mm)\n"+END
cage=head('Cage',BLUE)+"  sketch t on xy { c = circle(d: 21 mm) - circle(d: 4.3 mm) }\n  lower = extrude(t, 2 mm)\n  sketch u on xy(9 mm) { c = circle(d: 21 mm) - circle(d: 4.3 mm) }\n  upper = extrude(u, 2 mm)\n  sketch h on xy { c = circle(d: 9 mm) - circle(d: 4.3 mm) }\n  core = extrude(h, 11 mm)\n"+END
steel='partdown 3\npart "Steel pins" {\n  material "304 stainless"\n  color "#c9ced4"\n  bought\n  designation "3 mm steel pins"\n  sketch p on xy(-0.4 mm) { '+'p = '+' + '.join(f"circle(d: 3 mm, center: [{r*math.cos(math.pi+2*math.pi*k/9):.3f} mm, {r*math.sin(math.pi+2*math.pi*k/9):.3f} mm])" for k in range(9))+' }\n  b = extrude(p, 11.8 mm)\n'+END
project('pins',[('big',cog,0,0,0),('small',cage,30,0,0),('steel',steel,30,0,0)])

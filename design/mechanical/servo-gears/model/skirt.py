"""Makes the bumpers and side flaps cover more. Run after body.py. Heights here are the body's own: 11 mm less than above the floor."""
import re,numpy as np
from scipy.interpolate import CubicSpline
P=re.compile(r'\[(-?[\d.]+) mm, (-?[\d.]+) mm, (-?[\d.]+) mm\]')
s=open('project/shell.part.txt').read()
def block(n):
    i=s.index(f'let {n} = ['); j=s.index('\n]',i)
    return i,j,[np.array([list(map(float,p)) for p in P.findall(r)]) for r in s[i:j].split('\n')[1:]]
N=72; TH=np.arange(N)/N*2*np.pi          # seen from the middle, 0 is the back
def polar(xy):
    t=np.arctan2(-xy[:,0],xy[:,1])%(2*np.pi); r=np.hypot(xy[:,0],xy[:,1]); o=np.argsort(t); t,r=t[o],r[o]
    k=np.concatenate([[True],np.diff(t)>1e-4]); t,r=t[k],r[k]
    if 2*np.pi-t[-1]<1e-4: t,r=t[:-1],r[:-1]
    return CubicSpline(np.append(t,t[0]+2*np.pi),np.append(r,r[0]),bc_type='periodic')
def ray(poly):
    # distance from the middle to a dense outline, in each direction
    t=np.arctan2(-poly[:,0],poly[:,1])%(2*np.pi); o=np.argsort(t)
    return np.interp(TH,t[o],np.hypot(*poly.T)[o],period=2*np.pi)
smooth=lambda u:(lambda v:v*v*(3-2*v))(np.clip(u,0,1))
def box(half,front,n=2.6,y0=-72):
    """Straight past the wheels, then a rounded front bumper. The back half is far inside, so it never counts."""
    a=np.linspace(0,np.pi/2,300); L=-y0-front if False else (-front+y0)
    q=np.c_[half*np.cos(a)**(2/n),y0-L*np.sin(a)**(2/n)]
    side=np.c_[np.full(60,half),np.linspace(6,y0,60)]
    ease=np.linspace(0,1,60)[1:]; back=np.c_[half-(half-20)*ease**2,6+50*ease]
    r=np.vstack([back[::-1],side,q]); return np.vstack([r,r[::-1]*[-1,1]])
def outline(ring40,ring,z,inset):
    base=polar((ring40 if z<40 else ring)[:-1,:2])((TH-0)%(2*np.pi)) if True else None
    front=-108+3.5*smooth((z-48)/9)      # the bumper sticks out only below the distance sensor
    b=ray(box(90.5-inset,front+(3 if inset else 0)))
    m=0.5*(base+b+np.sqrt((base-b)**2+4)) if not inset else 0.5*(base+b+np.sqrt((base-b)**2+4))
    w=1-smooth((z-46)/46)
    return base*(1-w)+m*w
def write(n,zs_low,inset):
    global s
    i,j,R=block(n); keep=[r for r in R if r[0,2]>=28]
    r40=min(keep,key=lambda r:abs(r[0,2]-40)); lines=[]
    zs=zs_low+[r[0,2] for r in keep]+[46,57]
    for z in sorted(set(round(z,2) for z in zs)):
        lo=[r for r in keep if r[0,2]<=z+1e-6]; hi=[r for r in keep if r[0,2]>=z-1e-6]
        a=lo[-1] if lo else keep[0]; b=hi[0]
        t=0 if a is b or b[0,2]==a[0,2] else (z-a[0,2])/(b[0,2]-a[0,2])
        ring=a+(b-a)*t
        r=outline(r40,ring,z,inset); xy=np.c_[-r*np.sin(TH),r*np.cos(TH)]; xy=np.vstack([xy,xy[:1]])
        lines.append('  ['+', '.join(f'[{x:.2f} mm, {y:.2f} mm, {z:.2f} mm]' for x,y in xy)+']')
    s=s[:i]+f'let {n} = [\n'+',\n'.join(lines)+s[j:]
write('outer_rings',[17],0); write('inner_rings',[9],2.5)
def rep(a,b):
    global s; assert s.count(a)==1,(a[:70],s.count(a)); s=s.replace(a,b)
def drop(a,b):
    global s; i=s.index(a); j=s.index(b,i); s=s[:i]+s[j:]
drop('  // Lips that stiffen the wheel arches','  // why: the front blocks start')
i=s.index('  // why: under 4 mm round the tyre'); j=s.index('  // The visor opening for')
s=s[:i]+'''  // why: the flap covers the tire, 3 to 4 mm away from it. This arch shows the rim and leaves the axle's screw in reach
  sketch arch_plan on yz(80 mm) { disc = circle(r: 27 mm, center: [wheel_y, wheel_z]) }
  arch = cut(arch_plan, depth: 20 mm, from: -20 mm)
  arch_left = mirror(arch, across: yz)

'''+s[j:]
i=s.index('  // The mouth, open below'); j=s.index('  // why: the shell drops straight down over the lidar')
s=s[:i]+'''  // The grin: the motion sensor looks out of it. The bumper goes on below it
  // why: narrow at the bottom, so that it prints upside down with only a short bridge
  sketch mouth_plan on xz(95 mm) { m = polygon([[-9 mm, 25.5 mm], [9 mm, 25.5 mm], [28 mm, 50 mm], [-28 mm, 50 mm]], corner: [4 mm, 4 mm, 5 mm, 5 mm]) }
  mouth = cut(mouth_plan, depth: 44 mm, both: true)

'''+s[j:]
open('project/shell.part.txt','w').write(s)
import json
json.dump({"title":"Fit the servo more closely","reason":"You saw 2 to 2.5 mm of room between the servo and its mounts. The mounts are now 41.5 mm apart, so about 1 to 1.5 mm in all should be left."},open('project/change.json','w'))

# A disc in each wheel, so that the gears don't show between the spokes
open('project/wheel_disc.part.txt','w').write('''partdown 3
part "Wheel disc" {
  material "PETG"
  color "#c02a26"
  made by print(walls: 4, infill: 30, supports: false)
  or made by print(process: "SLS"), material "PA12"
  // why: it sits in the back of the rim and turns with it, so that neither the gears show nor a finger gets to them between the spokes
  // rough: the rim's inside, 42 mm across, is read from photos
  sketch disc_plan on yz(11 mm) { d = circle(d: 41.6 mm) - circle(d: 15 mm) }
  disc = extrude(disc_plan, 1.2 mm)
  frame hub = place(origin: [-2.5 mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
}
''')
m=open('project/main.asm.txt').read(); i=m.rindex('}')
for q,x in(('r',''),('l',', mirror: yz')):
    m=m[:m.rindex('}')]+f'  use wheel_disc_{q} = part("wheel_disc.part"{x})\n  joint wheel_disc_{q}_on = fixed(small_{q}.hub, wheel_disc_{q}.hub, same_way: true)\n}}\n'
open('project/main.asm.txt','w').write(m)
t=json.load(open('project/try_it.tab.txt'))
for c in t['scenes'][1]['steps'][:]:
    if c.get('change')=='rim_r': t['scenes'][1]['steps'].insert(t['scenes'][1]['steps'].index(c),dict(c,change='wheel_disc_r',opacity=0.1)); break
else: raise SystemExit('no step')
json.dump(t,open('project/try_it.tab.txt','w'),indent=1,ensure_ascii=False)

"""The front is L mm longer, so the SR501 sits flush as the nose, and a rounded top replaces the pointed lip (2026-12-31). Run after mouth.py: python3 front.py"""
import sys,os,re
SHARP='--sharp' in sys.argv; sys.argv=[a for a in sys.argv if a!='--sharp']   # --sharp keeps the pointed lip below the eyes
L=float(sys.argv[1]) if len(sys.argv)>1 else 12
NZ=float(sys.argv[2]) if len(sys.argv)>2 else 68
os.chdir('project')   # runs after mouth.py. Leave this script out to get the shorter front with the boxed nose back
def ed(f,prs):
    s=open(f).read()
    for a,b in prs:
        assert s.count(a)>=1,(f,a[:70]); s=s.replace(a,b)
    open(f,'w').write(s)
Y=lambda y:f'{y-L:g}'
# the rings: from y -20 forward, stretched so that every ring's front moves L
out=[]
P=r'\[(-?[\d.]+) mm, (-?[\d.]+) mm, (-?[\d.]+) mm\]'
for l in open('shell.part.txt').read().split('\n'):
    p=re.findall(P,l)
    if len(p)>20:
        m=min(float(t[1]) for t in p)
        def f(t):
            y=float(t[2]); k=min(1,max(0,(-20-y)/(-20-m)))
            return f'[{t[1]} mm, {y-L*k:.2f} mm, {t[3]} mm]'
        l=re.sub(P,f,l)
    out.append(l)
s='\n'.join(out)
i=s.index('  // The nose: a housing'); j=s.index('\n',s.index('  nose_hole = cut',i))+1
PL=f'origin: [0, {-98.25-L:g} mm, {NZ} mm], z: [0, -0.9986, 0.0523], x: [1, 0, 0]'
s=s[:i]+f'''  // The nose: only the motion sensor's dome comes out. Measured: the cap has a square base of 23.5 mm, 3.2 mm thick, in front of a board of 33 x 25 mm
  // why: about 2 mm of wall stays in front of the square base, so that only the round dome comes through
  frame nose_aim = place({PL})
  sketch nose_base_plan on nose_aim {{ r = rect(24.3 mm, 24.3 mm, corner: 0.8 mm) }}
  nose_base = cut(nose_base_plan, depth: 6 mm, from: -4.8 mm)
  // Room for the board and the parts on its back
  sketch nose_seat_plan on nose_aim {{ r = rect(34.2 mm, 26.8 mm, corner: 1 mm) }}
  nose_seat = cut(nose_seat_plan, depth: 15.6 mm, from: -3.2 mm)
  // Two posts for the board's own screw holes: about 2 mm wide and 29.4 mm apart, by photo
  // why: 0.2 mm short, so that the screws press the dome's base against the wall and don't bend the board
  sketch nose_posts_plan on nose_aim {{ p = circle(d: 5 mm, center: [14.7 mm, 0]) + circle(d: 5 mm, center: [-14.7 mm, 0]) }}
  nose_posts = extrude(nose_posts_plan, 3.6 mm, from: 1.8 mm)
  // why: 1.4 mm for screws of about 1.7 mm that cut their own thread. About 1 mm of wall stays in front of the hole, so screws longer than 5 mm would come through
  sketch nose_pilot_plan on nose_aim {{ p = circle(d: 1.4 mm, center: [14.7 mm, 0]) + circle(d: 1.4 mm, center: [-14.7 mm, 0]) }}
  nose_pilots = cut(nose_pilot_plan, depth: 4 mm, from: -5.2 mm)
  sketch nose_plan on nose_aim {{ c = circle(d: 23.6 mm) }}
  nose_hole = cut(nose_plan, depth: 30 mm, both: true)
'''+s[j:]
open('shell.part.txt','w').write(s)
ed('shell.part.txt',[('-80.442 mm',Y(-80.442)+' mm'),('[-100 mm, 55.3 mm]',f'[{Y(-100)} mm, 55.3 mm]'),('[-100 mm, 73.8 mm]',f'[{Y(-100)} mm, 73.8 mm]'),('xz(99 mm)',f'xz({99+L:g} mm)'),('xz(105.4 mm)',f'xz({105.4+L:g} mm)'),('xz(100 mm)',f'xz({100+L:g} mm)')])
ed('face.part.txt',[('-79.928 mm',Y(-79.928)+' mm'),('[-95 mm, 78 mm], [-92 mm, 83 mm], [-84 mm, 96.5 mm]',f'[-95 mm, 68 mm], [{Y(-92)} mm, 83 mm], [{Y(-84)} mm, 96.5 mm]')])
for f,y in (('display',-77.27),('eyes',-77.35),('camera',-77.27),('sonar',-87),('drop',-80)): ed(f+'.part.txt',[(f'{y:g} mm',Y(y-(1.5 if f=='drop' else 0))+' mm')])
ed('sensor_bar.part.txt',[('-87 mm',Y(-87)+' mm'),('[-85 mm,',f'[{Y(-85)} mm,'),('[-78 mm,',f'[{Y(-78)} mm,')])
s=open('pir.part.txt').read(); i=s.index('  frame aim'); j=s.index('\n',i); open('pir.part.txt','w').write(s[:i]+f'  frame aim = place({PL})'+s[j:])

ed('face.part.txt',[('  // Four posts hold',"  // why: room for the top of the motion sensor's board. Hidden behind the shell's edge\n  sketch chin_notch_plan on lean { n = rect(35 mm, 12 mm, center: [0, -27.5 mm]) }\n  chin_notch = cut(chin_notch_plan, depth: 20 mm, both: true)\n  // Four posts hold")])

# Measured 2026-12-31 from Iman's caliper photos: tall parts reach about 8 mm behind the board, up to its corners.
# The straight plug would reach about 13 to 17 mm, so the pins are drawn bent flat over the low middle of the board.
ed('pir.part.txt',[('rect(32.5 mm, 24 mm)','rect(33 mm, 25 mm) - circle(d: 2 mm, center: [14.7 mm, 0]) - circle(d: 2 mm, center: [-14.7 mm, 0])'),('  sketch dome_plan on aim','  sketch base_plan on aim { b = rect(23.5 mm, 23.5 mm) }\n  base = extrude(base_plan, 3.3 mm, from: 1.5 mm)\n  sketch dome_plan on aim'),('13 mm, from: 1.5 mm','14 mm, from: 4.7 mm'),('rect(24 mm, 20 mm)','rect(33.4 mm, 26 mm) - rect(4.6 mm, 5 mm, center: [14.7 mm, 0]) - rect(4.6 mm, 5 mm, center: [-14.7 mm, 0])'),('9.5 mm, from: -9.4 mm','8.3 mm, from: -8.2 mm')])
ed('shell.part.txt',[('rect(24 mm, 4 mm), at: grid(center: [0, 48 mm], count: [3, 4], step: [25.8 mm, 6 mm])','rect(24 mm, 3.4 mm), at: grid(center: [0, 45.3 mm], count: [3, 4], step: [25.8 mm, 5.2 mm])')])

# Iman, 2026-12-31, on the picture: "remove this vertex". The pointed lip below the eyes is gone: a rounded top joins the visor and the front wall
if not SHARP:
    P0=lambda y,z: f'[{y-(L-12):.2f} mm, {z} mm]'
    ed('shell.part.txt',[('  // Trim everything back to the smooth form',f"""  // why: a rounded top from the visor to the front wall, in place of a pointed lip
  sketch brow_plan on yz(-75 mm) {{ b = path({P0(-105.3,87.35)}, arc({P0(-119,80)}, through: {P0(-113.8,85.9)}), line({P0(-119,77)}), arc({P0(-104,85.15)}, through: {P0(-112.6,83.8)})) }}
  brow = extrude(brow_plan, 150 mm)

  // Trim everything back to the smooth form"""),
('slab = rect(170 mm, 105 mm, center: [0, 28.5 mm])','slab = rect(170 mm, 102 mm, center: [0, 30 mm])'),
('  // why: the flap covers the tire',f"""  sketch brow_cut_plan on yz {{ b = path({P0(-105.3,87.35)}, arc({P0(-119,80)}, through: {P0(-113.8,85.9)}), line({P0(-135,80)}), line({P0(-135,112.6)}), line({P0(-90.2,112.6)})) }}
  brow_cut = cut(brow_cut_plan, depth: 180 mm, both: true)

  // why: the flap covers the tire""")])

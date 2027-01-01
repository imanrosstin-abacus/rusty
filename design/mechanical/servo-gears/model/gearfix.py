"""Runs after seats.py. The servo is taller than the data used at first: Iman's photos of corner 4 (2027-01-01) show its collar at about
44.4 mm instead of 42.5 mm, so the star and the big gear sat about 2 mm too far out. The teeth now reach back towards the servo."""
P='/home/user/drive/project/'
def ed(f,prs):
    s=open(P+f).read()
    for a,b in prs:
        assert s.count(a)==1,(f,a,s.count(a)); s=s.replace(a,b)
    open(P+f,'w').write(s)
OUT=2.0      # how much further out the star really sits
BACK=1.9     # the teeth start this much closer to the servo than the star's arms
T=7.2        # width of the teeth
WEB=1.2      # plastic between the star and the screw's head
o=T-BACK     # outer face, from the star's arms
ed('big_gear.part.txt',[
 ('sketch teeth on yz {',f'sketch teeth on yz({-BACK} mm) {{'),
 ('body = extrude(teeth, 7.6 mm)',f'body = extrude(teeth, {T-.4:.1f} mm)'),
 ('sketch foot on yz(7.5 mm)',f'sketch foot on yz({o-.5:.1f} mm)'),
 ('origin: [8 mm, 0, 0]',f'origin: [{o:.1f} mm, 0, 0]'),
 ("  // The servo's six-armed star sits in here\n","  // The servo's six-armed star drops in here, 1.9 mm deep below the teeth's edge. why: the star sits about 2 mm further out than the small gear (Iman's photos, 2027-01-01), so the teeth reach back around it\n"),
 ('star_pocket = cut(star_plan, depth: 2.9 mm)',f'star_pocket = cut(star_plan, depth: {2.8+BACK+.1:.1f} mm)'),
 ('sketch star_plan on yz(2.9 mm)','sketch star_plan on yz(2.8 mm)'),
 ("// why: the screw's head must not stick out, because the tire passes only a few mm away",f"// why: the screw's head sticks out {2.8+WEB+3-o:.1f} mm here, because the tire passes only a few mm away"),
 ('sketch head_plan on yz(8 mm)',f'sketch head_plan on yz({o:.1f} mm)'),
 ('head = cut(head_plan, depth: 3.2 mm)',f'head = cut(head_plan, depth: {o-2.8-WEB:.1f} mm)'),
 ('  frame hub =','''  frame number_face = place(origin: [-1.9 mm, 0, 0], z: [-1, 0, 0], x: [0, 1, 0])
  sketch number_plan on number_face { n = text("2", height: 4 mm, font: sans, at: [-17.5 mm, 6.5 mm], align: center) }
  number = cut(number_plan, depth: 0.5 mm)
  frame hub ='''),
])
ed('servo.part.txt',[('body = extrude(body_plan, 37 mm)','body = extrude(body_plan, 38.3 mm)'),('boss = extrude(boss_plan, 4.5 mm)','boss = extrude(boss_plan, 6.4 mm)'),
 ('origin: [45.5 mm, sy, sz]',f'origin: [{45.5+OUT} mm, sy, sz]'),
 ('  boss = ','''  // The raised part next to the shaft, by photo
  sketch plate_plan on yz(39 mm) { b = rect(20 mm, 18 mm, center: [sy + 19 mm, sz]) }
  plate = extrude(plate_plan, 3.7 mm)
  boss = ''')])
ed('star.part.txt',[('sketch neck_plan on yz(-2.8 mm)','sketch neck_plan on yz(-3.0 mm)'),('extrude(neck_plan, 3.2 mm)','extrude(neck_plan, 3.4 mm)'),
 ('sketch head_plan on yz(4.9 mm)',f'sketch head_plan on yz({2.8+WEB+.05:.2f} mm)'),('shank = extrude(shank_plan, 3.5 mm)','shank = extrude(shank_plan, 2.5 mm)')])
ed('small_gear.part.txt',[('  frame print_bed =','''  // Number 2: this one has the 2.5 mm longer hex
  frame number_face = place(origin: [12 mm, 0, 6.025 mm], z: [0, 0, 1], x: [0, 1, 0])
  sketch number_plan on number_face { n = text("2", height: 4 mm, font: sans, at: [0, 0], align: center) }
  number = cut(number_plan, depth: 0.4 mm)
  frame print_bed =''')])

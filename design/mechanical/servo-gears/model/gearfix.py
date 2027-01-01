"""Runs after seats.py. The servo is taller than the data used at first: Iman's photos of corner 4 (2027-01-01) show its collar at about
44.4 mm instead of 42.5 mm, so the star and the big gear sit about 2 mm further out than drawn.
Iman's choice: the bearing block gets 2 mm longer towards the wheel, and both printed gears (rusty-final-gears-test.3mf) stay."""
P='/home/user/drive/project/'
OUT=2.0      # how much further out the star really sits, and how much longer the block gets
def ed(f,prs):
    s=open(P+f).read()
    for a,b in prs:
        assert s.count(a)==1,(f,a,s.count(a)); s=s.replace(a,b)
    open(P+f,'w').write(s)
def room(x,y0,y1,top):
    R=[[x,top],[x,y0],[56.6,y1],[70,y1],[70,top]]
    f=lambda sg:'polygon(['+', '.join(f'[{sg*x} mm, {y} mm]' for x,y in R)+'])'
    return f(1)+' + '+f(-1)
ed('deck.part.txt',[
 ('block = extrude(block_plan, 17 mm)',f"block = extrude(block_plan, {17+OUT:g} mm)"),
 ('  sketch block_plan on',"  // why: 2 mm longer towards the wheel since 2027-01-01 (Iman's idea), so that the small gear meets the big one over its full width, and the bearings sit 14 mm apart\n  sketch block_plan on"),
 ('sketch bore_plan on yz(45 mm)',f'sketch bore_plan on yz({45+OUT:g} mm)'),
 ('sketch seat_plan on yz(44.5 mm)',f'sketch seat_plan on yz({44.5+OUT:g} mm)'),
 ('axle_r = place(origin: [45.5 mm,',f'axle_r = place(origin: [{45.5+OUT} mm,'),
 ('axle_l = place(origin: [-45.5 mm,',f'axle_l = place(origin: [{-45.5-OUT} mm,'),
 ('  frame axle_r =',f"""  // Room for the tires
  sketch tire_room_plan on xy(under) {{ r = {room(55,-55.5,-62,-40)} }}
  tire_room = cut(tire_room_plan, depth: 20 mm, both: true)
  frame axle_r ="""),
])
ed('sensor_bar.part.txt',[('  frame o =',f"""  // Room for the tires
  sketch tire_room_plan on xy(48.9 mm) {{ r = {room(54.5,-58.5,-68,-50)} }}
  tire_room = cut(tire_room_plan, depth: 10 mm, both: true)
  // Room for the longer bearing blocks
  sketch block_room_plan on xy(48.9 mm) {{ r = rect(4 mm, 4 mm, center: [45 mm, -56 mm]) + rect(4 mm, 4 mm, center: [-45 mm, -56 mm]) }}
  block_room = cut(block_room_plan, depth: 10 mm, both: true)
  frame o =""")])
ed('bearing.part.txt',[('hub_far = place(origin: [18 mm,',f'hub_far = place(origin: [{18+OUT:g} mm,')])
ed('servo.part.txt',[('body = extrude(body_plan, 37 mm)','body = extrude(body_plan, 38.3 mm)'),('boss = extrude(boss_plan, 4.5 mm)','boss = extrude(boss_plan, 6.4 mm)'),
 ('origin: [45.5 mm, sy, sz]',f'origin: [{45.5+OUT} mm, sy, sz]'),
 ('  boss = ','''  // The raised part next to the shaft, by photo
  sketch plate_plan on yz(39 mm) { b = rect(20 mm, 18 mm, center: [sy + 19 mm, sz]) }
  plate = extrude(plate_plan, 3.7 mm)
  boss = ''')])
ed('star.part.txt',[('sketch neck_plan on yz(-2.8 mm)','sketch neck_plan on yz(-3.0 mm)'),('extrude(neck_plan, 3.2 mm)','extrude(neck_plan, 3.4 mm)')])
# Iman, 2027-01-01: the small gear as printed stays, and so does its gap to the tire. So the 2.5 mm from gen.py and skirt.py go back
ed('small_gear.part.txt',[('hex = extrude(hex_plan, 18 mm)','hex = extrude(hex_plan, 15.5 mm)'),('origin: [25.9 mm, 0, 0]','origin: [23.4 mm, 0, 0]')])
for f in ('rim','tire','wheel_disc'):
    ed(f+'.part.txt',[('frame hub = place(origin: [-2.5 mm, 0, 0]','frame hub = place(origin: [0, 0, 0]')])
ed('axle.part.txt',[('yz(-31.8 mm)','yz(-34.3 mm)'),('yz(28.1 mm)','yz(25.6 mm)'),('yz(-24 mm)',f'yz({-24-OUT:g} mm)'),('yz(-19 mm)',f'yz({-19-OUT:g} mm)')])
# The cover follows the gears
ed('gear_cover.part.txt',[('sketch strip_plan on yz(45.1 mm)','sketch strip_plan on yz(47.1 mm)'),('strip = extrude(strip_plan, 8.9 mm)','strip = extrude(strip_plan, 7.9 mm)'),
 ('back = extrude(back_plan, 8.9 mm)','back = extrude(back_plan, 9.9 mm)'),('[[-51.071 mm, 39.929 mm]','[[-51.420 mm, 39.580 mm], [-51.710 mm, 40.568 mm]'),('tab = extrude(tab_plan, 24 mm)','tab = extrude(tab_plan, 25 mm)'),('origin: [54 mm, 0, 0]','origin: [55 mm, 0, 0]')])
ed('try_it.tab.txt',[('"half_track": "68.5 mm"','"half_track": "69.2 mm"')])

"""All parts but the shell, and the assembly. Run by build.sh after gen.py."""
import numpy as np
from gen import *
H,hn,S,sn,TL,tn,M,un=np.load(P+'../pts.npy')
W={}
HEAD='partdown 3\npart "%s" {\n'
O='  frame o = place(origin: [0, 0, 0], z: [0, 0, 1])\n}\n'
PR='''  material "PETG"
  color "%s"
  made by print(walls: %d, infill: %d)
  or made by print(process: "SLS"), material "PA12"
'''
PLUM="#4b2f45"; IV="#f0e2c4"
W['chassis']=HEAD%'Chassis deck'+PR%(PLUM,4,25)+'''
  param thick = 4 mm in 3..6 mm "Deck thickness"
  param insert_d = 4 mm in 3.8..5 mm "Hole for M3 inserts"
  let axle_y = -18 mm
  let axle_z = 40.8 mm
  let under = 51 mm

  // Narrow between the wheels, wide in front and behind
  sketch plan on xy(under) {
    middle = rect(80 mm, 150 mm, center: [0, 2 mm])
    nose = rect(114 mm, 15 mm, center: [0, -74.5 mm], corner: 7 mm)
    tail = rect(122 mm, 57 mm, center: [0, 59.5 mm], corner: 20 mm)
    outline = middle + nose + tail
  }
  deck = extrude(plan, thick)

  // why: each servo slides in between these two beams and is screwed to their ends
  sketch beams_plan on xy(under) {
    front = rect(56.2 mm, 11 mm, center: [0, axle_y - 36.5 mm])
    back = rect(56.2 mm, 11 mm, center: [0, axle_y + 16.1 mm])
  }
  beams = extrude(beams_plan, 20.6 mm, down: true)
  // why: the wire leaves the servo at this end, and the servo is lifted in from below. Its sleeve sticks out 3 to 4 mm, and the wire needs room to bend
  sketch wire_gap_plan on xy(under) { w = rect(28 mm, 8 mm, center: [0, axle_y + 14.6 mm]) }
  wire_gap = cut(wire_gap_plan, depth: 20.6 mm)
  // why: the servos measured 20.6 mm wide, so they need more room under the deck than their usual 19.7 mm
  sketch servo_room_plan on deck.bottom { r = rect(56.2 mm, 41.6 mm, center: [0, 10.2 mm - axle_y]) + rect(11.9 mm, 58 mm, center: [34.05 mm, 10.2 mm - axle_y]) + rect(11.9 mm, 58 mm, center: [-34.05 mm, 10.2 mm - axle_y]) }
  servo_room = cut(servo_room_plan, depth: 0.8 mm)
  // rough: holes 49.5 x 10 mm apart. A photo of the servo gives about 49 x 10 to 10.5 mm, within the play of its open slots
  servo_right = hole(beams.right, at: [[axle_y - 34.9 mm, axle_z - 5 mm], [axle_y - 34.9 mm, axle_z + 5 mm], [axle_y + 14.6 mm, axle_z - 5 mm], [axle_y + 14.6 mm, axle_z + 5 mm]], d: insert_d, depth: 9 mm)
  servo_left = hole(beams.left, at: [[34.9 mm - axle_y, axle_z - 5 mm], [34.9 mm - axle_y, axle_z + 5 mm], [-axle_y - 14.6 mm, axle_z - 5 mm], [-axle_y - 14.6 mm, axle_z + 5 mm]], d: insert_d, depth: 9 mm)

  // Bosses under the deck give the rear inserts of the battery module enough depth. The front ones sit in the servo beam
  sketch battery_boss_plan on xy(under) { b = circle(d: 10 mm, center: [23 mm, 32.5 mm]) + circle(d: 10 mm, center: [-23 mm, 32.5 mm]) }
  battery_bosses = extrude(battery_boss_plan, 4 mm, down: true)
  // Holes for M3 inserts, 46 x 86 mm apart as read from photos of the module, within about 0.5 mm
  // why: only 6.2 mm deep in front, because the servo's screws cross below
  battery_front = hole(deck.top, at: [[23 mm, -53.5 mm], [-23 mm, -53.5 mm]], d: insert_d, depth: 6.2 mm)
  battery_rear = hole(deck.top, at: [[23 mm, 32.5 mm], [-23 mm, 32.5 mm]], d: insert_d, depth: 7 mm)

  // rough: the caster's holes, about 25 x 32 mm, are not measured
  caster_holes = hole(deck.top, at: grid(center: [0, 70 mm], count: [2, 2], step: [25 mm, 32 mm]), d: 3.4 mm)

  tray_screws = hole(deck.top, at: [[34 mm, -60 mm], [-34 mm, -60 mm], [34 mm, 46 mm], [-34 mm, 46 mm]], d: 3.4 mm)
  shell_screws = hole(deck.top, at: [[50.5 mm, -76 mm], [-50.5 mm, -76 mm], [52 mm, 77 mm], [-52 mm, 77 mm]], d: 3.4 mm)
  face_screws = hole(deck.top, at: [[29 mm, -76 mm], [-29 mm, -76 mm]], d: 3.4 mm)

  // Ways through for the servo and sensor wires, and for a strap round the speaker
  sketch wires_plan on deck.top { w = slot(from: [35 mm, -38 mm], to: [35 mm, -16 mm], width: 5.5 mm) + slot(from: [-35 mm, -38 mm], to: [-35 mm, -16 mm], width: 5.5 mm) + slot(from: [-6 mm, -70 mm], to: [6 mm, -70 mm], width: 7 mm) + rect(3 mm, 16 mm, center: [47 mm, 75 mm], corner: 1 mm) + rect(3 mm, 16 mm, center: [-47 mm, 75 mm], corner: 1 mm) }
  wires = cut(wires_plan, depth: thick)

  // why: wedges aim the two drop sensors 30 degrees forward of straight down
  sketch wedge_plan on yz(28 mm) { w = polygon([[-82.5 mm, under + 1 mm], [-82.5 mm, 46 mm], [-69 mm, 38.2 mm], [-69 mm, under + 1 mm]]) }
  wedge = extrude(wedge_plan, 26 mm)
  wedge_left = mirror(wedge, across: yz)

  frame print_bed = place(deck.top, at: [0, 0])
'''+O
W['tray']=HEAD%'Computer tray'+PR%(PLUM,3,20)+'''
  param thick = 4 mm in 3..6 mm "Tray thickness"
  param insert_d = 4 mm in 3.8..5 mm "Hole for M3 inserts"
  let under = 91 mm
  let pi_x = 36 mm
  let pi_y = 0.5 mm

  // Holds the Raspberry Pi on the right and the breadboard on the left, above the battery
  sketch plan on xy(under) { outline = rect(134 mm, 119 mm, center: [0, -7.5 mm], corner: 14 mm) }
  tray = extrude(plan, thick)

  // Four legs stand on the deck
  let leg_places = [[34 mm, -60 mm], [-34 mm, -60 mm], [34 mm, 46 mm], [-34 mm, 46 mm]]
  sketch legs_plan on xy(55 mm) { legs = repeat(circle(d: 10 mm), at: leg_places) }
  legs = extrude(legs_plan, 37 mm)
  leg_inserts = hole(legs.bottom, at: [[34 mm, 60 mm], [-34 mm, 60 mm], [34 mm, -46 mm], [-34 mm, -46 mm]], d: insert_d, depth: 9 mm)

  // why: side skirts keep hair and fingers in the wheels away from the wiring. They hang here, so that the shell can lift straight off
  sketch skirt_plan on xy(56 mm) { s = rect(2 mm, 88 mm, center: [47 mm, -18 mm]) + rect(2 mm, 88 mm, center: [-47 mm, -18 mm]) }
  skirts = extrude(skirt_plan, 36 mm)

  // why: the Pi lies flat, so its underside and SD card need this opening
  sketch window_plan on tray.top { w = rect(42 mm, 74 mm, center: [pi_x, pi_y - 1 mm], corner: 4 mm) + rect(40 mm, 62 mm, center: [-35 mm, -1 mm], corner: 8 mm) }
  windows = cut(window_plan, depth: thick)
  // M2.5 screws cut their own thread here
  pi_holes = hole(tray.top, at: [[pi_x - 24.5 mm, pi_y - 39 mm], [pi_x + 24.5 mm, pi_y - 39 mm], [pi_x - 24.5 mm, pi_y + 19 mm], [pi_x + 24.5 mm, pi_y + 19 mm]], d: 2.1 mm)
  mast_screws = hole(tray.top, at: [[24 mm, -51 mm], [-24 mm, -51 mm], [0, 47 mm]], d: 3.4 mm)
  // Cables pass at the front and between the boards
  sketch pass_plan on tray.top { w = slot(from: [-12 mm, -57 mm], to: [12 mm, -57 mm], width: 9 mm) + slot(from: [0, -28 mm], to: [0, 24 mm], width: 7 mm) }
  passes = cut(pass_plan, depth: thick)
  // The display's plugs stick out backwards through one of these. Both sides have one, so that the display fits either way round
  sketch plug_plan on tray.top { w = rect(6 mm, 30 mm, center: [42.5 mm, -59 mm]) + rect(6 mm, 30 mm, center: [-42.5 mm, -59 mm]) }
  plug_room = cut(plug_plan, depth: thick)

  frame print_bed = place(tray.top, at: [0, 0])
'''+O
W['mast']=HEAD%'Lidar mast'+PR%(PLUM,3,20)+'''
  param thick = 4 mm in 3..6 mm "Plate thickness"
  param insert_d = 4 mm in 3.8..5 mm "Hole for M3 inserts"
  let under = 134 mm

  // why: three legs miss the Pi, the breadboard and the USB plugs
  sketch plan on xy(under) {
    seat = rect(56 mm, 56 mm, center: [0, 2 mm], corner: 5 mm)
    outline = round(seat + slot(from: [24 mm, -51 mm], to: [21 mm, -20 mm], width: 12 mm) + slot(from: [-24 mm, -51 mm], to: [-21 mm, -20 mm], width: 12 mm) + slot(from: [0, 47 mm], to: [0, 20 mm], width: 14 mm), 2 mm) - circle(d: 24 mm, center: [0, 2 mm])
  }
  plate = extrude(plan, thick)
  sketch legs_plan on xy(95 mm) { legs = circle(d: 10 mm, center: [24 mm, -51 mm]) + circle(d: 10 mm, center: [-24 mm, -51 mm]) + circle(d: 10 mm, center: [0, 47 mm]) }
  legs = extrude(legs_plan, 40 mm)
  leg_inserts = hole(legs.bottom, at: [[24 mm, 51 mm], [-24 mm, 51 mm], [0, -47 mm]], d: insert_d, depth: 9 mm)
  // why: the fan bracket hangs from here, because the tray has no free spot beside the Pi
  sketch hanger_plan on xy(under + 1 mm) { h = rect(16.5 mm, 8 mm, center: [21.25 mm, 6 mm], corner: 1 mm) }
  hanger = extrude(hanger_plan, 21 mm, down: true)
  sketch hanger_holes on xz(-2 mm) { h = circle(d: insert_d, center: [18.5 mm, 122 mm]) + circle(d: insert_d, center: [25.5 mm, 122 mm]) }
  hanger_inserts = cut(hanger_holes, depth: 6 mm)
  // why: with M2.5 x 6 screws about 3 mm goes into the lidar. More than 4 mm damages it
  lidar_screws = hole(plate.bottom, at: grid(center: [0, -2 mm], count: [2, 2], step: [43 mm, 43 mm]), d: 2.8 mm, counterbore_d: 5.4 mm, counterbore_depth: 1 mm)
  frame print_bed = place(plate.top, at: [0, 0])
'''+O
W['face']=HEAD%'Face frame'+PR%(PLUM,3,20)+'''
  param insert_d = 4 mm in 3.8..5 mm "Hole for M3 inserts"

  // The mask leans back 31 degrees, just behind the visor
  frame lean = place(origin: [0, -79.928 mm, 104.176 mm], z: [0, -0.8575, 0.5145], x: [1, 0, 0])
  sketch mask_plan on lean { m = polygon([[-41 mm, -26 mm], [41 mm, -26 mm], [41 mm, 14 mm], [17 mm, 43 mm], [-17 mm, 43 mm], [-41 mm, 14 mm]], corner: 5 mm) }
  mask = extrude(mask_plan, 3 mm, down: true)

  // Upright plate for the two lower sensors
  sketch chest_plan on xz(87.6 mm) { c = rect(68 mm, 24.3 mm, center: [0, 66 mm], corner: 3 mm) + rect(48 mm, 40 mm, center: [0, 47 mm], corner: 3 mm) }
  chest = extrude(chest_plan, 3 mm)
  // Joins the upright plate to the mask
  sketch shelf_plan on yz { s = polygon([[-89.6 mm, 74 mm], [-89.6 mm, 78 mm], [-91 mm, 80.8 mm], [-93 mm, 82 mm], [-93 mm, 77 mm]]) }
  shelf = extrude(shelf_plan, 68 mm, both: true)
  // Two feet screwed to the deck from below
  sketch feet_plan on xy(55 mm) { f = rect(10 mm, 18 mm, center: [29 mm, -79.4 mm]) + rect(10 mm, 18 mm, center: [-29 mm, -79.4 mm]) }
  feet = extrude(feet_plan, 7 mm)
  feet_inserts = hole(feet.bottom, at: [[29 mm, 76 mm], [-29 mm, 76 mm]], d: insert_d, depth: 5 mm)

  // The picture is 48.96 x 36.72 mm, so it shows with 0.4 to 0.5 mm to spare on every side
  sketch screen_plan on lean { s = rect(50 mm, 37.6 mm, center: [0, -3.5 mm], corner: 1.5 mm) }
  screen = cut(screen_plan, depth: 20 mm, both: true)
  // Four posts hold the display's board from behind, with M3 x 6 mm screws that cut their own thread
  // why: they sit 4.85 mm to the side of the opening, because the picture isn't in the middle of the board. The row of pins is on the side of the Pi
  // rough: the 4.85 mm comes from the drawing of the MSP2402, and a photo gives about 4.7 mm
  frame lean_back = place(origin: [0, -79.928 mm, 104.176 mm], z: [0, 0.8575, -0.5145], x: [1, 0, 0])
  let post_places = [[36.52 mm, 21.86 mm], [36.52 mm, -14.86 mm], [-30.74 mm, 21.86 mm], [-30.74 mm, -14.86 mm]]
  sketch posts_plan on lean_back { p = repeat(circle(d: 5.8 mm), at: post_places) }
  posts = extrude(posts_plan, 5.3 mm, from: 2.5 mm)
  sketch post_holes_plan on lean_back { p = repeat(circle(d: 2.6 mm), at: post_places) }
  post_holes = cut(post_holes_plan, depth: 5.8 mm, from: -7.8 mm)
  sketch lens_plan on lean { c = circle(d: 9 mm, center: [0, 29 mm]) }
  lens = cut(lens_plan, depth: 20 mm, both: true)

  sketch sonar_plan on chest.front { c = circle(d: 16.5 mm, center: [13 mm, 66 mm]) + circle(d: 16.5 mm, center: [-13 mm, 66 mm]) }
  sonar = cut(sonar_plan, depth: 3 mm)
  sketch dome_plan on chest.front { c = circle(d: 23.6 mm, center: [0, 39 mm]) }
  dome = cut(dome_plan, depth: 3 mm)
'''+O
# horn
n=hn; base=H+2.5*n
pts=[base-n*4, base+n*8, base+n*15+[1,-1,0], base+[17,-6,15.5], base+[22,-7,21.5], base+[24,-3,27.5], base+[22.5,4,31.5]]
dia=[34,31,26,20.5,15.5,11.5,8]
top=max(p[2]+q/2 for p,q in zip(pts,dia)); print('horn top',top, 'xmax',max(p[0]+q/2 for p,q in zip(pts,dia)))
# front of ear: direction f perpendicular to n toward -Y
f=np.array([0,-1,0.])-n*np.dot([0,-1,0],n); f/=np.linalg.norm(f)
ear=base+n*12+f*18
# ridges: rings along the horn
W['horn']=HEAD%'Horn with ear'+PR%(IV,3,20)+f'''
  // why: tips are blunt, 8 mm across, and stay below the lidar's beam
  frame seat = place(origin: {v(base)}, z: {d(-n)}, x: [0, 1, 0])
  frame out = place(origin: {v(base)}, z: {d(n)}, x: [0, 1, 0])
  horn = sculpt([
    limb([{", ".join(v(p) for p in pts)}], d: [{", ".join(f"{q} mm" for q in dia)}]),
    cut(ball({v(ear)}, d: 16 mm), blend: 2 mm)
  ], blend: 6 mm, detail: 0.6 mm)
  // Flat foot that sits on the body
  sketch foot_plan on seat {{ s = rect(80 mm, 80 mm) }}
  foot = cut(foot_plan, depth: 50 mm, from: -50 mm)
  // The USB microphone, 22 x 19 x 7 mm, slides in here
  sketch mic_plan on seat {{ s = rect(8.4 mm, 20 mm, corner: 1 mm) }}
  mic = cut(mic_plan, depth: 16 mm)
  // Sound holes from the ear to the microphone
  frame ear_front = place(origin: {v(ear-f*7)}, z: {d(f)})
  sound = hole(ear_front, at: [[0, 0], [3.6 mm, 0], [-3.6 mm, 0], [0, 3.6 mm], [0, -3.6 mm]], d: 2 mm, depth: 9 mm)
  // rough: insert diameter
  inserts = hole(seat, at: [[12 mm, 0], [-12 mm, 0]], d: 4 mm, depth: 5.5 mm)
  frame print_bed = place(origin: {v(base)}, z: {d(-n)})
'''+O
# tail
b=TL.copy(); b[0]=0; b=b+tn
tp=[b-tn*3,b+tn*7,b+[0,16,9],b+[0,20,16],b+[0,20,22]]
tip=b+np.array([0,20,23])
W['tail']=HEAD%'Tail'+PR%(IV,4,30)+f'''
  // why: short, thick and blunt, so it doubles as a pull tab and survives knocks
  frame seat = place(origin: {v(b)}, z: {d(-tn)}, x: [1, 0, 0])
  tail = sculpt([
    limb([{", ".join(v(p) for p in tp)}], d: [23 mm, 18 mm, 12 mm, 10 mm, 10 mm]),
    slab(polygon([[-16 mm, -7 mm], [0, -2 mm], [16 mm, -7 mm], [0, 15 mm]], corner: 3 mm), 9 mm, on: xz, round: 5 mm, at: {v(tip)}, blend: 2 mm)
  ], blend: 5 mm, detail: 0.5 mm)
  sketch foot_plan on seat {{ s = rect(60 mm, 60 mm) }}
  foot = cut(foot_plan, depth: 40 mm, from: -40 mm)
  inserts = hole(seat, at: [[6 mm, 0], [-6 mm, 0]], d: 4 mm, depth: 7 mm)
  frame print_bed = place(origin: {v(b)}, z: {d(-tn)})
'''+O
# ear pod: a teardrop along the side, cut to the body's own curve
ys=[-55,-42,-22,0,20,40]; dia=[25,38,38,31,22,12]; sink=[-2.5,-6,-6,-5,-3,-1]
line=[side(y,pod_z(y))[0]+side(y,pod_z(y))[1]*q for y,q in zip(ys,sink)]
# 0.15 mm of air between pod and body
from gen import lst
rings=lst([64,76,88,98,108,118,128,138,148],False)
m,mn=side(POD_MIC,pod_z(POD_MIC)); mx=pod_dir(POD_MIC); fp,fn=side(POD_FRONT,pod_z(POD_FRONT)); rp,rn=side(POD_REAR,pod_z(POD_REAR))
tilt=np.radians(30); px=mx*np.cos(tilt)-mn*np.sin(tilt); pz=mn*np.cos(tilt)+mx*np.sin(tilt); p0=m+mx*11.3+mn*3.4
W['earpod']=HEAD%'Ear pod'+PR%(IV,3,20)+f'''
  // why: a long teardrop with its round end forward, so air and furniture slide past
  pod = sculpt([limb([{", ".join(v(q) for q in line)}], d: [{", ".join(f"{q} mm" for q in dia)}])], blend: 6 mm, detail: 0.6 mm)
  // why: the foot has the body's own curve, so there is no step at the edge
  let body_rings = {rings}
  foot = cut(sew: [body_rings])
  // The USB microphone, 22 x 19 x 7 mm, lies flat in here
  frame mic_place = place(origin: {v(m)}, z: {d(mn)}, x: {d(mx)})
  sketch mic_plan on mic_place {{ s = rect(23 mm, 20 mm, corner: 1 mm) }}
  mic = cut(mic_plan, depth: 20.2 mm, from: -8.2 mm)
  // Room for the socket of the extension lead, which dives into the body behind the microphone
  frame lead = place(origin: {v(p0)}, z: {d(pz)}, x: {d(px)})
  sketch lead_plan on lead {{ s = rect(37.4 mm, 16 mm, center: [17 mm, 0], corner: 2 mm) }}
  lead_room = cut(lead_plan, depth: 30 mm, from: -4.4 mm)
  // Swept slots let the sound in, like the gills behind the wheels
  sketch slot_plan on mic_place {{ s = slot(from: [-7.5 mm, -5 mm], to: [-3.5 mm, 5 mm], width: 1.8 mm) + slot(from: [-2 mm, -5 mm], to: [2 mm, 5 mm], width: 1.8 mm) + slot(from: [3.5 mm, -5 mm], to: [7.5 mm, 5 mm], width: 1.8 mm) }}
  sound = cut(slot_plan, depth: 25 mm, from: -25 mm)
  // rough: insert diameter
  frame front_in = place(origin: {v(fp)}, z: {d(-fn)})
  frame rear_in = place(origin: {v(rp)}, z: {d(-rn)})
  front_insert = hole(front_in, at: [0, 0], d: 4 mm, depth: 5.5 mm)
  rear_insert = hole(rear_in, at: [0, 0], d: 4 mm, depth: 5.5 mm)
'''+O
W['mic']=HEAD%'USB microphone'+'''  material "ABS"
  color "#26272a"
  mass 12 g
  bought
  designation "Mini USB microphone, 22 x 19 x 7 mm, and a short USB extension lead"
'''+f'''  frame flat = place(origin: {v(m)}, z: {d(mn)}, x: {d(mx)})
  sketch body_plan on flat {{ s = rect(22.2 mm, 18.9 mm, corner: 2 mm) }}
  body = extrude(body_plan, 7 mm, from: 0.8 mm)
  // rough: a common size for the socket of an extension lead, none is chosen yet
  frame lead = place(origin: {v(p0)}, z: {d(pz)}, x: {d(px)})
  sketch socket_plan on lead {{ s = rect(36 mm, 15 mm, center: [17 mm, 0], corner: 2 mm) }}
  socket = extrude(socket_plan, 7.6 mm, from: -3.8 mm)
'''+O
# ducktail spoiler: one rounded wedge for each slice across the body
def wedge(x):
    b,n=back(x,WING_Z); q=max(0,1-(abs(x)/43)**3)
    root=b[1:]+np.array([-12,-8]); lip=b[1:]+np.array([-4+20*q,-3+11*q])
    ax=lip-root; L=np.hypot(*ax); ax/=L; up=np.array([-ax[1],ax[0]])
    r0,r1=10.0,2.6; k=np.arcsin((r0-r1)/L)
    a1=np.linspace(-np.pi/2+k,np.pi/2-k,13); a0=np.linspace(np.pi/2-k,3*np.pi/2+k,21)
    pt=[lip+r1*(np.cos(a)*ax+np.sin(a)*up) for a in a1]
    s0=pt[-1]; e0=root+r0*(np.cos(a0[0])*ax+np.sin(a0[0])*up)
    pt+=[s0+(e0-s0)*t for t in (.25,.5,.75)]+[root+r0*(np.cos(a)*ax+np.sin(a)*up) for a in a0]
    s0=pt[-1]; pt+=[s0+(pt[0]-s0)*t for t in (.25,.5,.75)]+[pt[0]]
    return [np.array([x,*q]) for q in pt]
wings=','.join('\n  ['+', '.join(v(q) for q in wedge(x))+']' for x in np.linspace(-43,43,23))
wp,wn=back(WING_SCREW,WING_Z)
W['spoiler']=HEAD%'Ducktail spoiler'+PR%(IV,3,20)+f'''
  // why: a short lip that lets the air leave the crown cleanly, and shades the warm air vents below it
  let slices = [{wings}
  ]
  wing = sew([slices])
  let body_rings = {rings}
  foot = cut(sew: [body_rings])
  // rough: insert diameter
  frame seat = place(origin: {v(wp)}, z: {d(-wn)})
  insert = hole(seat, at: [0, 0], d: 4 mm, depth: 5.5 mm)
  insert_left = mirror(insert, across: yz)
'''+O
if VARIANT=='hornless': del W['horn'],W['tail']
else: del W['earpod'],W['spoiler'],W['mic']
W['adapter']=HEAD%'Wheel adapter'+PR%(IV,5,60)+'''
  // rough: servo horn and LEGO rim are not measured yet
  param axle = 4.7 mm in 4.5..5 mm "LEGO cross axle width"
  // Axis along X, inner face at x = 0, against the servo's round horn
  sketch disc_plan on yz { d = circle(d: 26 mm) }
  disc = extrude(disc_plan, 5 mm)
  // why: this boss reaches almost to the rim's spokes, so the pegs are short and a jammed wheel can't snap them easily
  // rough: how deep the spokes sit in the rim
  boss = extrude(disc_plan, 9 mm, from: 5 mm)
  // A printed LEGO cross axle, only to center the wheel
  sketch cross_plan on yz(13 mm) { x = rect(axle, 1.75 mm) + rect(1.75 mm, axle) }
  cross = extrude(cross_plan, 15 mm)
  horn_screws = hole(boss.end, at: ring(center: [0, 0], d: 14 mm, count: 3, start: 105 deg), d: 3.3 mm, counterbore_d: 6 mm, counterbore_depth: 11 mm)
  // why: three pegs in the rim's own holes carry the turning force, so the cross axle doesn't
  sketch peg_plan on yz(13 mm) { p = repeat(circle(d: 4.7 mm), at: ring(center: [0, 0], d: 18.4 mm, count: 3, start: 45 deg)) }
  pegs = extrude(peg_plan, 7 mm)
  frame hub = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
  peg_foot = fillet(edges(boss.end, pegs, concave), 0.6 mm)
  frame print_bed = place(disc.start, at: [0, 0])
'''+O
W['wheel']=HEAD%'LEGO wheel rim'+'''  material "ABS"
  color "#a9adb0"
  mass 14 g
  bought
  designation "LEGO rim 44772, 56 x 34 mm"
  // rough: spokes and hub are drawn from the listing, not measured
  sketch half on xy { r = polygon([[0, 24 mm], [34 mm, 24 mm], [34 mm, 28 mm], [30 mm, 28 mm], [28 mm, 26.5 mm], [6 mm, 26.5 mm], [4 mm, 28 mm], [0, 28 mm]]) + polygon([[10 mm, 3 mm], [26 mm, 3 mm], [26 mm, 7 mm], [16 mm, 9 mm], [18 mm, 24.5 mm], [12 mm, 24.5 mm], [10 mm, 13 mm]]) }
  rim = revolve(half, axis: x)
  sketch holes_plan on yz { h = spin(circle(d: 4.9 mm, center: [6.5 mm, 6.5 mm]), count: 3) + spin(slot(from: [16 mm, 4 mm], to: [19 mm, 4 mm], width: 7 mm), count: 6) }
  holes = cut(holes_plan)
  frame hub = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
'''+O
W['tyre']=HEAD%'LEGO tyre'+'''  material "Rubber" (density: 1100 kg/m3)
  color "#26272a"
  mass 37 g
  bought
  designation "LEGO tyre 56907, 81.6 x 36 mm"
  sketch half on xy { r = polygon([[1 mm, 28 mm], [33 mm, 28 mm], [35 mm, 32 mm], [34 mm, 38.5 mm], [29 mm, 40.8 mm], [5 mm, 40.8 mm], [0, 38.5 mm], [-1 mm, 32 mm]], corner: 1.5 mm) }
  tyre = revolve(half, axis: x)
  sketch lugs on xy { g = rect(3 mm, 6 mm, center: [17 mm, 41 mm]) }
  mid_groove = cut(lugs, axis: x)
  sketch tread on yz(8 mm) { t = spin(rect(3 mm, 5 mm, center: [0, 41 mm]), count: 24) }
  tread_right = cut(tread, depth: 12 mm)
  sketch tread2 on yz(35 mm) { t = turn(spin(rect(3 mm, 5 mm, center: [0, 41 mm]), count: 24), 7.5 deg) }
  tread_left = cut(tread2, depth: 11 mm)
  frame hub = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
'''+O
W['servo']=HEAD%'Drive servo'+'''  material "Nylon"  (density: 1150 kg/m3)
  color "#2c2d31"
  mass 55 g
  bought
  designation "MG996R servo, 360 degree continuous"
  // Measured with a printed caliper, +-0.3 mm: 39.9 x 20.6 mm, 54.2 mm over the ears. The length stays at the published 40.7 mm, to be on the safe side
  sketch body_plan on yz(1.5 mm) { b = rect(40.7 mm, 20.6 mm, center: [-28.15 mm, 40.8 mm], corner: 1 mm) }
  body = extrude(body_plan, 37 mm)
  sketch flange_plan on yz(28.1 mm) { f = rect(54.5 mm, 20.6 mm, center: [-28.15 mm, 40.8 mm], corner: 1 mm) - repeat(circle(d: 4.4 mm), at: grid(center: [-28.15 mm, 40.8 mm], count: [2, 2], step: [49.5 mm, 10 mm])) }
  flange = extrude(flange_plan, 2.5 mm)
  // rough: where the wire leaves the case
  sketch wire_plan on yz(4 mm) { w = rect(4.5 mm, 7 mm, center: [-6.05 mm, 40.8 mm]) }
  wire_exit = extrude(wire_plan, 6 mm)
  sketch boss_plan on yz(38.5 mm) { b = circle(d: 13 mm, center: [-18 mm, 40.8 mm]) }
  boss = extrude(boss_plan, 1.8 mm)
  sketch horn_plan on yz(41 mm) { b = circle(d: 21 mm, center: [-18 mm, 40.8 mm]) + circle(d: 9 mm, center: [-18 mm, 40.8 mm]) }
  shaft = extrude(horn_plan, 6 mm, from: 0.5 mm)
  color shaft "#d8d8d4"
  frame hub = place(origin: [48.2 mm, -18 mm, 40.8 mm], z: [1, 0, 0], x: [0, 1, 0])
'''.replace('extrude(boss_plan, 1.8 mm)','extrude(boss_plan, 4 mm)').replace('6 mm, from: 0.5 mm)','7 mm, from: 0.2 mm)')+O
W['battery']=HEAD%'Battery module'+'''  material "FR4" (density: 1850 kg/m3)
  color "#1b1c20"
  mass 205 g
  bought
  designation "Waveshare UPS Module 3S with 3 Samsung 30Q cells"
  // The board is 60 x 93 mm. The holes and the holder's outline are read from photos
  // Measured: 23.9 mm from the board's underside to the top of the empty holder
  sketch board_plan on xy(61.7 mm) { b = rect(60 mm, 93 mm, center: [0, -10.5 mm], corner: 3 mm) - repeat(circle(d: 3 mm), at: grid(center: [0, -10.5 mm], count: [2, 2], step: [46 mm, 86 mm])) }
  board = extrude(board_plan, 1.6 mm)
  sketch holder_plan on board.top { h = rect(60 mm, 77 mm, center: [0, -11 mm]) }
  holder = extrude(holder_plan, 9 mm)
  // The end walls of the holder are its highest places
  sketch ends_plan on board.top { e = rect(60 mm, 3 mm, center: [0, -48 mm]) + rect(60 mm, 3 mm, center: [0, 26 mm]) }
  ends = extrude(ends_plan, 22.3 mm)
  // rough: read from photos
  sketch header_plan on board.top { p = rect(10.2 mm, 5.1 mm, center: [-12 mm, -53.5 mm]) }
  header = extrude(header_plan, 9 mm)
  sketch cells_plan on xz(43.5 mm) { c = circle(d: 18.4 mm, center: [0, 74.7 mm]) + circle(d: 18.4 mm, center: [19.5 mm, 74.7 mm]) + circle(d: 18.4 mm, center: [-19.5 mm, 74.7 mm]) }
  cells = extrude(cells_plan, 65 mm, down: true)
  // The tallest part under the board, marked 1R5
  sketch coil_plan on xy(61.7 mm) { c = rect(7 mm, 7 mm, center: [17 mm, 2.5 mm]) }
  coil = extrude(coil_plan, 3 mm, down: true)
  // Sockets, from left to right: charging input, module switch, battery voltage, 5 V
  sketch sockets_plan on board.top { s = repeat(rect(7.5 mm, 5.8 mm), at: [[-14 mm, 32.5 mm], [-4.7 mm, 32.5 mm], [4.7 mm, 32.5 mm], [14 mm, 32.5 mm]]) }
  sockets = extrude(sockets_plan, 7 mm)
  color cells "#4fa36a"
  color holder "#26272a"
  color ends "#26272a"
  color header "#26272a"
  color sockets "#efeee8"
'''+O
W['pi']=HEAD%'Raspberry Pi 3B'+'''  material "FR4" (density: 1850 kg/m3)
  color "#2f7d46"
  mass 45 g
  bought
  designation "Raspberry Pi 3B V1.2"
  let cx = 36 mm
  let cy = 0.5 mm
  sketch board_plan on xy(95 mm) { b = rect(56 mm, 85 mm, center: [cx, cy], corner: 3 mm) - repeat(circle(d: 2.7 mm), at: [[cx - 24.5 mm, cy - 39 mm], [cx + 24.5 mm, cy - 39 mm], [cx - 24.5 mm, cy + 19 mm], [cx + 24.5 mm, cy + 19 mm]]) }
  board = extrude(board_plan, 1.4 mm)
  sketch usb_plan on board.top { a = rect(13.2 mm, 17.5 mm, center: [cx - 19 mm, cy + 35.8 mm]) + rect(13.2 mm, 17.5 mm, center: [cx - 1 mm, cy + 35.8 mm]) }
  usb = extrude(usb_plan, 16 mm)
  sketch eth_plan on board.top { a = rect(16 mm, 21.3 mm, center: [cx + 17.75 mm, cy + 33.8 mm]) }
  eth = extrude(eth_plan, 13.5 mm)
  sketch pins_plan on board.top { a = rect(5 mm, 51 mm, center: [cx - 24.5 mm, cy - 10 mm]) }
  pins = extrude(pins_plan, 8.5 mm)
  sketch chip_plan on board.top { a = rect(14 mm, 14 mm, center: [cx - 2 mm, cy - 17 mm]) }
  chip = extrude(chip_plan, 1.2 mm)
  color usb "#c9ccd0"
  color eth "#c9ccd0"
  color pins "#26272a"
  color chip "#26272a"
'''+O
W['breadboard']=HEAD%'ESP32 on breadboard'+'''  material "ABS"
  color "#eceae4"
  mass 55 g
  bought
  designation "ESP32-DevKitC and 30-row breadboard, both owned"
  // rough: common sizes, not measured
  sketch plan on xy(95 mm) { b = rect(55 mm, 82 mm, center: [-35.5 mm, -1 mm], corner: 1 mm) }
  board = extrude(plan, 9 mm)
  sketch esp_plan on board.top { e = rect(28 mm, 52 mm, center: [-35.5 mm, -8 mm]) }
  esp = extrude(esp_plan, 4 mm)
  color esp "#26272a"
  sketch can_plan on esp.top { e = rect(16 mm, 18 mm, center: [-35.5 mm, -20 mm]) }
  can = extrude(can_plan, 3 mm)
  color can "#c9ccd0"
'''+O
W['lidar']=HEAD%'RPLIDAR C1'+'''  material "ABS"
  color "#2b2c30"
  mass 110 g
  bought
  designation "SLAMTEC RPLIDAR C1"
  sketch base_plan on xy(138 mm) { b = rect(55.6 mm, 55.6 mm, center: [0, 2 mm], corner: 6 mm) }
  base = extrude(base_plan, 23.1 mm)
  base_edge = fillet(edges(base.top, base.sides), 1.5 mm)
  sketch head_plan on base.top { c = circle(d: 51 mm, center: [0, 2 mm]) }
  head = extrude(head_plan, 18.2 mm)
  head_edge = fillet(edges(head.top, head.sides), 2 mm)
  screws = hole(base.bottom, at: grid(center: [0, -2 mm], count: [2, 2], step: [43 mm, 43 mm]), d: 2.1 mm, depth: 4 mm)
'''+O
W['battery_base']=HEAD%'Battery cover and frames'+'''  material "PMMA"
  color "#1b1c20"
  bought
  designation "Solid cover and two frames that come with the battery module"
  // why: they close off the bare contacts under the module, so that nothing loose can touch them
  // why: two frames, because the board rocked on one
  // Measured 8.2 to 8.7 mm together with the board. rough: the outline of the frames' opening is read from photos
  sketch cover_plan on xy(55 mm) { c = rect(60 mm, 93 mm, center: [0, -10.5 mm], corner: 3 mm) - repeat(circle(d: 3.4 mm), at: grid(center: [0, -10.5 mm], count: [2, 2], step: [46 mm, 86 mm])) }
  cover = extrude(cover_plan, 2.3 mm)
  sketch frame_plan on cover.top { f = rect(60 mm, 93 mm, center: [0, -10.5 mm], corner: 3 mm) - rect(52 mm, 71 mm, center: [0, -10.5 mm], corner: 3 mm) - repeat(circle(d: 3.4 mm), at: grid(center: [0, -10.5 mm], count: [2, 2], step: [46 mm, 86 mm])) }
  ring = extrude(frame_plan, 4.4 mm)
'''+O
W['speaker']=HEAD%'USB speaker'+'''  material "ABS"
  color "#33343a"
  mass 74 g
  bought
  designation "Mini USB stereo speaker, about 84 x 43 x 36 mm"
  // why: it stands on its long edge, because its sound holes are on the large flat face and must look at the grille in the back
  // Measured 43 mm high. rough: 84 mm long is the shop's size, and 36 mm deep is read from a photo
  sketch plan on xz(-57 mm) { s = rect(84 mm, 43 mm, center: [0, 76.5 mm], corner: 21 mm) }
  box = extrude(plan, 36 mm, down: true)
  back = fillet(edges(box.start), 12 mm)
'''+O
W['display']=HEAD%'2.4 inch display'+'''  material "FR4" (density: 1850 kg/m3)
  color "#17181c"
  mass 25 g
  bought
  designation "2.4 inch SPI touch display, owned"
  // Measured: 76.8 x 42.7 mm, 6.3 mm thick, 9.2 mm with the card slot. The rest follows the drawing of the MSP2402
  // rough: the picture's place on the board (4.85 mm off the middle), the slot's outline and the length of the plugs
  frame back = place(origin: [0, -77.27 mm, 102.58 mm], z: [0, -0.8575, 0.5145], x: [1, 0, 0])
  sketch glass_plan on back { g = rect(60.3 mm, 42.7 mm, center: [2.9 mm, -3.5 mm]) }
  glass = extrude(glass_plan, 4.7 mm, down: true)
  sketch board_plan on back { b = rect(77.2 mm, 42.7 mm, center: [4.85 mm, -3.5 mm]) }
  board = extrude(board_plan, 1.6 mm, from: -6.3 mm)
  sketch holes_plan on back { h = circle(d: 3.2 mm, center: [36.52 mm, 14.86 mm]) + circle(d: 3.2 mm, center: [36.52 mm, -21.86 mm]) + circle(d: 3.2 mm, center: [-30.74 mm, 14.86 mm]) + circle(d: 3.2 mm, center: [-30.74 mm, -21.86 mm]) }
  screw_holes = cut(holes_plan, depth: 30 mm, both: true)
  sketch slot_plan on back { s = rect(28 mm, 28 mm, center: [-10 mm, -3.5 mm]) }
  card_slot = extrude(slot_plan, 2.9 mm, from: -9.2 mm)
  // The black plugs, 17 mm, and 8 mm for the wires to bend
  sketch plugs_plan on back { p = rect(2.6 mm, 33 mm, center: [41.85 mm, -3.5 mm]) }
  plugs = extrude(plugs_plan, 25 mm, from: -31.3 mm)
  color board "#a43b32"
'''+O
W['eyes']=HEAD%'Eyes on the display'+'''  material "Light" (density: 1 kg/m3)
  color "#ffb52e"
  bought
  designation ""
  // The picture on the display, drawn as a thin layer. The software decides what it really shows
  frame back = place(origin: [0, -77.35 mm, 102.63 mm], z: [0, -0.8575, 0.5145], x: [1, 0, 0])
  sketch plan on back {
    lid_r = polygon([[0, 2 mm], [25 mm, 11 mm], [25 mm, 17 mm], [0, 17 mm]])
    lid_l = polygon([[0, 2 mm], [-25 mm, 11 mm], [-25 mm, 17 mm], [0, 17 mm]])
    right = move(ellipse(18 mm, 25 mm), by: [12 mm, -3.5 mm]) - lid_r - circle(d: 8.5 mm, center: [10.5 mm, -4 mm]) + circle(d: 2.6 mm, center: [12 mm, -2.5 mm])
    left = move(ellipse(18 mm, 25 mm), by: [-12 mm, -3.5 mm]) - lid_l - circle(d: 8.5 mm, center: [-10.5 mm, -4 mm]) + circle(d: 2.6 mm, center: [-9 mm, -2.5 mm])
  }
  glow = extrude(plan, 0.3 mm)
'''+O
W['camera']=HEAD%'Camera Module 3 Wide'+'''  material "FR4" (density: 1850 kg/m3)
  color "#1b1c20"
  mass 4 g
  bought
  designation "Raspberry Pi Camera Module 3 Wide"
  frame back = place(origin: [0, -77.27 mm, 102.58 mm], z: [0, -0.8575, 0.5145], x: [1, 0, 0])
  sketch board_plan on back { b = rect(25 mm, 24 mm, center: [0, 31 mm], corner: 2 mm) }
  board = extrude(board_plan, 1.1 mm, from: -6 mm)
  sketch lens_plan on back { c = rect(11 mm, 11 mm, center: [0, 29 mm], corner: 1 mm) }
  lens = extrude(lens_plan, 5 mm, from: -5 mm)
  sketch eye_plan on back { c = circle(d: 7.5 mm, center: [0, 29 mm]) }
  eye = extrude(eye_plan, 3 mm, from: -0.5 mm)
  color board "#2f7d46"
'''+O
W['sonar']=HEAD%'HC-SR04 distance sensor'+'''  material "FR4" (density: 1850 kg/m3)
  color "#c9ccd0"
  mass 9 g
  bought
  designation "HC-SR04 ultrasonic sensor, owned"
  sketch board_plan on xz(86 mm) { b = rect(45 mm, 20 mm, center: [0, 66 mm]) }
  board = extrude(board_plan, 1.6 mm)
  sketch cans_plan on board.front { c = circle(d: 16 mm, center: [13 mm, 66 mm]) + circle(d: 16 mm, center: [-13 mm, 66 mm]) }
  cans = extrude(cans_plan, 12 mm)
  color board "#2461a8"
'''+O
W['pir']=HEAD%'SR501 motion sensor'+'''  material "FR4" (density: 1850 kg/m3)
  color "#f4f2ec"
  mass 6 g
  bought
  designation "SR501 motion sensor, owned"
  sketch board_plan on xz(86 mm) { b = rect(32.5 mm, 24 mm, center: [0, 39 mm]) }
  board = extrude(board_plan, 1.6 mm)
  sketch dome_plan on yz { d = path([-87.4 mm, 39 mm], line([-87.4 mm, 50.4 mm]), line([-91 mm, 50.4 mm]), arc([-101.5 mm, 39 mm], center: [-90.7 mm, 39.3 mm], way: ccw)) }
  dome = revolve(dome_plan, axis: x, at: 39 mm)
  color board "#2f7d46"
'''.replace('arc([-101.5 mm, 39 mm], center: [-90.7 mm, 39.3 mm], way: ccw)','arc([-101.5 mm, 39 mm], through: [-98.5 mm, 47.2 mm])')+O
W['drop']=HEAD%'VL53L0X drop sensor'+'''  material "FR4" (density: 1850 kg/m3)
  color "#5b3a86"
  mass 2 g
  bought
  designation "VL53L0X distance sensor, GY-530 board"
  frame under = place(origin: [41 mm, -75.75 mm, 42.1 mm], z: [0, -0.5, -0.86603], x: [1, 0, 0])
  sketch board_plan on under { b = rect(25 mm, 10.7 mm) }
  board = extrude(board_plan, 1.6 mm)
  sketch chip_plan on under { b = rect(4.4 mm, 2.4 mm) }
  chip = extrude(chip_plan, 1.2 mm, from: 1.5 mm)
  color chip "#1b1c20"
'''+O
W['fork']=HEAD%'Caster plate and fork'+'''  material "1018 steel"
  color "#b9bcbf"
  mass 40 g
  bought
  designation "Swivel caster, 1-1/2 in rubber wheel"
  // rough: plate from the listing, 38 x 44 mm. Height listed as 1-7/8 or 2 in, drawn as 2 in
  sketch plate_plan on xy(49 mm) { p = rect(38 mm, 44.5 mm, center: [0, 70 mm], corner: 3 mm) - repeat(circle(d: 4.8 mm), at: grid(center: [0, 70 mm], count: [2, 2], step: [25 mm, 32 mm])) }
  plate = extrude(plate_plan, 2 mm)
  frame swivel = place(origin: [0, 70 mm, 49 mm], z: [0, 0, 1], x: [1, 0, 0])
'''+O
W['yoke']=HEAD%'Caster yoke'+'''  material "1018 steel"
  color "#b9bcbf"
  mass 20 g
  bought
  designation ""
  sketch top_plan on xy(43 mm) { c = circle(d: 24 mm, center: [0, 0]) + rect(22 mm, 14 mm, center: [0, 4 mm], corner: 2 mm) }
  top = extrude(top_plan, 5.8 mm)
  sketch side_plan on yz(9 mm) { s = polygon([[-8 mm, 46 mm], [10 mm, 46 mm], [20 mm, 14 mm], [11 mm, 14 mm]], corner: [0, 0, 4 mm, 4 mm]) }
  side = extrude(side_plan, 2 mm)
  side_left = mirror(side, across: yz)
  frame swivel = place(origin: [0, 0, 49 mm], z: [0, 0, 1], x: [1, 0, 0])
  frame axle = place(origin: [0, 15 mm, 19 mm], z: [1, 0, 0], x: [0, 1, 0])
'''+O
W['roller']=HEAD%'Caster wheel'+'''  material "Rubber" (density: 1100 kg/m3)
  color "#26272a"
  mass 20 g
  bought
  designation ""
  sketch half on xy { r = polygon([[-8 mm, 0], [8 mm, 0], [8 mm, 18 mm], [7 mm, 19 mm], [-7 mm, 19 mm], [-8 mm, 18 mm]]) }
  roller = revolve(half, axis: x)
  frame axle = place(origin: [0, 0, 0], z: [1, 0, 0], x: [0, 1, 0])
'''+O
Q,qn=S*[-1,1,1],sn*[-1,1,1]
W['charge_socket']=HEAD%'Charging socket'+f'''  material "ABS"
  color "#26272a"
  mass 6 g
  bought
  designation "Round 5.5 x 2.1 mm socket that comes with the battery module"
  // why: the battery module charges through a round plug, not USB
  // Read from photos, +-0.5 mm: 12.5 mm long, rim 10.5 mm wide, 8.7 mm behind the rim. Thread 8 mm, 7.2 mm across its flat sides
  frame pad = place(origin: {v(Q+qn)}, z: {d(qn)})
  sketch rim_plan on pad {{ r = circle(d: 10.5 mm) - circle(d: 6.2 mm) }}
  rim = extrude(rim_plan, 3.8 mm)
  sketch tube_plan on pad {{ r = circle(d: 8 mm) - circle(d: 6.2 mm) }}
  tube = extrude(tube_plan, 7.5 mm, from: -7 mm)
  sketch back_plan on pad {{ r = circle(d: 8 mm) }}
  back = extrude(back_plan, 2.2 mm, from: -8.7 mm)
  sketch nut_plan on pad {{ r = circle(d: 12.5 mm) - circle(d: 7.9 mm) }}
  nut = extrude(nut_plan, 2.2 mm, from: -4.9 mm)
  sketch pin_plan on pad {{ r = circle(d: 2 mm) }}
  pin = extrude(pin_plan, 9 mm, from: -7 mm)
  color pin "#d8d8d4"
  color nut "#b9bcbf"
'''+O
W['contact']=HEAD%'Charging contact'+'''  material "C260 brass" (density: 8530 kg/m3)
  color "#d9ab35"
  made by shear then bend
  // why: one strip 18 mm wide and about 65 mm long. Its ends, cut to 12 mm, fold into the body, so no screw head is in the spring's way
  param thick = 0.5 mm in 0.4..0.8 mm "Brass thickness"
  sketch front_plan on xz(101.7 mm) { p = rect(18 mm, 32 mm, center: [48 mm, 55 mm], corner: 1.3 mm) }
  front = extrude(front_plan, thick)
  sketch upper_plan on xz(95 mm) { p = rect(12 mm, thick, center: [48 mm, 70.75 mm]) }
  upper = extrude(upper_plan, 7 mm)
  sketch lower_plan on xz(92.5 mm) { p = rect(12 mm, thick, center: [48 mm, 39.25 mm]) }
  lower = extrude(lower_plan, 9.5 mm)
  sketch tab_plan on xz(92.5 mm) { p = rect(12 mm, 11 mm, center: [48 mm, 44.5 mm]) - circle(d: 3.4 mm, center: [48 mm, 45 mm]) }
  tab = extrude(tab_plan, thick)
'''+O
W['terminal']=HEAD%'Contact screw and ring terminal'+'''  material "18-8 stainless"
  color "#b9bcbf"
  mass 2 g
  bought
  designation "M3 x 6 socket head screw and M3 ring terminal"
  sketch ring_plan on xz(91.7 mm) { p = circle(d: 6.5 mm, center: [48 mm, 45 mm]) + rect(4 mm, 9 mm, center: [48 mm, 50 mm]) }
  ring = extrude(ring_plan, 0.8 mm)
  sketch head_plan on xz(88.7 mm) { p = circle(d: 5.5 mm, center: [48 mm, 45 mm]) }
  head = extrude(head_plan, 3 mm)
'''+O
W['charge_fuse']=HEAD%'Charging fuse'+'''  material "ABS"
  color "#c23b32"
  mass 15 g
  bought
  designation "In-line ATO fuse holder with a 3 A fuse"
  // rough: size guessed from similar holders, to measure on arrival
  sketch plan on xy(55 mm) { p = rect(40 mm, 13 mm, center: [0, -60.5 mm], corner: 2 mm) }
  box = extrude(plan, 22 mm)
'''+O
W['charge_diode']=HEAD%'Charging diode'+'''  material "ABS"
  color "#26272a"
  mass 1 g
  bought
  designation "1N5822 Schottky diode, 3 A 40 V"
  // why: it gets warm, so it is drawn in open air, away from every printed part
  frame body_axis = place(origin: [-4.75 mm, -76 mm, 68 mm], z: [1, 0, 0])
  sketch plan on body_axis { p = circle(d: 5.3 mm) }
  body = extrude(plan, 9.5 mm)
'''+O
if not CONTACTS: del W['contact'],W['terminal'],W['charge_fuse'],W['charge_diode']
W['fan']=HEAD%'Fan for the Pi'+'''  material "ABS"
  color "#33343a"
  mass 8 g
  bought
  designation "HighPi Pro 5 V fan, 30 x 30 x 7.7 mm"
  // rough: size from the shop, not ordered yet. Hole size and spacing are not measured
  let c = [34 mm, -16.5 mm]
  sketch frame_plan on xy(113 mm) { f = rect(30 mm, 30 mm, center: c, corner: 2.5 mm) - circle(d: 28 mm, center: c) - repeat(circle(d: 3 mm), at: grid(center: c, count: [2, 2], step: [24 mm, 24 mm])) }
  frame_ring = extrude(frame_plan, 7.7 mm)
  sketch spider_plan on xy(113 mm) { s = circle(d: 14 mm, center: c) + rect(29 mm, 2 mm, center: c) + rect(2 mm, 29 mm, center: c) }
  spider = extrude(spider_plan, 1.2 mm)
  sketch hub_plan on xy(114 mm) { s = circle(d: 14 mm, center: c) }
  hub = extrude(hub_plan, 6.2 mm)
  sketch blade_plan on xy(115 mm) { b = move(spin(rect(12 mm, 3 mm, center: [7.5 mm, 0]), count: 7), by: c) }
  blades = extrude(blade_plan, 4.5 mm)
'''+O
W['fan_bracket']=HEAD%'Fan bracket'+PR%(PLUM,4,30)+'''
  // why: slots let it move 5 mm down or 3 mm up, because the height of the heat sink is not measured yet
  let c = [34 mm, -16.5 mm]
  // The fan lies on this plate and blows down through it
  sketch plate_plan on xy(110 mm) { p = rect(34 mm, 34 mm, center: c, corner: 3 mm) - circle(d: 27.5 mm, center: c) }
  plate = extrude(plate_plan, 3 mm)
  // rough: takes holes 24 to 25 mm apart, for M3 screws
  sketch holes_plan on plate.top { h = slot(from: [45.9 mm, -4.6 mm], to: [46.6 mm, -3.9 mm], width: 3.3 mm) + slot(from: [22.1 mm, -4.6 mm], to: [21.4 mm, -3.9 mm], width: 3.3 mm) + slot(from: [45.9 mm, -28.4 mm], to: [46.6 mm, -29.1 mm], width: 3.3 mm) + slot(from: [22.1 mm, -28.4 mm], to: [21.4 mm, -29.1 mm], width: 3.3 mm) }
  fan_holes = cut(holes_plan, depth: 3 mm)
  // This tab is screwed to the lidar mast
  sketch tab_plan on xz(1 mm) { t = rect(14 mm, 20.7 mm, center: [22 mm, 120.35 mm], corner: [0, 0, 2 mm, 2 mm]) - slot(from: [18.5 mm, 119 mm], to: [18.5 mm, 127 mm], width: 3.4 mm) - slot(from: [25.5 mm, 119 mm], to: [25.5 mm, 127 mm], width: 3.4 mm) }
  tab = extrude(tab_plan, 3 mm, down: true)
  sketch foot_plan on xy(110 mm) { f = rect(17 mm, 5 mm, center: [25.5 mm, -0.5 mm]) + rect(14 mm, 3 mm, center: [22 mm, 0.5 mm]) }
  foot = extrude(foot_plan, 3 mm)
  frame print_bed = place(origin: [34 mm, -16.5 mm, 110 mm], z: [0, 0, -1], x: [1, 0, 0])
'''+O
W['stop_switch']=HEAD%'Servo stop button'+f'''  material "304 stainless"
  color "#f0b429"
  mass 20 g
  bought
  designation "16 mm latching push button, 12 V, 3 A or more, for the servo power"
  // rough: drawn from a common 16 mm button, none is chosen yet
  frame pad = place(origin: {v(S+sn)}, z: {d(sn)})
  sketch rim_plan on pad {{ n = circle(d: 19 mm) }}
  rim = extrude(rim_plan, 2 mm)
  rim_edge = fillet(edges(rim.end), 0.8 mm)
  sketch cap_plan on pad {{ c = circle(d: 13 mm) }}
  cap = extrude(cap_plan, 3 mm)
  cap_edge = fillet(edges(cap.end), 0.8 mm)
  sketch case_plan on pad {{ c = circle(d: 15.8 mm) }}
  case = extrude(case_plan, 25 mm, from: -24.5 mm)
'''+O
U,uq=M*[-1,1,1],un*[-1,1,1]
W['module_switch']=HEAD%'Battery module button'+f'''  material "304 stainless"
  color "#b9bcbf"
  mass 12 g
  bought
  designation "12 mm push button that comes with the battery module"
  // The thread measured about 12.4 mm. It is 22.1 mm long in all, about 20 mm of it behind the rim
  frame pad = place(origin: {v(U+uq)}, z: {d(uq)})
  sketch rim_plan on pad {{ n = circle(d: 14.5 mm) }}
  rim = extrude(rim_plan, 2 mm)
  rim_edge = fillet(edges(rim.end), 0.8 mm)
  sketch cap_plan on pad {{ c = circle(d: 9.5 mm) }}
  cap = extrude(cap_plan, 2.8 mm)
  sketch case_plan on pad {{ c = circle(d: 12.3 mm) }}
  case = extrude(case_plan, 20.5 mm, from: -20 mm)
'''+O
A='''partdown 3
assembly "Rusty" {
  use chassis = part("chassis.part")
'''
simple=['tray','mast','fan_bracket','fan','battery','battery_base','pi','breadboard','speaker','face','display','eyes','camera','sonar','pir','lidar','shell','stop_switch','module_switch','charge_socket']+(['charge_fuse','charge_diode','contact_r','contact_l','terminal_r','terminal_l'] if CONTACTS else [])+(['ear_r','ear_l','mic','spoiler'] if VARIANT=='hornless' else ['horn_r','horn_l','tail'])
A+='  // Everything is drawn where it sits, so most parts share one origin\n'
for s in simple:
    fn={'horn_r':'part("horn.part")','horn_l':'part("horn.part", mirror: yz)','contact_r':'part("contact.part")','contact_l':'part("contact.part", mirror: yz)','terminal_r':'part("terminal.part")','terminal_l':'part("terminal.part", mirror: yz)','ear_r':'part("earpod.part")','ear_l':'part("earpod.part", mirror: yz)'}.get(s,f'part("{s}.part")')
    A+=f'  use {s} = {fn}\n  joint {s}_on = fixed(chassis.o, {s}.o, same_way: true)\n'
for s,m in (('r',''),('l',', mirror: yz')):
    lim=''
    A+=f'''  use servo_{s} = part("servo.part"{m})
  joint servo_{s}_on = fixed(chassis.o, servo_{s}.o, same_way: true)
  use drop_{s} = part("drop.part"{m})
  joint drop_{s}_on = fixed(chassis.o, drop_{s}.o, same_way: true)
  use adapter_{s} = part("adapter.part"{m})
  joint drive_{s} = revolute(servo_{s}.hub, adapter_{s}.hub, same_way: true)
  use rim_{s} = part("wheel.part"{m})
  frame hub_gap_{s} = place(origin: [0, 0, 0], z: [0, 0, 1])
  joint rim_{s}_on = fixed(adapter_{s}.seat, rim_{s}.hub, same_way: true)
  use tyre_{s} = part("tyre.part"{m})
  joint tyre_{s}_on = fixed(rim_{s}.hub, tyre_{s}.hub, same_way: true)
'''.replace(f'  frame hub_gap_{s} = place(origin: [0, 0, 0], z: [0, 0, 1])\n','')
A+='''  use fork = part("fork.part")
  joint fork_on = fixed(chassis.o, fork.o, same_way: true)
  use yoke = part("yoke.part")
  joint swivel = revolute(fork.swivel, yoke.swivel, same_way: true)
  use roller = part("roller.part")
  joint roll = revolute(yoke.axle, roller.axle, same_way: true)
}
'''
W['adapter']=W['adapter'].replace('  frame print_bed','  // The rim starts 4 mm out from the horn\n  frame seat = place(origin: [5 mm, 0, 0], z: [1, 0, 0], x: [0, 1, 0])\n  frame print_bed')
# rim web starts at x=10 of the rim -> pegs/cross reach it
W['adapter']=W['adapter'].replace('cross = extrude(cross_plan, 15 mm)','cross = extrude(cross_plan, 16 mm)').replace('pegs = extrude(peg_plan, 7 mm)','pegs = extrude(peg_plan, 8 mm)')
for k,s in W.items(): open(P+k+'.part.txt','w').write(s)
open(P+'main.asm.txt','w').write(A)

"""Rusty's weight, balance and tipping limits. Run: python3 balance.py
mm and grams. y runs front (minus) to back (plus), z is height above the floor.
Places come from the body models (drawn for 81.6 mm wheels), lowered for the 72 mm ones."""
import math, random
G = 9.81
WHEEL = 72.0
LOWER = (81.6 - WHEEL) / 2
AXLE_NOW, AXLE_NEW = -18.0, -38.3     # new: both servos turned round in the same mount
TRACK = 66.0                          # middle of a tyre from Rusty's middle, guess +-6
CASTER_Y, TRAIL = 70.0, 8.0           # trail: 24 mm turning circle minus half the wheel
V = 0.19                              # top speed from the servo's datasheet; 0.25 = pessimistic

# name, grams, x, y, z in the model, source (M model, D datasheet or listing, G guess), possible error
PARTS = [
 ("Battery module with 3 cells", 205, 0, -10, 72, "D cells 48 g each, board guessed", .15),
 ("Battery frames and cover", 25, 0, -10, 58, "M", .3),
 ("Lidar", 110, 0, 1, 158, "D", .05),
 ("Servo right", 55, 25, -28, 41, "D", .1), ("Servo left", 55, -25, -28, 41, "D", .1),
 ("Speaker", 74, 0, 75, 74, "G", .3),
 ("Outer shell", 202, 0, 5.5, 94.6, "M", .15),
 ("Deck", 72, 0, -4, 49.5, "M", .15),
 ("Tray", 54, -2, -10, 85.5, "M", .15),
 ("Lidar mast", 21, 2, -7, 128, "M", .15),
 ("Face frame", 17, 0, -80, 85, "M", .15),
 ("Horns", 22, 0, -39, 136, "M", .15), ("Tail", 6, 0, 104, 129, "M", .15),
 ("Raspberry Pi", 45, 36, 0, 100, "D", .1),
 ("Soldered board with ESP32", 45, -35, 0, 102, "G", .35),
 ("Display", 25, 4, -76, 95, "G", .3),
 ("Camera", 4, 0, -58, 126, "D", .2),
 ("Distance and motion sensor", 15, 0, -93, 55, "G", .3),
 ("Drop sensors", 4, 0, -76, 41, "G", .5),
 ("Fan and its bracket", 11, 34, -16, 118, "D", .3),
 ("Stop button", 20, 45, 69, 113, "G", .4),
 ("Module button and charging socket", 18, -47, 58, 125, "G", .4),
 ("Microphone and its cable", 25, 45, -10, 115, "G", .5),
 ("Regulator, fuse, small sensors", 35, 0, 15, 75, "G", .5),
 ("Cables", 70, 0, -5, 88, "G", .5),
 ("Screws, nuts, inserts", 45, 0, -8, 62, "G", .4),
 ("Caster", 80, 0, 71, 30, "G", .4),
]
WHEELS = [("Two wheels with tyres and adapters", 110, 0, None, 40.8, "G", .4)]

def cg(axle, f=None):
    m = my = mz = mx = 0
    for i, (n, g, x, y, z, s, e) in enumerate(PARTS + WHEELS):
        y = axle if y is None else y
        if n.startswith("Servo") and axle == AXLE_NEW: pass   # same slot, so the same place
        g *= 1 if f is None else f[i]
        m += g; mx += g*x; my += g*y; mz += g*(z - LOWER)
    return m, mx/m, my/m, mz/m

def side_lever(axle, y, cy):
    """Shortest distance from the balance point to the line wheel contact - caster contact."""
    # line from (TRACK, axle) to (0, cy)
    dx, dy = -TRACK, cy - axle
    return abs(dx*(axle - y) - (TRACK - 0)*dy) / math.hypot(dx, dy)

def limits(axle, y, h, slope=0.0):
    t = math.radians(math.degrees(math.atan(slope)))
    d = y - axle
    return dict(
      fwd=(d*math.cos(t) - h*math.sin(t))/h,          # g, braking while driving forward down the slope
      back=((CASTER_Y - TRAIL - y)*math.cos(t) - h*math.sin(t))/h,   # g, braking while backing down
      side=side_lever(axle, y, CASTER_Y - TRAIL)/h)

def nod(axle, y, h, v, ramp, slope=0.0, k=62.0, mu=0.9, nose=(-93.0, 23.0)):
    """Full forward to full reverse in `ramp` seconds. Biggest nose-down angle in degrees.
    The body turns about the axle. Returns 99 if the nose reaches the floor."""
    d, r = (y - axle)/1e3, WHEEL/2e3
    ha = h/1e3 - r
    J = (k/1e3)**2 + d*d + ha*ha
    s = math.atan(slope); lim = mu*G
    th = w = t = top = 0.0; dt = 1e-4; a = min(2*v/ramp, lim); T = 2*v/a
    touch = math.radians(90)
    px, pz = (axle - nose[0])/1e3, r - nose[1]/1e3
    for i in range(1, 900):
        q = i/900*1.2
        if px*math.sin(q) + pz*math.cos(q) >= r: touch = q; break
    while t < T + 1.5:
        A = a if t < T else 0.0
        q = th + s
        M = A*(ha*math.cos(th) + d*math.sin(th) + r) + G*math.sin(s)*r - G*(d*math.cos(q) - ha*math.sin(q))
        if th <= 0 and M <= 0: th = w = 0.0
        else:
            w += M/J*dt; th = max(0.0, th + w*dt)
            if th == 0: w = 0
        top = max(top, th)
        if th > touch: return 99.0
        t += dt
    return math.degrees(top)

if __name__ == "__main__":
    for name, axle in (("NOW", AXLE_NOW), ("WHEELS 20 mm FORWARD", AXLE_NEW)):
        m, x, y, h = cg(axle)
        print(f"\n== {name}: {m:.0f} g, balance point x {x:.1f}, y {y:.1f} ({y-axle:.1f} behind the axle), height {h:.1f}")
        print(f"load on caster {(y-axle)/(CASTER_Y+TRAIL-axle):.0%} driving forward")
        for sl in (0, .05):
            L = limits(axle, y, h, sl); print(f"slope {sl:.0%}: tips at", {k: f"{a:.2f} g" for k, a in L.items()})
        side = limits(axle, y, h)["side"]*G
        for R in (.066, .1, .2, .3):
            vt = math.sqrt(side*R); vr = V*R/(R + TRACK/1e3)
            print(f"  turn radius {R*100:.0f} cm: tips at {vt:.2f} m/s = {m/1e3*vt:.2f} kg m/s; servos reach {vr:.2f} m/s = {m/1e3*vr:.2f}; {(vt/vr)**2:.0f} x the side force left")
        for v in (.19, .25):
            for sl in (0, .05):
                print(f"  v {v} slope {sl:.0%} full reverse, nose-down angle by ramp:", {rp: round(nod(axle, y, h, v, rp, sl), 1) for rp in (.02, .05, .1, .2, .3, .4, .5)},
                      "ramp for no lift: %.2f s" % (2*v/(limits(axle, y, h, sl)["fwd"]*G)))
        random.seed(1); R = []
        for _ in range(20000):
            f = [max(.2, random.gauss(1, e/2)) for *_, e in PARTS + WHEELS]
            mm, _, yy, hh = cg(axle, f); R.append(((yy-axle)/hh, mm, yy-axle, hh))
        for i, n in enumerate(("g", "mass", "behind", "height")):
            c = sorted(r[i] for r in R); print("  95 % range", n, round(c[500], 2), round(c[19500], 2))
    m, x, y, h = cg(AXLE_NOW)
    print("\nEffect on the braking limit if a part is 30 % heavier (g):")
    base = (y - AXLE_NOW)/h; o = []
    for i, p in enumerate(PARTS + WHEELS):
        f = [1.0]*(len(PARTS)+1); f[i] = 1 + p[6]
        _, _, yy, hh = cg(AXLE_NOW, f); o.append((abs((yy-AXLE_NOW)/hh-base), p[0], p[6]))
    for a in sorted(o, reverse=True)[:7]: print("  %.3f %s (+%d %%)" % (a[0], a[1], a[2]*100))

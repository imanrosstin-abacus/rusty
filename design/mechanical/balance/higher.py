"""The balance with the deck and servos lifted for the 3:1 gears. Run: python3 higher.py"""
import balance as b
b.AXLE_NEW = -38.0; b.TRACK = 68.5; V = 0.6
def case(deck):
    P = []
    for n, g, x, y, z, s, e in b.PARTS:
        if n.startswith("Servo"): y, z = (2.2, 36.5) if deck == 47 else (-1.9, 51.5)
        elif n == "Caster": z = 30 - b.LOWER
        else: z += deck - 51
        P.append((n, g + (19 if n == "Deck" and deck == 62 else 0), x, y, z + b.LOWER, s, e))
    P += [("Gears, axles, bearings", 65, 0, -28, (36.5 if deck == 47 else 44) + b.LOWER, "M", .2)]
    b.PARTS, keep = P, b.PARTS
    b.WHEELS = [("Two wheels", 80, 0, None, 36.5 + b.LOWER, "G", .4)]
    m, x, y, h = b.cg(b.AXLE_NEW); b.PARTS = keep
    print(f"deck {deck}: {m:.0f} g, height {h:.0f}, {y-b.AXLE_NEW:.0f} behind the axle, caster {(y-b.AXLE_NEW)/(b.CASTER_Y+b.TRAIL-b.AXLE_NEW):.0%}")
    for sl in (0, .05):
        L = b.limits(b.AXLE_NEW, y, h, sl)
        print(f"  slope {sl:.0%}:", {k: round(v, 2) for k, v in L.items()}, "full reverse without lifting: %.2f s" % (2*V/(L["fwd"]*b.G)), "| plain stop: %.2f s" % (V/(L["fwd"]*b.G)))
    print("  tips sideways at %.2f m/s in a turn of 20 cm" % ((b.limits(b.AXLE_NEW, y, h)["side"]*b.G*.2)**.5))
case(47); case(62)

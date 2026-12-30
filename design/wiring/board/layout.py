"""Rusty's soldered board: the layout, its check and its picture.

python3 layout.py            checks the layout and prints the wire table
python3 layout.py layout.svg   also writes the picture

Holes are (column, row), seen from above, counted from the top left with the ESP32's USB port at the bottom.
"""
import re, sys
from pathlib import Path

P = 2.54                      # mm between holes
W, H, COLS, ROWS = 50, 70, 18, 24
MX, MY = (W - (COLS - 1) * P) / 2, (H - (ROWS - 1) * P) / 2
LEFT = "3V3 EN VP VN 34 35 32 33 25 26 27 14 12 GND 13 D2 D3 CMD 5V".split()
RIGHT = "GND 23 22 TX RX 21 GND 19 18 5 17 16 4 0 2 15 D1 D0 CLK".split()
CL, CR = 5, 15                # 11 holes from row to row, both included = 25.4 mm

pads = {}                     # hole -> net of the part's leg
def pad(h, net):
    assert h not in pads, f"hole {h} used twice"
    assert 1 <= h[0] <= COLS and 1 <= h[1] <= ROWS, h
    pads[h] = net
for i, n in enumerate(LEFT): pad((CL, i + 1), n)
for i, n in enumerate(RIGHT): pad((CR, i + 1), n)
# the sockets have 20 holes, the ESP32 has 19 pins
pad((CL, 20), "unused L"); pad((CR, 20), "unused R")

# name: (first hole, direction, nets pin 1 to n, kind, printed names)
PLUGS = {
 "Light":              ((2, 2),  "v", ["3V3", "GND", "34"], "now", ["3V3", "GND", "signal"]),
 "Drop sensor, right": ((2, 6),  "v", ["3V3", "GND", "33", "32"], "later", ["3V3", "GND", "SCL", "SDA"]),
 "Motors":             ((2, 11), "v", ["GND", "GND", "SENSE5V", None, "25", "26"], "5v", ["GND", "GND", "5 V in", "empty", "left", "right"]),
 "Movement (SR501)":   ((2, 18), "v", ["GND", "5V", "35", None, None], "5v", ["GND", "5 V", "signal", "empty", "empty"]),
 "Drop sensor, left":  ((17, 2), "v", ["3V3", "GND", "22", "21"], "later", ["3V3", "GND", "SCL", "SDA"]),
 "Motion sensor":      ((17, 7), "v", ["3V3", "GND", "22", "21"], "later", ["3V3", "GND", "SCL", "SDA"]),
 "Distance (HC-SR04)": ((17, 12), "v", ["GND", "5V", None, "19", "ECHO5V"], "5vlater", ["GND", "5 V", "empty", "trig", "echo"]),
 "Temperature (DHT11)":((17, 18), "v", ["3V3", "GND", "4"], "now", ["3V3", "GND", "signal"]),
 "Tilt":               ((4, 24), "h", ["3V3", "GND", "14"], "now", ["3V3", "GND", "signal"]),
 "Touch":              ((14, 24), "h", ["3V3", "GND", "27"], "later", ["3V3", "GND", "signal"]),
}
def holes(p):
    (c, r), d, nets = p[:3]
    return [(c, r + i) if d == "v" else (c + i, r) for i in range(len(nets))]
for name, p in PLUGS.items():
    for i, (h, n) in enumerate(zip(holes(p), p[2])): pad(h, n or f"empty {name} {i+1}")

# three 1k resistors each: signal - R - middle - R - R - ground
RES = {}
def divider(tag, r, top, mid):
    legs = [((7, r), top, (11, r), mid), ((11, r+1), mid, (7, r+1), tag+"x"), ((7, r+2), tag+"x", (11, r+2), "GND")]
    for i, (a, na, b, nb) in enumerate(legs):
        pad(a, na); pad(b, nb); RES[f"{tag}{i+1}"] = (a, b)
divider("S", 6, "SENSE5V", "23")    # motor switch
divider("E", 13, "ECHO5V", "18")    # HC-SR04 echo

# bare wire rails on the underside, on holes without a part
RAILS = {"GND, left": ("GND", 3, 2, 22), "3.3 V, left": ("3V3", 4, 1, 20), "GND, right": ("GND", 16, 1, 22), "3.3 V, right": ("3V3", 18, 2, 20)}
for n, c, a, b in RAILS.values():
    for r in range(a, b + 1): pad((c, r), n)

# wires on the underside: from, to, colour, what
WIRES = []
def w(a, b, col, what): WIRES.append((a, b, col, what))
E = {(n, s): (c, i + 1) for s, c, l in (("L", CL, LEFT), ("R", CR, RIGHT)) for i, n in enumerate(l) if n != "GND"}
q = {n: holes(p) for n, p in PLUGS.items()}
w((5, 1), (4, 1), "red", "3.3 V to the left rail")
w((5, 14), (3, 14), "black", "ground to the left rail")
w((15, 1), (16, 1), "black", "ground to the right rail")
w((3, 22), (16, 22), "black", "joins the two ground rails")
w((4, 20), (18, 20), "red", "joins the two 3.3 V rails")
for name, p in PLUGS.items():
    for i, n in enumerate(p[2]):
        h = q[name][i]; left = h[0] < 9
        if n == "3V3":
            w(h, (4, min(h[1], 20)) if left else (18, min(h[1], 20)), "red", f"{name}: 3.3 V")
        if n == "GND":
            w(h, (3, min(h[1], 22)) if left else (16, min(h[1], 22)), "black", f"{name}: ground")
w(E["34", "L"], q["Light"][2], "yellow", "Light: signal")
w(E["33", "L"], q["Drop sensor, right"][2], "blue", "Drop sensor, right: SCL")
w(E["32", "L"], q["Drop sensor, right"][3], "green", "Drop sensor, right: SDA")
w(E["25", "L"], q["Motors"][4], "yellow", "Left motor: signal")
w(E["26", "L"], q["Motors"][5], "yellow", "Right motor: signal")
w(E["35", "L"], q["Movement (SR501)"][2], "yellow", "Movement: signal")
w(E["5V", "L"], q["Movement (SR501)"][1], "orange", "Movement: 5 V")
w(E["5V", "L"], q["Distance (HC-SR04)"][1], "orange", "Distance: 5 V")
w(E["22", "R"], q["Drop sensor, left"][2], "blue", "Drop sensor, left: SCL")
w(E["21", "R"], q["Drop sensor, left"][3], "green", "Drop sensor, left: SDA")
w(q["Drop sensor, left"][2], q["Motion sensor"][2], "blue", "Motion sensor: SCL")
w(q["Drop sensor, left"][3], q["Motion sensor"][3], "green", "Motion sensor: SDA")
w(E["19", "R"], q["Distance (HC-SR04)"][3], "yellow", "Distance: trigger")
w(E["4", "R"], q["Temperature (DHT11)"][2], "yellow", "Temperature: signal")
w(E["14", "L"], q["Tilt"][2], "yellow", "Tilt: signal")
w(E["27", "L"], q["Touch"][2], "yellow", "Touch: signal")
w(q["Motors"][2], (7, 6), "orange", "Motor switch: 5 V to the first resistor")
w((11, 6), (11, 7), "bare", "Motor switch: joins resistors 1 and 2")
w((7, 7), (7, 8), "bare", "Motor switch: joins resistors 2 and 3")
w((11, 6), E["23", "R"], "yellow", "Motor switch: 3.3 V to pin 23")
w((11, 8), (16, 8), "black", "Motor switch: ground")
w(q["Distance (HC-SR04)"][4], (7, 13), "orange", "Echo: 5 V to the first resistor")
w((11, 13), (11, 14), "bare", "Echo: joins resistors 1 and 2")
w((7, 14), (7, 15), "bare", "Echo: joins resistors 2 and 3")
w((11, 13), E["18", "R"], "yellow", "Echo: 3.3 V to pin 18")
w((11, 15), (16, 15), "black", "Echo: ground")

# --- check: follow the metal and compare it with what should be connected
def check():
    par = {h: h for h in pads}
    def f(x):
        while par[x] != x: x = par[x]
        return x
    for a, b, *_ in WIRES: par[f(a)] = f(b)
    for n, c, a, b in RAILS.values():
        for r in range(a, b): par[f((c, r))] = f((c, r + 1))
    group = {}
    for h, n in pads.items(): group.setdefault(f(h), set()).add(n)
    for g in group.values(): assert len(g) == 1, f"short: {g}"
    esp_gnd = {(5, 14), (15, 1), (15, 7)}
    names = {}
    for h, n in pads.items():
        if h in esp_gnd - {(5, 14), (15, 1)}: continue   # third GND pin stays unused, the ESP32 joins it
        names.setdefault(n, set()).add(f(h))
    for n, g in names.items(): assert len(g) == 1, f"not joined: {n}"
    # pins from phase-1-sense.md and the firmware
    root = Path(__file__).resolve().parents[3]
    src = (root / "engineering/dev/esp32/src/main.cpp").read_text()
    fw = {k: v for k, v in re.findall(r"(\w+)_PIN = (\d+)", src)}
    want = {"DHT": "Temperature (DHT11)", "LIGHT": "Light", "TILT": "Tilt", "MOTION": "Movement (SR501)", "LEFT_SERVO": "Motors", "RIGHT_SERVO": "Motors"}
    for k, plug in want.items(): assert fw[k] in PLUGS[plug][2], (k, fw[k], plug)
    # plug bodies: JST XH is 2.5 x pins + 2.4 mm long; 2.35 mm to one side of the pins, 3.4 to the other. Worst case both ways
    box = {}
    for n, p in PLUGS.items():
        hs = holes(p); c = sum(h[0] for h in hs) / len(hs); r = sum(h[1] for h in hs) / len(hs)
        L = (2.5 * len(hs) + 2.4) / 2; x, y = MX + (c - 1) * P, MY + (r - 1) * P
        inner = 2.35 if p[1] == "v" and c < 9 else 3.4
        if p[1] == "v": box[n] = (x - 3.4, y - L, x + inner, y + L)
        else: box[n] = (x - L, y - 3.4, x + L, y + 3.4)
    ex = MX + (10 - 1) * P
    box["ESP32"] = (ex - 13.97, MY - 1.27, ex + 13.97, MY + 18 * P + 1.27)
    for i, (x, y) in enumerate(SCREWS): box[f"screw {i}"] = (x - 1.9, y - 1.9, x + 1.9, y + 1.9)
    ks = list(box)
    for i, a in enumerate(ks):
        A = box[a]; assert A[0] >= -.2 and A[1] >= -.2 and A[2] <= W + .2 and A[3] <= H + .2, ("off the board", a, A)
        for b in ks[i+1:]:
            B = box[b]
            assert A[2] <= B[0] or B[2] <= A[0] or A[3] <= B[1] or B[3] <= A[1], ("overlap", a, b)
    return box
SCREWS = [(1.8, 2), (48.2, 2), (1.8, 68), (48.2, 68)]
if __name__ == "__main__":
    box = check()
    print("Layout is consistent:", len(pads), "holes,", len(WIRES), "wires\n")
    print("| # | From | To | Colour | What |\n| --- | --- | --- | --- | --- |")
    L = "ABCDEFGHIJKLMNOPQR"
    for i, (a, b, c, t) in enumerate(WIRES, 1): print(f"| {i} | {L[a[0]-1]}{a[1]} | {L[b[0]-1]}{b[1]} | {c} | {t} |")

    # --- picture
    if len(sys.argv) > 1:
        S = 13; X0, Y0 = 470, 150
        X = lambda c: X0 + (MX + (c - 1) * P) * S
        Y = lambda r: Y0 + (MY + (r - 1) * P) * S
        o = []; a = o.append
        def t(x, y, s, size=17, anchor="start", fill="#26323a", weight=400):
            a(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" fill="{fill}" font-weight="{weight}">{s}</text>')
        KIND = {"now": ("#2c7a4b", "3.3 V, connect now"), "later": ("#8a949b", "3.3 V, for later: leave empty"), "5v": ("#c9541a", "Contains 5 V, 5 pins wide"), "5vlater": ("#c9541a", "")}
        NET = {"3V3": "#c62828", "GND": "#222", "5V": "#ef6c00", "SENSE5V": "#ef6c00", "ECHO5V": "#ef6c00"}
        a(f'<rect x="{X0}" y="{Y0}" width="{W*S}" height="{H*S}" rx="14" fill="#dfeadf" stroke="#5c7a62" stroke-width="2"/>')
        for r in range(1, ROWS + 1):
            for c in range(1, COLS + 1): a(f'<circle cx="{X(c):.1f}" cy="{Y(r):.1f}" r="4" fill="#fff" stroke="#a9bfae"/>')
        for x, y in SCREWS: a(f'<circle cx="{X0+x*S}" cy="{Y0+y*S}" r="13" fill="#fff" stroke="#333" stroke-width="2"/>')
        x1, y1, x2, y2 = box["ESP32"]
        for c in (CL, CR): a(f'<rect x="{X(c)-16}" y="{Y(1)-17}" width="32" height="{Y(20)-Y(1)+34}" fill="#333" rx="3"/>')
        a(f'<rect x="{X0+x1*S}" y="{Y0+y1*S}" width="{(x2-x1)*S}" height="{(y2-y1)*S}" rx="6" fill="#2a3138" fill-opacity=".93"/>')
        for i in range(19):
            for c, n, an, dx in ((CL, LEFT[i], "start", 14), (CR, RIGHT[i], "end", -14)):
                used = n in "3V3 GND 34 35 32 33 25 26 27 14 5V 23 22 21 19 18 4".split() and not (c == CR and i == 6)
                a(f'<circle cx="{X(c)}" cy="{Y(i+1)}" r="6" fill="{NET.get(n, "#f2c230") if used else "#69737b"}" stroke="#fff" stroke-width="1.3"/>')
                t(X(c) + dx, Y(i + 1) + 5, n, 14, an, "#fff" if used else "#8d979e", 600 if used else 400)
        cx = X(10); a(f'<rect x="{cx-110}" y="{Y(1)-5}" width="220" height="200" rx="4" fill="#b9bfc3"/>')
        t(cx, Y(4), "ESP32", 26, "middle", weight=700)
        t(cx, Y(4) + 24, "plugs into two", 16, "middle"); t(cx, Y(4) + 44, "20-hole sockets", 16, "middle")
        a(f'<rect x="{cx-110}" y="{Y(9)+12}" width="220" height="112" rx="6" fill="none" stroke="#d8c06a" stroke-width="2" stroke-dasharray="7 5"/>')
        for k, s in enumerate(["Six 1 kΩ resistors lie", "under the ESP32. They turn", "5 V signals into 3.3 V"]): t(cx, Y(9) + 48 + k * 24, s, 16, "middle", "#f3e3a4")
        a(f'<rect x="{cx-50}" y="{Y(18)-6}" width="100" height="{Y0+y2*S-Y(18)+12}" fill="#c9ced2" stroke="#777"/>')
        a(f'<rect x="{cx-71}" y="{Y0+y2*S+6}" width="142" height="{20*S}" rx="10" fill="#4a5259" fill-opacity=".9"/>')
        t(cx, Y0 + y2 * S + 60, "USB plug", 17, "middle", "#fff", 600); t(cx, Y0 + y2 * S + 82, "to the Pi", 17, "middle", "#fff")
        for n, p in PLUGS.items():
            col = KIND[p[3]][0]; b = box[n]; hs = holes(p); c0 = hs[0]; vert = p[1] == "v"
            later = p[3] in ("later", "5vlater")
            if vert: bx, by, bw, bh = X(c0[0]) - 37, Y0 + b[1] * S, 74, (b[3] - b[1]) * S
            else: bx, by, bw, bh = X0 + b[0] * S, Y(24) - 37, (b[2] - b[0]) * S, 74
            a(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bw:.1f}" height="{bh:.1f}" rx="5" fill="#fff" fill-opacity=".9" stroke="{col}" stroke-width="4" {"stroke-dasharray=\"9 6\"" if later else ""}/>')
            for h, net, pn in zip(hs, p[2], p[4]):
                a(f'<circle cx="{X(h[0])}" cy="{Y(h[1])}" r="8" fill="{NET.get(net, "#f2c230") if net else "#fff"}" stroke="#333"/>')
            if vert:
                left = c0[0] < 9; lx = X0 - 30 if left else X0 + W * S + 30; an = "end" if left else "start"
                mid = (Y(hs[0][1]) + Y(hs[-1][1])) / 2
                a(f'<line x1="{lx+(6 if left else -6)}" y1="{mid}" x2="{bx if left else bx+bw}" y2="{mid}" stroke="{col}" stroke-width="2.5"/>')
            else:
                left = c0[0] < 9; lx = bx + bw / 2; an = "middle"; mid = Y0 + H * S + 42
                a(f'<line x1="{lx}" y1="{by+bh}" x2="{lx}" y2="{mid-20}" stroke="{col}" stroke-width="2.5"/>')
            t(lx, mid - 2 if vert else mid, n + (", later" if later else ""), 20, an, col if not later or "5v" in p[3] else "#66727a", 700)
            s = " · ".join(f"{x}" for x in p[4])
            if vert: t(lx, mid + 21, s, 15, an, "#55626a")
            else: t(lx, mid + 22, s, 15, an, "#55626a")
        t(40, 48, "Rusty's soldered board, seen from above", 32, weight=700)
        t(40, 80, "50 × 70 mm, 18 × 24 holes. Pins of each plug are listed from top to bottom, or left to right.", 18, fill="#55626a")
        midx = X0 + W * S / 2
        t(midx, Y0 - 22, "▲ front of Rusty", 18, "middle", "#55626a", 600)
        t(X0 - 30, Y0 + 4, "◀ side of the Pi", 18, "end", "#55626a", 600)
        # side view
        sy = Y0 + H * S + 450; sx = 130; s = 12; base = sy
        t(40, sy - 300, "From the side, to scale", 24, weight=700)
        def rc(x, z, ww, h, fill, st="#444"): a(f'<rect x="{sx+x*s}" y="{base-(z+h)*s}" width="{ww*s}" height="{h*s}" fill="{fill}" stroke="{st}"/>')
        rc(-4, -3, 84, 3, "#d9cfe0", "#8b7a96"); t(sx + 38 * s, base + 24, "printed tray", 16, "middle")
        rc(1, 0, 2.5, 3, "#8b7a96"); rc(66.7, 0, 2.5, 3, "#8b7a96")
        rc(0, 3, 70, 1.6, "#a9c9ae"); rc(4.6, 4.6, 50.8, 8.5, "#333"); rc(4.5, 13.1, 48.3, 2.5, "#111"); rc(4.5, 15.6, 48.3, 1.6, "#2a3138")
        rc(8, 17.2, 18, 3.2, "#b9bfc3"); rc(47, 17.2, 6.3, 2.7, "#c9ced2"); rc(53.4, 14.5, 20, 8, "#4a5259")
        def lab(z, x, s1): t(sx + 86 * s, base - z * s + 5, s1, 16); a(f'<line x1="{sx+x*s}" y1="{base-z*s}" x2="{sx+85*s}" y2="{base-z*s}" stroke="#7a868d" stroke-dasharray="4 4"/>')
        lab(22.5, 73.4, "22.5 mm: top of the USB plug (estimate)"); lab(16.4, 53, "ESP32 board"); lab(8.8, 55.4, "socket"); lab(3.8, 70, "the soldered board"); lab(1.5, 69.2, "3 mm of air for the solder joints")
        # legend
        TW, TH = 1640, int(sy + 50)
        ly = Y0 + H * S - 60
        for k, (c, d, s1) in enumerate([("#2c7a4b", 0, "3.3 V plug, used now"), ("#8a949b", 1, "3.3 V plug, for later"), ("#c9541a", 0, "plug with 5 V inside")]):
            a(f'<rect x="1200" y="{ly+k*30-15}" width="30" height="19" rx="3" fill="#fff" stroke="{c}" stroke-width="4" {"stroke-dasharray=\"6 4\"" if d else ""}/>'); t(1244, ly + k * 30, s1, 17)
        for k, (c, s1) in enumerate([("#c62828", "3.3 V"), ("#ef6c00", "5 V"), ("#222", "ground"), ("#f2c230", "signal")]):
            a(f'<circle cx="{1208+k*96}" cy="{ly+90}" r="8" fill="{c}" stroke="#333"/>'); t(1222 + k * 96, ly + 96, s1, 16)
        svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {TW} {TH}" width="{TW}" height="{TH}" font-family="Helvetica, Arial, sans-serif"><rect width="{TW}" height="{TH}" fill="#fff"/>' + "".join(o) + "</svg>"
        Path(sys.argv[1]).write_text(svg)

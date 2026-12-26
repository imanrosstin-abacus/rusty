#!/usr/bin/env python3
"""Numbers behind the design docs. Change an input, run it, update the docs.

Run: python3 design/calculations.py
Inputs marked ASSUMED are estimates to replace with measurements.
"""
from math import acos, log10, pi, radians, sin, sqrt, tan

G = 9.81
KGCM = 0.0980665  # Nm in one kg.cm


def head(title):
    print(f"\n== {title}")


# ---------------------------------------------------------------- mass
head("Mass (grams), from the parts up")
mass = {
    "2 MG996R continuous servos, 55 g each (listed)": 110,
    "3 cells 18650, 47 g each (ASSUMED)": 141,
    "battery module, Waveshare UPS 3S (ASSUMED)": 60,
    "Raspberry Pi 3B (42 g listed)": 45,
    "lidar, RPLIDAR C1 (listed)": 110,
    "printed chassis (ASSUMED)": 250,
    "2 LEGO wheels 81.6 mm (51 g listed)": 102,
    "caster (ASSUMED)": 30,
    "microphone, speaker, camera (ASSUMED)": 90,
    "ESP32, regulator, sensors (ASSUMED)": 60,
    "wiring and screws (ASSUMED)": 80,
}
for k, v in mass.items():
    print(f"  {v:5d}  {k}")
estimated = sum(mass.values()) / 1000
M = 1.4  # design mass in kg, estimate plus margin
print(f"  estimate {estimated:.2f} kg, design for {M:.1f} kg ({M / estimated - 1:.0%} margin)")

# ---------------------------------------------------------------- drivetrain
R = 0.0408  # wheel radius, m
ON_DRIVE = 0.7  # share of the weight on the two driven wheels, ASSUMED
MU = 0.6  # tyre grip, ASSUMED
ROLL = 0.05  # rolling resistance on carpet, ASSUMED

head("Torque needed per wheel (kg.cm)")
roll = ROLL * M * G * R / 2
slope = (M * G * sin(radians(10)) + ROLL * M * G) * R / 2
slip = MU * ON_DRIVE * M * G * R / 2
BASE, TRACK = 0.12, 0.16
skid4 = MU * M * G * BASE / (4 * TRACK) * R
for k, v in (("2 driven wheels and a caster: carpet", roll),
             ("2 driven wheels and a caster: 10 degree ramp", slope),
             ("2 driven wheels and a caster: the most the tyres can use before slipping", slip),
             ("4 driven wheels: turning on the spot", skid4)):
    print(f"  {v / KGCM:5.2f}  {k}")

head("Motor options, 2 driven wheels")
# name: no-load rpm, stall torque kg.cm
for name, rpm, stall in (("MG996R continuous, 5 V", 53, 9.4),
                         ("MG995 converted to spin, 5 V", 52, 8.5),
                         ("DM-S0306D continuous, 5 V", 77, 3.0),
                         ("FS90R micro servo, 6 V", 130, 1.5),
                         ("Pololu 4865 gearmotor, 12 V", 170, 6.4)):
    speed = rpm / 60 * 2 * pi * R * (1 - roll / KGCM / stall)
    print(f"  {name}: {speed:.2f} m/s on carpet; ramp uses {slope / KGCM / stall:.0%} of stall torque; "
          f"slipping uses {slip / KGCM / stall:.0%}")
V = 0.20  # design speed, m/s

head("Steps")
for h in (0.005, 0.007, 0.010):
    a = acos((R - h) / R)
    caster = sqrt(0.02**2 - (0.02 - h)**2) / (0.02 - h) * (1 - ON_DRIVE) * M * G
    print(f"  {h * 1000:.0f} mm: driven wheels need grip {tan(a):.2f} (we assume {MU}); "
          f"a 40 mm caster needs {caster:.1f} N of push, tyres give {MU * ON_DRIVE * M * G:.1f} N")

# ---------------------------------------------------------------- power
head("5 V current (A): typical, peak")
main = {"Raspberry Pi 3B (typical ASSUMED)": (0.7, 1.4),
        "camera (ASSUMED)": (0.2, 0.3),
        "USB microphone (ASSUMED)": (0.05, 0.1),
        "ESP32 and sensors (ASSUMED)": (0.12, 0.35),
        "lidar (typical listed, peak ASSUMED)": (0.23, 0.6),
        "speaker (ASSUMED)": (0.1, 0.6)}
servo = {"2 servos": (2 * 0.25, 2 * 1.2)}
mt, mp = (sum(v[i] for v in main.values()) for i in (0, 1))
st, sp = servo["2 servos"]
print(f"  battery module: {mt:.2f}, {mp:.2f} of 5 A")
print(f"  servos: {st:.2f}, {sp:.2f} of 3 A on their own regulator")
print(f"  everything on the battery module would peak at {mp + sp:.2f} A of 5 A")

head("Voltage drop on the Pi supply")
for amps in (1.4, 2.5):
    print(f"  at {amps} A the wiring may have {(5.0 - 4.63) / amps * 1000:.0f} mOhm before undervoltage")

head("Battery: 3 cells 18650 in series")
for mah in (2200, 2600, 3000):
    usable = 3 * 3.6 * mah / 1000 * 0.85
    parked, moving = mt * 5 / 0.9, (mt + st) * 5 / 0.9
    print(f"  {mah} mAh: {usable:.0f} Wh usable; parked ({parked:.1f} W) {usable / parked:.1f} h; "
          f"always driving ({moving:.1f} W) {usable / moving:.1f} h")

head("Charging: 3 cells of 3000 mAh, charger 12.6 V 2 A")
PACK = 11.1  # average pack voltage
FULL = 4.55  # hours x amps, fits the Samsung 30Q data sheet: 180 min at 1.5 A, 70 min at 4 A
own = mt * 5 / 0.9  # W, Rusty parked and switched on
for name, amps in (("Rusty off", 2.0), ("Rusty on, parked", 2.0 - own / PACK)):
    print(f"  {name}: {amps:.1f} A left for the cells, {FULL / amps:.1f} h from empty")
print(f"  fastest the cells allow, 4 A: {FULL / 4 * 60:.0f} min, charger {12.6 * 4:.0f} W, "
      f"{12.6 * 4 + own:.0f} W with Rusty on")
qi = 5 * 0.5 * 0.9  # W, 5 V 500 mA receiver, stepped up at 90% (ASSUMED)
print(f"  small Qi receiver: {qi:.1f} W into the battery, Rusty parked uses {own:.1f} W")
print(f"  Schottky diode, 0.45 V (ASSUMED): cells stop at {(12.6 - 0.45) / 3:.2f} V, diode heat {2 * 0.45:.1f} W")

# ---------------------------------------------------------------- sensing
head("Sensor storage")
rows = 5 * 86400 / 10
print(f"  5 values every 10 s: {rows:.0f} rows a day, about {rows * 40 / 1e6:.1f} MB a day (40 bytes a row, ASSUMED)")

head("Stopping distance (cm)")
BRAKE = 2.0  # m/s2, ASSUMED


def stop(v, delay):
    return (v * delay + v * v / (2 * BRAKE)) * 100


for v in (0.2, 0.4):
    print(f"  {v} m/s: decided on ESP32 (0.10 s) {stop(v, 0.10):.0f}; decided on Pi (0.25 s) {stop(v, 0.25):.0f}; "
          f"link lost (0.30 s) {stop(v, 0.30):.0f}")

head("Lidar: 5000 samples/s, 10 turns/s")
for d in (1, 3, 5):
    gap = 2 * pi * d / 500
    print(f"  at {d} m: {gap * 1000:.0f} mm between points, {0.12 / gap:.1f} on a leg (12 cm, ASSUMED), "
          f"{0.03 / gap:.1f} on a 3 cm chair leg")
for w in (30, 90):
    print(f"  turning at {w} deg/s smears a wall at 3 m by {3 * radians(w * 0.1) * 1000:.0f} mm")

head("Camera at 1.5 m")
for name, h, v, tilt in (("standard", 66, 41, 30), ("wide", 102, 67, 25)):
    print(f"  {name}: {2 * 1.5 * tan(radians(h / 2)):.2f} m wide, "
          f"sees {0.15 + 1.5 * tan(radians(tilt - v / 2)):.2f} to {0.15 + 1.5 * tan(radians(tilt + v / 2)):.2f} m high")

head("Come closer")
quarter = pi * TRACK / 4 / V
look = quarter + 0.5 + 0.8  # turn, settle (ASSUMED), one image
drive = (3 - 0.8) / V
print(f"  one more look: {look:.1f} s, three more: {3 * look:.1f} s")
print(f"  from 3 m to 0.8 m at {V} m/s: {drive:.0f} s, with the longest search {drive + 3 * look:.0f} s")
slowest = (20 - drive - 3 * (look - 0.8)) / 4  # four looks, one image each
print(f"  under 20 s with the longest search: at most {slowest:.1f} s per image")
print(f"  Pi 3B at 1.25 images/s: Rusty moves {V / 1.25 * 100:.0f} cm between images")

# ---------------------------------------------------------------- voice
head("Speech level at the microphone, 60 dB at 1 m")
for d in (1, 1.5, 3):
    print(f"  {d} m: {60 - 20 * log10(d):.0f} dB")

# ---------------------------------------------------------------- voice cost
head("Voice: delay from end of speech to first sound (s)")
steps = {"silence that marks the end of speech": 0.6, "speech to text": 0.5,
         "language model, first sentence": 1.0, "speech synthesis of that sentence": 0.8}
for k, v in steps.items():
    print(f"  {v:.1f}  {k} (ASSUMED)")
print(f"  {sum(steps.values()):.1f}  total")

head("Voice: cost in US$")
STT = 0.0077  # per minute, highest streaming rate reported for Deepgram Nova-3
turns, system, per_turn, reply = 10, 500, 120, 80  # tokens, ASSUMED
tokens_in = sum(system + per_turn * n for n in range(1, turns + 1))
tokens_out = turns * reply
for name, pin, pout in (("Claude Haiku 5.5", 0.10, 0.50), ("Claude Sonnet 5.6", 2, 10)):
    llm = (tokens_in * pin + tokens_out * pout) / 1e6
    print(f"  {turns}-turn conversation, {name}: {llm:.4f} + {2 * STT:.4f} for 2 minutes of speech to text"
          f" = {llm + 2 * STT:.3f} (without thinking tokens)")
print(f"  sending 16 hours of room sound a day to speech to text: {16 * 60 * STT:.2f} a day")

head("Voice commands and conversation with Groq, in US$")
WHISPER = 0.04 / 3600  # per second, whisper-large-v3-turbo, at least 10 s billed
gin, gout = 0.17, 0.36  # per million tokens, GPT-OSS 20B
command = 10 * WHISPER + (800 * gin + 50 * gout) / 1e6
print(f"  one command (800 tokens in, 50 out, ASSUMED): {command:.5f}, {1 / command:.0f} for 1 dollar")
print(f"  10-turn conversation: {turns * 10 * WHISPER + (tokens_in * gin + tokens_out * gout) / 1e6:.4f}")
print(f"  sending 16 hours of room sound a day: {16 * 3600 * WHISPER:.2f} a day")

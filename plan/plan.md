# Plan

**Status: 2026-12-24.** The order of the phases is agreed. Each phase has a [design doc](../design/README.md) with specs, calculations and options, except phase 8, whose first task writes it. Phases can be reordered, changed or dropped as the budget and priorities change.

Each phase ends with something Rusty can visibly do. Phases 0 to 5 reach the achievable goals: self-driving, conversation, awareness of its surroundings, and voice commands such as "come closer". Phase 6 holds the remaining use cases, phase 7 lets Rusty charge itself, and phase 8 improves the software around its language model.

| Phase | Rusty can... | Must buy? |
| --- | --- | --- |
| 0. Healthy Pi | run our software reliably | Yes: power supply |
| 1. Sense | tell the chat agent about its environment | Small parts only |
| 2. Talk | hold a conversation | Yes: small microphone, speaker |
| 3. Drive | be driven from your phone or by voice | Yes: servos, battery, wheels, filament |
| 4. Self-drive | move around a room without hitting things | Yes: lidar, drop sensors, motion sensor |
| 5. Be aware | tell what is around it, and come closer when asked | Yes: camera |
| 6. Remember people | recognize people it has met | No |
| 7. Charge itself | drive to its station and charge there. The cable keeps working | Small parts and a second charger |
| 8. Better harness | use its language model better: what it is told, what it remembers, what it can do | Not known yet |

Talking comes before driving. It needs only cheap parts and no chassis, so Rusty can do something fun soon. Movement commands start to work in phase 3.

**Charging:** plug the charger that comes with the battery module into Rusty. See [how to charge](../design/phase-3-drive.md#how-to-charge). Phase 7 adds a station next to this.

## What the inventory means for the plan

Based on the [inventory](../logistics/inventory.md):

- **Our MG995 servos turn only 180°.** We buy two 360° servos of the same size to drive Rusty. The MG995s can be converted as a backup.
- **There is no battery, wheels or chassis yet.**
- **There is no usable voice microphone or speaker.** The KY-037 detects sound level; it is not meant for recording speech.
- **There is no camera**, which finding and recognizing a person will need.
- **The Pi 3B is small** (1 GB of memory). Heavy work, such as speech recognition and mapping, runs on an external API or the development machine.
- **The Pi has no analog inputs.** The ESP32 does, so it should read the sensors.

The two ESP32 kits turned out to hold only the boards. We own three breadboards, but no resistors.

## Proposed split of work

- **ESP32:** reads the sensors and controls the motors. It stops the motors by itself if it loses contact with the Pi.
- **Pi:** runs [rusty-pi](../engineering/dev/rusti-pi/README.md), stores readings, makes decisions, and handles audio and camera input.
- **External APIs (Groq):** speech recognition and language model.
- **Development machine:** making the map.

## Phases

### Phase 0: Healthy Pi
[Design](../design/phase-0-healthy-pi.md)
- Replace the SD card. **Done 2026-12-24.**
- Deploy rusty-pi with the [deploy script](../engineering/deploy/deploy.md). **Done 2026-12-24.**
- Replace the power supply. **A full day passed on 2026-12-28:** 26 hours on the GeeekPi supply with everything connected, without voltage drops or SD card errors. The supply still has little to spare: before the gentler startup of 2026-12-27, the voltage dropped several times with USB devices connected. See the [test results](../engineering/qa/pi-load-tests/README.md#startups-and-usb-devices). The PiShop.ca supply replaced it on 2026-12-29 and had no drops in the first 34 minutes, also while a USB speaker and microphone were plugged in. The user dropped a second full day on it. Before the GeeekPi supply, the Pi kept warning about low voltage. A 5 V 3 A power bank with another cable was not enough either: the voltage dropped twice during startup, then stayed stable for 4 minutes. With a shorter cable it was worse: too low for almost all of the first 70 seconds.
- Keep the Pi below 80 °C in the load test. **Open.** It reached 81.1 °C with the case lid off.

**Done when:** `/health` answers from Rusty, and a day of running logs no undervoltage or file system errors.

### Phase 1: Sense
[Design](../design/phase-1-sense.md)
- Connect one ESP32 to the Pi over USB.
- Read temperature, humidity, light, tilt and movement nearby.
- Store the readings in SQLite, and give the chat agent a short summary with every message.

**Done when:** `/surroundings` gives a correct summary, and it reacts when someone picks Rusty up.

### Phase 2: Talk
[Design](../design/phase-2-talk.md)
- Prototype on the Mac with a simulated Rusty, right after phase 0.
- Listen for a wake word on the Pi. Nothing is sent to a paid API before it is heard.
- Then: speech to text, the language model and Rusty's voice, all at Groq. The Pi 3B is too slow to make the voice itself.
- Voice commands from a fixed list. rusty-pi checks each one before Rusty moves.
- Limit the length and cost of each conversation.
- A display shows Rusty's eyes, and whether it is awake. **Connected 2026-12-27.**

**Buy:** USB microphone, USB speaker. A microphone array only if the tests show we need one.

**Done when:** Rusty answers when called, holds a conversation of several turns, and uses no tokens while idle.

### Phase 3: Drive
[Design](../design/phase-3-drive.md)
- Connect two 360° MG996R servos directly to LEGO wheels, with a caster as the third point.
- Print a chassis of about 18 × 18 cm.
- Drive from a web page on your phone or the Mac: hold to drive, release to stop.
- Let the voice commands from phase 2 move Rusty.
- Add a physical switch that cuts the servos.

**Buy:** two 360° servos, battery module and cells, LEGO wheels, caster, servo regulator, filament.

**Done when:** Rusty drives a room by remote control on battery, and stops when the connection drops.

### Phase 4: Self-drive
[Design](../design/phase-4-self-drive.md)
- Avoid obstacles with the lidar all around and the HC-SR04 in front.
- Detect drops such as stairs with two laser distance sensors pointing down.
- Drive at 0.2 m/s, so that Rusty can stop within 3 cm.

**Buy:** lidar, 2 laser distance sensors, a motion sensor.

**Done when:** Rusty wanders a room for 10 minutes without help, a collision or a fall.

### Phase 5: Be aware
[Design](../design/phase-5-be-aware.md)
- Combine lidar, distance sensors, camera and room sensors into one picture of the surroundings.
- "Come closer": look around for a person, and stop 0.8 m from them.
- Then map the floor, so that Rusty knows which room it is in.
- Before buying: [test on the Pi](../missions/phase-1-sense/tasks/12-vision-test.md) with saved photos whether it is fast enough to find a person. The design says [what each result changes](../design/phase-5-be-aware.md#what-the-vision-test-decides).

**Buy:** wide camera, after the test.

**Done when:** "come closer" works from anywhere within 3 m, and Rusty can say what is around it.

### Phase 6: Remember people
[Design](../design/phase-6-remember-people.md)
- Recognize people and start conversations, with a profile and conversation log for each person.
- Link every [conversation session](../design/phase-6-remember-people.md#sessions) to the person who spoke, new or already met.
- Detect live animals (optional). The SR501 motion sensor works only while Rusty stands still.

Before storing faces or conversations, decide who has to agree to it, where the data is kept and how to delete it.

### Phase 7: Charge itself
[Design](../design/phase-7-charge-itself.md)
- **Step 1, the station:** a flat printed base on the floor. Rusty drives onto it and two metal contacts touch. The charging cable stays as a second way. It can be built any time after phase 3: you park Rusty from the `/drive` page.
- **Step 2, "go charge":** Rusty finds the station with its camera and lidar, and parks by itself, on command or when the battery is low. Needs phases 4 and 5.
- Decide where the contacts go before the chassis is printed.

**Buy:** brass strip, a small switch, a diode, two sockets, a second charger, and the printed station.

**Done when:** Rusty parks and starts charging in 9 out of 10 tries from anywhere in the room, and the station has no power when Rusty is not on it.

### Phase 8: Better harness
[Mission](../missions/phase-8-harness/mission.md)
- The harness is the software around Rusty's language model: its instructions, what is sent along with each question, its tools, and the checks of its answers.
- A first version exists since phase 2. The first task looks at what it lacks and proposes what to build.
- Who a person is, their profile and their conversations stay in [phase 6](#phase-6-remember-people).
- It needs only phase 2, so it can come earlier than its number says.

**Done when:** to be decided with the user in the first task.

## Decisions

**Made**
- 2026-12-24: talk first, then drive. This replaces the earlier choice of the same day.
- 2026-12-24: start with a cheap USB microphone and speaker. No microphone array unless tests show the need.
- 2026-12-24: no fixed budget. Pick what suits each phase and show the cost.
- 2026-12-24: buy only from Canadian sellers.
- 2026-12-24: 3D-printed chassis.
- 2026-12-24: voice audio may go to external APIs, after the wake word. We design for Groq.
- 2026-12-24: no "follow me", no patrol and no leak detection. The sensors are there to make the chat agent aware of its environment.
- 2026-12-24: small and light, about 1.1 kg, with servos driving LEGO wheels directly.
- 2026-12-24: Rusty should be aware of its surroundings and obey commands such as "come closer", so the lidar stays.
- 2026-12-24: build a voice command prototype on the Mac once the new SD card and power supply have arrived. Changed on 2026-12-25: start now, because it does not need the Pi.
- 2026-12-27: Rusty's voice is "autumn" from Groq. Piper on the Pi needed 3.6 s for a short sentence. Without internet, Rusty can only say sentences that are stored on it.
- 2026-12-26: the charging cable stays when the station comes. Rusty can charge both ways.
- 2026-12-26: the charging station uses metal contacts, not wireless coils. [The design](../design/phase-7-charge-itself.md#options) says why contacts suit Rusty better.
- 2026-12-28: print the body at home, on a Bambu Lab P1S. It replaces the printing service.

**Open, for the user**
1. **Door thresholds:** how high is the highest one? Above 5 mm, Rusty needs four driven wheels or small ramps.
2. **Faces and conversations:** the rules proposed for phase 6, before anything is stored.

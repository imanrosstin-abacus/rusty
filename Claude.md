# Rusty

Rusty is a small AI robot on wheels with a wide range of sensors. It communicates with the people around it through a speaker and a microphone.

## Goals

**Achievable goals:** self-driving, holding a conversation, being aware of its surroundings, and obeying voice commands such as "come closer".

**Use cases to try:**
- Know what is around it, and map the floor
- Sense its environment (temperature, light, touch and more), and use it in conversations
- Detect live animals (optional)
- Start conversations with people, and remember the people it meets

## How the project is organized

| Folder | What it holds |
| --- | --- |
| `./plan` | The plan, broken into phases |
| `./design` | A design doc per phase, the calculations, and folders for the [mechanical design](design/mechanical/README.md) (body, screws, cooling, charging contacts) and wiring |
| `./missions` | Missions: the work, broken into tasks that run one after another |
| `./engineering` | Software: development, deployment and QA |
| `./logistics` | Parts: what we own, what is on order, what to buy |

### Plan
The plan is split into phases so that we can pivot fast. It can change with the budget and at the user's discretion. See [plan.md](plan/plan.md).

### Design
Design follows the plan, and changes as needed to accommodate it. See the [design overview](design/README.md).

### Missions
A mission turns a phase, or any other goal, into a queue of tasks, each with its own description and test. Before planning a mission or working on a task, read the rules in [missions](missions/README.md). Planning a mission does not start its work.

### Engineering
Engineering means software engineering: developing, deploying to Rusty (the Pi), verifying the deployment, and running sanity tests on demand or automatically. How to do that is left to engineering.
- [rusty-pi](engineering/dev/rusti-pi/README.md): the server that runs on the Pi
- [ESP32 firmware](engineering/dev/esp32/README.md): reads the sensors and sends them to the Pi
- [Deployment](engineering/deploy/deploy.md)
- [QA](engineering/qa/qa.md)

### Logistics
A part moves through three lists, and the agent keeps them up to date when the user reports a change:

[wishlist](logistics/wishlist.md) → order placed → [ordered](logistics/ordered.md) → item received → [inventory](logistics/inventory.md)

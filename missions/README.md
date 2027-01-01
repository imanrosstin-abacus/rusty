# Missions

A mission is a goal with a queue of tasks, like an epic with its sub-tasks in Jira. It can be a phase of the [plan](../plan/plan.md) or anything else worth breaking down.

The plan says **what** and in which order, the [design](../design/README.md) says **how it should work**, and a mission says **which steps get us there** and how far we are. Link to the plan and design instead of copying them.

## Missions

Missions are worked on from top to bottom. This table is the only place that holds a mission's status.

| Mission | Goal | Status |
| --- | --- | --- |
| [Phase 1: Sense](phase-1-sense/mission.md) | Know the conditions around Rusty, and sum them up for a chat agent | in progress |
| [Voice prototype](voice-prototype/mission.md) | Talk to Rusty on the Mac, with answers from its real sensors | in progress |
| [Phase 2: Talk](phase-2-talk/mission.md) | Talk to Rusty itself, not to the Mac | in progress |
| [Phase 3: Drive](phase-3-drive/mission.md) | Drive Rusty from a phone, the Mac or by voice, on battery | in progress |
| [Phase 8: Better harness](phase-8-harness/mission.md) | Improve the software around Rusty's language model | planning |

## Structure

```
missions/
├── README.md               this file: the list of missions, and the rules
├── _template/              copy this to start a mission
└── <mission>/              such as phase-1-sense, named like its design doc
    ├── mission.md          description, task queue, test instructions
    └── tasks/
        ├── 01-<task>.md    one file per task
        └── 02-<task>.md
```

## Statuses

| Status | A mission | A task |
| --- | --- | --- |
| `planning` | Its tasks are being written, or wait for the user's approval | – |
| `todo` | Approved, not started | Not started |
| `in progress` | Its tasks are being worked on | Being worked on |
| `blocked` | Its current task is blocked | Can't continue; the reason is in the task's diary |
| `done` | Its mission test passed | Its test passed |
| `dropped` | We decided not to do it | We decided not to do it |

## Planning a mission

1. Read the phase in the plan, its design doc, and the [inventory](../logistics/inventory.md).
2. Copy `_template` to `missions/<mission>`, and add the mission to the table above as `planning`.
3. Fill in `mission.md`. Take the "done when" from the plan and the tests from the design doc.
4. Split the work into tasks, one file each, and queue them in `mission.md`. A good task:
   - is one technical unit with one result
   - can be tested on its own, using only the tasks before it
   - names who does it: `agent` for software, `user` for work with hands, such as wiring or buying
5. Ask the user to approve the queue, then set the mission to `todo`. Planning does not start the work.

## Running the queue

1. Take the first task in the queue that is not `done` or `dropped`. Only one task is `in progress` at a time.
2. Set it to `in progress`, along with the mission, and do what the task file says. Keep its [diary](#the-diary) from the start.
3. Run its test. Write the result in the task's diary, including failures.
4. If it passed, set the task to `done`, then commit and push it (see below), and take the next one. If it can't continue, set it to `blocked`, write why, and tell the user. Do not skip ahead unless the user says so.
5. When no task is left, run the mission test. If it passes, set the mission to `done` and update the plan.

### The diary

Every task file ends with a `Diary`. A new task starts with a blank one, which says `Nothing yet.`

- Write in it while you work, not only at the end, under the date.
- Note what was tried, what failed or surprised us, what was decided and why, and the test results.
- When the user does the task, the agent writes down what they report.
- Keep it short, and do not rewrite old entries: add a new one that corrects them.

### Push after every task

When a task is `done`, commit its changes, including the task diary and the statuses, and push them to `main` on GitHub. Use one commit per task, with the mission and task number in the message, such as `Phase 1, task 03: write the wiring guide`. The user approved this on 2026-12-24, so do not ask again.

- Check first that nothing private goes along: no secrets, and no photos that contain a location.
- If the push fails, tell the user. Never force it.

## Changing the queue

- The order of the rows in `mission.md` is the order of work. The number of a task is only its name, and never changes.
- A new task gets the next free number, wherever its row goes in the queue.
- Do not delete tasks. Set them to `dropped` and write why.

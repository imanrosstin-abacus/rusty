# Missions

A mission is a goal with a queue of tasks, like an epic with its sub-tasks in Jira. It can be a phase of the [plan](../plan/plan.md) or anything else worth breaking down.

The plan says **what** and in which order, the [design](../design/README.md) says **how it should work**, and a mission says **which steps get us there** and how far we are. Link to the plan and design instead of copying them.

## Missions

Missions are worked on from top to bottom. This table is the only place that holds a mission's status.

| Mission | Goal | Status |
| --- | --- | --- |
| [Phase 1: Sense](phase-1-sense/mission.md) | Know the conditions around Rusty, and sum them up for a chat agent | todo |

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
| `blocked` | Its current task is blocked | Can't continue; the reason is in the task's log |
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
2. Set it to `in progress`, along with the mission, and do what the task file says.
3. Run its test. Write the result in the task's log, including failures.
4. If it passed, set the task to `done` and take the next one. If it can't continue, set it to `blocked`, write why, and tell the user. Do not skip ahead unless the user says so.
5. When no task is left, run the mission test. If it passes, set the mission to `done` and update the plan.

## Changing the queue

- The order of the rows in `mission.md` is the order of work. The number of a task is only its name, and never changes.
- A new task gets the next free number, wherever its row goes in the queue.
- Do not delete tasks. Set them to `dropped` and write why.

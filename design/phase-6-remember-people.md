# Phase 6: Remember people

**Goal:** recognize people it has met, and pick up the conversation. Review this doc after phase 5.

Nothing extra to buy: it uses the camera and microphone from earlier phases.

The software around the language model, such as its instructions and tools, is [phase 8](../missions/phase-8-harness/mission.md).

## People

- Compute face data on Rusty or the development machine, not in the cloud.
- **Ask first.** Rusty stores someone only after they say yes, and "Rusty, forget me" deletes the profile, face data and conversations.
- Store numbers that describe a face, not photos. Keep conversation logs for 30 days unless you decide otherwise.
- Children and guests: off by default.
- Recognition works best from 1.5 m or more. Closer, the face of a standing person is above the picture.
- **Compromise:** it will sometimes not recognize a person. Rusty then asks for the name. It never guesses one.

## Sessions

Asked for by the user on 2026-12-28. Since phase 2, every conversation is [a session with its own number](../engineering/deploy/deploy.md#the-conversations). With the camera from phase 5, Rusty tries to link each session to a person:

| Rusty sees | The session gets |
| --- | --- |
| Someone it has met | Their name |
| Someone new | A new person, after they said yes. Without a yes it stays unknown, and no face data is kept |
| Nobody, several people, or it isn't sure | Unknown. It never guesses |

- The link is kept next to the sessions, as session number and person. So a wrong link can be corrected, and the words stay as they are.
- "Forget me" deletes all sessions of that person, with the same function that deletes one session now.
- **To decide:** how several people in one session are handled, and whether sessions from before the camera can be linked by hand.
- **To decide:** the 30 days above. Phase 2 keeps conversations until someone deletes them.

## Animals (optional)

The SR501, connected since phase 1, detects warm movement, but only while Rusty stands still, because its own movement triggers it. When it fires, Rusty takes a picture and looks for an animal.

## Tests

1. Recognize 3 people in 9 out of 10 tries, with no wrong names.
2. "Forget me" leaves nothing in the database.
3. After 10 conversations with 3 people and a stranger, no session has a wrong name.

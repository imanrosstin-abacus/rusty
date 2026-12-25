# Phase 6: Remember people

**Goal:** recognize people it has met, and pick up the conversation. Review this doc after phase 5.

Nothing extra to buy: it uses the camera and microphone from earlier phases.

## People

- Compute face data on Rusty or the development machine, not in the cloud.
- **Ask first.** Rusty stores someone only after they say yes, and "Rusty, forget me" deletes the profile, face data and conversations.
- Store numbers that describe a face, not photos. Keep conversation logs for 30 days unless you decide otherwise.
- Children and guests: off by default.
- Recognition works best from 1.5 m or more. Closer, the face of a standing person is above the picture.
- **Compromise:** it will sometimes not recognize a person. Rusty then asks for the name. It never guesses one.

## Animals (optional)

The SR501, connected since phase 1, detects warm movement, but only while Rusty stands still, because its own movement triggers it. When it fires, Rusty takes a picture and looks for an animal.

## Tests

1. Recognize 3 people in 9 out of 10 tries, with no wrong names.
2. "Forget me" leaves nothing in the database.

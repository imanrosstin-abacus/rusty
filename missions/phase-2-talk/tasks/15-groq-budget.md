# 15 Count and limit what Groq costs

**Mission:** [Phase 2: Talk](../mission.md)

## Description

Asked for by the user on 2026-12-28, who considers a paid plan: numbers for each day, and a hard limit that can be set.

## Steps

1. Count conversations, requests and dollars for each day, and keep them.
2. A limit in dollars, in requests, or both, which works without a restart.
3. A command that shows the numbers and sets the limit.

## Done when

- [ ] The numbers of a real conversation are right, and Rusty stops at the limit

## Test

1. Talk with Rusty and compare the numbers with Groq's console.
2. Set the limit to 0: Rusty wakes up, says that its budget is used up, and sends nothing.
3. Set it back: Rusty answers again.

## Diary

**2026-12-28**
- "Budget" can mean money or requests, so both can be set. The $1 a day from the first version stays as the default.
- The setting is on Rusty, in the voice program and not in rusty-pi, because only the voice program talks to Groq.
- A limit that can't be read counts as 0, so a typing error never costs money.
- Groq's own spend limit exists only on paid plans, and only for whole months. It is the second safety, not a replacement.
- Installed at 12:58. **Test 2 passes, without a voice:** with the limit at 0, nothing was sent and the count stayed. Back at $1, it goes on. Today's 96 requests from before were taken over, all counted as "think". Conversations count from now on.

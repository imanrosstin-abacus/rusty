# 06 Connect the microphone and the speaker

**Mission:** [Phase 2: Talk](../mission.md)

## Description

Both plug into the Pi's USB ports.

## Steps

1. The user plugs in the USB microphone and the USB speaker.
2. The agent checks that the Pi sees both, and sets the volume and the sensitivity.
3. The user says the wake word, and Rusty answers.

## Done when

- [ ] The user hears Rusty from its own speaker, and Rusty hears the user

## Test

1. Hold one conversation of three turns.
2. The power flags stay at `0x0`.

## Diary

**2026-12-27**
- Tried early with the user's own fifine USB microphone, and headphones in its jack. It is only for testing: the user finds it too big for Rusty to power. The ordered microphone and speaker still have to be tested.
- First conversation on Rusty: 5 wake-ups, answers 0.9 to 1.9 seconds after the end of speaking was noticed, one stop by "wait wait wait" and one by "Hey Rusty". At most 59 °C. The user: "Looks good!"
- Found and fixed: Rusty listened 9 times to sounds without words, each a request to Groq. Now it stops after 3. The user muted the microphone, and the program took that for a fault and started again. Now it waits.
- Open: the echo seemed to come before the sound, which can't be. The clock of the microphone is now followed for every frame. Check it with a real loudspeaker, since headphones give hardly any echo.
- In the evening the user replaced the fifine with wired Apple EarPods (USB-C, with an adapter). Rusty chose them by itself for hearing and speaking. Their volume control has another name, `Headset`, so Rusty left it at 61 %. Fixed, but not installed: each installation is a risk on the Amazon supply.
- The voltage also dropped twice while Rusty was idle with the fifine, at 15:11 and 16:45.

**2026-12-29**
- The ordered microphone and speaker are connected, on the PiShop supply. Rusty found both by itself. The Pi calls them `Device` and `UACDemoV10`.
- First conversation with them: "Hey Rusty" heard once with a score of 0.90, two turns, first sound 1.4 and 2.1 seconds after the end of speaking. It did not wake or interrupt itself. Power flags `0x0`, at most 57 °C.
- The microphone gave 3 USB transfer errors in its first 2 minutes, like the EarPods did. No effect noticed so far.
- The user chose 75 % for the speaker, after trying 65 %. It is in the code, but not installed yet. Until then the volume goes back to 40 % when the voice restarts.
- Still to do: a conversation of three turns, and a few steps away from the microphone.

**2026-12-31, the microphone behind printed plastic**
- The user covered the mini microphone with printed PETG as far as possible, not completely, and Rusty still understood. So it goes straight into the Pi, and the shell gets openings near it.
- The log fits that: all 18 sentences gave words. But of three wake-ups, one was close (0.42, the line is 0.40), and one sound at 0.34 didn't wake Rusty. It isn't known when the microphone was covered, so this may have another cause.
- Left: say "Hey Rusty" ten times from 2 metres once the microphone sits in the printed shell. A short extension cable is the way out if that fails.

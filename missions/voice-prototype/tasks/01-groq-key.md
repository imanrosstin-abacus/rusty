# 01 Create the Groq key

**Mission:** [Voice prototype on the Mac](../mission.md)

## Description

Groq turns speech into text and writes the answers. The key is like a password, so it never goes into the chat, the project folder or git.

## Steps

1. Sign in or sign up at [console.groq.com](https://console.groq.com). The free plan is enough: it allows at most 100 questions a day.
2. Open [API keys](https://console.groq.com/keys), create a key, name it `rusty`, and copy it. Groq may show it only once.
3. Paste this in Terminal, then paste the key and press Enter. The key stays invisible while you paste it:

   ```bash
   (umask 077; mkdir -p ~/.config/rusty; read -rs "k?Paste the key and press Enter: "; print -r -- "GROQ_API_KEY=$k" > ~/.config/rusty/env)
   ```
4. Optional: turn on zero data retention in [Data Controls](https://console.groq.com/settings/data-controls). Otherwise Groq may keep requests for up to 30 days, but only to solve problems or investigate abuse.

## Done when

- [x] The key is in `~/.config/rusty/env`, readable only by the user

## Test

1. `grep -c "^GROQ_API_KEY=gsk_" ~/.config/rusty/env` prints `1`. It does not show the key.
2. In task 03, the first request with the key works.

The agent never prints or opens this file. Only the voice program reads it.

## Diary

**2026-12-25**
- The user created the key. Test 1: pass. The file has one line in the right form, and only the user can read it. The key itself was not opened.

# Whisker Pact — starter pack (GDG Chandigarh, Dec 26, 2026)

The room scans a QR and drops one resolution each. The wall fills live by theme. "Pact the room" and
Gemini pairs strangers as 7-day buddies; matching phones turn the same colour, and people find each other.

Pre-flight (before starting the clock):
1. Railway account linked to GitHub (done). On the laptop: `gh auth status` shows you logged in; optional Railway CLI (`npm i -g @railway/cli`, `railway login`).
2. Gemini API key from https://aistudio.google.com/apikey. `cp .env.example .env`, paste the key, set HOST_KEY to any long random string.
3. Python 3.11+ and git. Projector on the laptop; your phone on the venue Wi-Fi.

Start: open this folder in Claude Code and say "Read CLAUDE.md and run /build". You give only PROJECT_ID at deploy.
Free-tier keys have per-minute limits; tagging is batched (one call every 4 s at most) and pairing is one call, so a room of 60 is fine.

Keep the repo local or private. Nothing here is meant to be public.

## Security, observability, scale
See docs/GOVERN_SCALE.md: guardrails (input, injection, response, grounding), versioned agents, JSON logs + host stats, circuit breaker, store interface, cost per room.

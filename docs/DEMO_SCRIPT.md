# Demo (2 minutes, the room does the demo)

Before: /wall?host=KEY on the projector, room reset, phone ready. Seed button ready as backup.

0:00 "Resolutions die because they're private. Let's make 40 of them public, right now."
0:10 "Scan the QR. First name and one kasam for 2027. 20 seconds." (count climbs on screen; read 2-3 cards aloud as they land in theme columns)
0:45 "Gemini is sorting these live into what you want: sleep, focus, body, people."
1:00 Tap "Pact the room". "Gemini is pairing strangers whose kasams fit: one of you has what the other needs."
1:10 "Look at your phone. You have a colour. Someone in this room has the same one. Stand up, hold it up, find them."
     (let the room move for 15 seconds)
1:30 "That's your buddy for 7 days. Your phone has the reminder. Gemini structured output on a single Railway service, no database, no login, first names only, wiped tonight."
1:50 "Whisker Pact: keep your resolution by keeping someone else's."

Backup: weak Wi-Fi -> host taps Seed 12, then Pact, show the pair view. Gemini slow -> fallback pairing still runs.
Q&A: Why not a DB? one-room, one-hour event, wiped by design. Scale? Move room state to Firestore or Redis and add replicas, same API.
Abuse? first names only, pattern filter, Gemini hides non-resolutions, host reset.

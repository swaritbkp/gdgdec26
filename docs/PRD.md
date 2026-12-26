# PRD — Whisker Pact
Tagline: "Two strangers, one pact." Light cat touch only: paw icon on pair tiles, a cat-ear badge on the pair code. No other theming.

## Problem
Resolutions are private, so they die quietly. The strongest predictor of keeping one is someone else
expecting you to. A meetup room is full of people with resolutions and no one to hold them to it.

## Moment we are building
Big screen shows a QR. 60 people scan it. In 20 seconds each, their kasam appears on the wall, sorted
live into themes. Host taps "Pact the room". Within seconds every phone turns a colour, and somewhere in
the room one other phone has the same colour. That's your buddy for 7 days. People stand up and find each other.

## Screens
### Join (phone, /)
- Room name, one line: "Drop one kasam for 2027. First name only."
- Fields: first name (1-20 chars), kasam (3-120 chars), placeholder rotates ("Run 3 mornings a week", "No phone after 11").
- Mic button (STRETCH): Web Speech API fills the kasam field.
- Submit -> "You're on the wall" + your card. Joining after the pact works: you are added to the smallest group at once and see your colour. id saved in localStorage; page polls /api/me every 2 s.
- After pact: full-screen colour (pair colour) with a huge 2-character pair code, big buddy first name, their kasam, why you match (1 line),
  shared first step (1 line), "Add 7-day check-in" (.ics, daily 9 PM local, 7 times, "Check in with <buddy>"), and the line "Swap numbers face to face now. We never store them."
- Privacy line: "First name and kasam only. Wiped after the event."

### Wall (projector, /wall)
- Left: big QR to the join URL + live count ("37 kasams").
- Only cards that Gemini tagged ok=true show text on the projector. Untagged entries show as a count ("+4 arriving"), so nothing unchecked ever flashes on the big screen.
- Right: theme columns (Body, Mind, Focus, Sleep, Food, Money, People, Craft); cards appear as they are tagged
  (new card fades in; untagged cards sit in "Just in").
- After pact: one-line room insight at the top ("This room mostly wants its sleep back"), from the same pact call, then the pair view: coloured tiles "Priya + Aman: quit late scrolling + morning runs -> phones on chargers outside bedroom by 10:30".
- Host controls only with ?host=HOST_KEY: the page saves the key to sessionStorage and strips it from the address bar at once (history.replaceState), so the projector never shows it. Buttons: Pact the room · Seed 12 demo kasams · Reset room.

## Gemini jobs
1. Tag (background, batches of up to 25 new entries, at most every 4 s): theme (enum), short_label (<= 6 words),
   gives (what this person's habit can offer someone else, e.g. "early mornings"), needs (what support helps them).
   Also ok=false for anything abusive or not a resolution; such entries are hidden from the wall.
2. Pact (one call when host taps): pairs with complementary give/need or the same theme at different stages;
   prefer cross-theme pairs that make a good story. For each pair: why (<= 14 words), shared_first_step
   (one action both do tonight, <= 14 words). Odd count -> exactly one trio.

## Guardrails
- First names only; reject email, phone, URL patterns. Hide ok=false entries. Host can reset.
- No health, money or relationship advice in why/first step beyond plain everyday steps.
- Join and wall work with Gemini down (cards show untagged; pairing falls back to deterministic matching).

## STRETCH (after Gate 4, in order)
1. Mic input on join. 2. Day-7 page /checkin?id= where both mark done and the wall shows a % (only if time).

## Out of scope
Accounts, database, emails, notifications, chat between buddies, persistence past the event.

## Demo success
Real phones in the room join, the wall fills live, Pact gives sensible pairs, people find their colour.

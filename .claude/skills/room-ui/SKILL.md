---
name: room-ui
description: Design rules for the projector wall and the phone pages. Use before writing static/*.html or app.css.
---
Wall (projector, read from 15 m away)
- Dark background #0f0f14, text #f5f5f5, min font 28 px, card label 32 px, count 96 px.
- Left 40%: QR (at least 40% of screen height, white quiet zone), join URL in text under it, live count, "+N arriving".
- Right 60%: 8 theme columns, max 6 cards each, newest on top, 300 ms fade-in. Never show text of untagged entries.
- Pair view: grid of tiles in the pair colour, paw icon, pair code, "Priya + Aman", why, first step. Room insight on top, 40 px.
- Host buttons bottom-right, small, only when a host key is in sessionStorage.
Phone
- 380 px first. One column, 18 px base, 56 px tap targets, inputs with autocomplete=off, maxlength set.
- Buddy card: the whole screen is the pair colour; pair code 120 px; buddy name 40 px; brightness hint "turn your brightness up and hold your phone up".
- Palette (white text readable): #e6194b #3cb44b #4363d8 #f58231 #911eb4 #008080 #f032e6 #9a6324 #800000 #000075 #808000 #e6beff(dark text) #aaffc3(dark text) #ffe119(dark text) #46f0f0(dark text) #fabebe(dark text).
- Poll with fetch every 2 s, send ?v=, stop polling when the tab is hidden (document.visibilityState).
- No external JS or fonts; everything inline so weak Wi-Fi still loads in one request.

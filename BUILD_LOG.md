# BUILD_LOG
- gate 1: backend + pairing + mock Gemini, 28 tests green
- gate 2: join + wall pages, local e2e (17 joins, pact 8 groups), load test 60 phones 0 errors p95 16 ms local
- gate 3: GEMINI_MODEL=auto picks newest stable flash at first call; 29 tests green
- deploy: Railway (US East, 1 replica) at https://web-production-82715f96.up.railway.app from private repo swaritbkp/gdgdec26
- fix: [hidden] overlay blocked taps (display:flex beat hidden) + regression test; bright floral cat + New Year theme
- live smoke (run in browser): reset 200, qr svg, seed 12, 3 joins, bad join 400, pact without key 401, pact 7 groups (one trio), state 15, me shows colour+buddies, reset 200
- load: local 60 phones x 30 s: 0 errors, p95 16 ms. Live from one browser: 0 errors (latency figure not meaningful: one browser caps parallel connections)
- features: sharpen kasam, 7-day plan (+ per-day .ics), daily check-in + streak (on phone only), tell my buddy + pact card PNG share, bad-day rescue; pact persists on phone after room reset. 34 tests green.
- guardrails/obs/scale: guard.py (CSP etc, rate limits, injection+abuse screen), agents.py (versioned prompts v1, response guardrails, grounding), obs.py (JSON logs, /api/stats, cost), store.py, circuit breaker; wall guardrail counter + host Stats panel; 40 tests

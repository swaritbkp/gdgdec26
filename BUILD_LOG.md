# BUILD_LOG
- gate 1: backend + pairing + mock Gemini, 28 tests green
- gate 2: join + wall pages, local e2e (17 joins, pact 8 groups), load test 60 phones 0 errors p95 16 ms local
- gate 3: GEMINI_MODEL=auto picks newest stable flash at first call; 29 tests green

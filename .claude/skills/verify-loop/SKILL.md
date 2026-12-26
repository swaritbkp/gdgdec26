---
name: verify-loop
description: The test and verify loop for every gate. Use before writing or fixing tests.
---
1. Tests run only in mock mode (scripts/verify.sh sets GEMINI_MOCK=1, HOST_KEY=test-host-key). Use httpx/TestClient; reset ROOM in a fixture before each test.
2. Write the test from TASKS.md first, watch it fail, then write the code.
3. Run `bash scripts/verify.sh` after every file change that matters. Green before commit, always.
4. Same failure 3 times: cut to the MUST minimum (CLAUDE.md), log it in BUILD_LOG.md, move on.
5. Local end-to-end at Gate 2: `uvicorn app.main:app --port 8080`, open /wall?host=test-host-key, `python scripts/seed_phones.py http://localhost:8080 8`, Pact, then `python scripts/load_test.py http://localhost:8080 30`.
6. Live at Gate 4: scripts/smoke.sh then scripts/load_test.py against the Railway URL. Both must pass before you call it done.

---
name: railway-deploy
description: How to ship this app to Railway from a private GitHub repo. Use at Gate 4.
---
1. Pre-checks: `git ls-files` must not list .env; `ruff` and tests green; railway.json present (startCommand, /healthz, numReplicas 1).
2. Repo: `gh repo create whisker-pact --private --source . --remote origin --push`, then confirm visibility PRIVATE. Never pass --public. If the repo exists, `git push origin main`.
3. Railway: the human clicks New Project -> Deploy from GitHub repo -> whisker-pact (or you run `railway up --detach` if the CLI is logged in). Ask the human to paste variables in the Raw Editor (list in docs/DEPLOY.md). Never echo key values.
4. Generate a domain; PUBLIC_URL uses ${{RAILWAY_PUBLIC_DOMAIN}} so the QR points to https.
5. Wait for Active + healthy /healthz. Then smoke.sh and load_test.py. Reset the room after.
6. If the build fails to detect Python: confirm requirements.txt at repo root and .python-version = 3.12; check the build log; Procfile and railway.json startCommand must match.

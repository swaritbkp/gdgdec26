# Deploy to Railway (exact steps)

State lives in memory, so the service must run as ONE replica (railway.json sets numReplicas 1). Keep "Serverless / App Sleeping" OFF.

## 1. Private GitHub repo (from the laptop, in the project folder)
```bash
gh auth status                                   # must show you logged in
git add -A && git commit -m "whisker pact v1" || true
gh repo create whisker-pact --private --source . --remote origin --push
gh repo view whisker-pact --json visibility -q .visibility   # must print PRIVATE
```
.env is in .gitignore: check `git ls-files | grep -c '^.env$'` prints 0 before pushing.

## 2. Railway service from that repo (dashboard, about 6 clicks)
1. railway.com -> New Project -> Deploy from GitHub repo -> pick `whisker-pact` (private repos show because GitHub is connected).
2. Service -> Variables -> Raw Editor, paste (values from your .env):
```
GEMINI_API_KEY=<from .env>
GEMINI_MODEL=<picked at Gate 0>
HOST_KEY=<from .env>
APP_NAME=Whisker Pact
ROOM_NAME=GDG Chandigarh
GEMINI_MOCK=0
PUBLIC_URL=https://${{RAILWAY_PUBLIC_DOMAIN}}
```
3. Service -> Settings -> Networking -> Generate Domain (port: leave default; the app binds $PORT).
4. Settings -> confirm Replicas = 1 and Serverless is off. Redeploy if variables were added after the first build.
5. Deployments -> wait for "Active" and a green healthcheck on /healthz.

CLI alternative (same result, if the Railway CLI is installed and logged in):
```bash
railway init -n whisker-pact          # or: railway link
railway up --detach                   # uploads this folder; .env is ignored via .gitignore
railway domain                        # prints the public domain
# set variables in the dashboard Raw Editor (keeps keys out of shell history)
```

## 3. Check
```bash
URL=https://<your-domain>.up.railway.app
scripts/smoke.sh $URL "$HOST_KEY"
python scripts/load_test.py $URL 60
echo "Wall: $URL/wall?host=$HOST_KEY   Join: $URL/"
```
Open the wall link on the projector laptop: the key disappears from the address bar once the page loads.

## After the event
Railway -> service -> Settings -> Delete service (wipes all room data; nothing is stored anywhere else).
Keep the GitHub repo private. Rotate the Gemini key if it was ever shown on screen.

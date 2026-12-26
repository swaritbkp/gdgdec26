#!/usr/bin/env bash
# usage: scripts/smoke.sh <url> <host_key>
set -euo pipefail
URL="${1:?url}"; KEY="${2:?host key}"
H="X-Host-Key: $KEY"
echo "1) healthz"; curl -fsS "$URL/healthz"; echo
echo "2) reset";   curl -fsS -X POST -H "$H" "$URL/api/reset"; echo
echo "3) qr";      curl -fsS "$URL/api/qr.svg" | head -c 60; echo
echo "4) seed + 3 joins"; curl -fsS -X POST -H "$H" "$URL/api/seed"; echo
python3 scripts/seed_phones.py "$URL" 3
echo "5) no-key pact must fail"; code=$(curl -s -o /dev/null -w '%{http_code}' -X POST "$URL/api/pact"); [ "$code" = "401" ] || [ "$code" = "403" ]; echo "got $code"
sleep 6
echo "6) pact (live)"; curl -fsS -m 40 -X POST -H "$H" "$URL/api/pact" | python3 -c 'import sys,json;d=json.load(sys.stdin);print("groups",len(d["pairs"]))'
echo "7) state";  curl -fsS "$URL/api/state" | python3 -c 'import sys,json;d=json.load(sys.stdin);assert d["count"]==15 and d["pairs"];print("count",d["count"],"ok")'
echo "8) reset";  curl -fsS -X POST -H "$H" "$URL/api/reset"; echo
echo "SMOKE OK"

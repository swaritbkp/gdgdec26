"""Simulate N phones: each joins once, then polls /api/me and /api/state every 2 s for 30 s.
Usage: python scripts/load_test.py <base_url> <n>. Passes if 0 errors and p95 latency < 400 ms."""
import json
import random
import sys
import threading
import time
import urllib.request

base, n = sys.argv[1].rstrip("/"), int(sys.argv[2])
lat, errs, lock = [], [0], threading.Lock()


def call(path, body=None):
    t = time.time()
    try:
        req = urllib.request.Request(base + path, data=json.dumps(body).encode() if body else None,
                                     headers={"Content-Type": "application/json"})
        out = json.loads(urllib.request.urlopen(req, timeout=10).read())
        with lock:
            lat.append(time.time() - t)
        return out
    except Exception:
        with lock:
            errs[0] += 1
        return None


def phone(i):
    me = call("/api/join", {"name": f"Load{i}", "kasam": random.choice(["Walk daily", "Read nightly", "Sleep by 11"])})
    pid = me["id"] if me else ""
    end = time.time() + 30
    while time.time() < end:
        call(f"/api/me?id={pid}")
        call("/api/state")
        time.sleep(2)


ts = [threading.Thread(target=phone, args=(i,)) for i in range(n)]
[t.start() for t in ts]
[t.join() for t in ts]
lat.sort()
p95 = lat[int(len(lat) * 0.95)] * 1000 if lat else 0
print(f"requests={len(lat)} errors={errs[0]} p95={p95:.0f}ms")
sys.exit(0 if errs[0] == 0 and p95 < 400 else 1)

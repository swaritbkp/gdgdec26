"""Simulate N phones joining. Usage: python scripts/seed_phones.py <base_url> <n>"""
import json
import random
import sys
import urllib.request

base, n = sys.argv[1].rstrip("/"), int(sys.argv[2])
names = ["Asha", "Bunty", "Chetan", "Diya", "Eshan", "Farah", "Gagan", "Harleen", "Ira", "Jas", "Kabir", "Lavanya"]
kasams = ["Walk 8000 steps daily", "No sugar in tea", "Journal 5 minutes at night", "Wake at 6 on weekdays",
          "Learn to swim", "Meet a friend every weekend", "Finish one online course", "Stop doomscrolling in bed"]
for i in range(n):
    body = json.dumps({"name": random.choice(names) + str(i), "kasam": random.choice(kasams)}).encode()
    req = urllib.request.Request(base + "/api/join", data=body, headers={"Content-Type": "application/json"})
    print(urllib.request.urlopen(req, timeout=10).read().decode())

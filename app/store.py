"""Room state store.

One in-memory store per process (Railway runs 1 replica, by design for a one-room event).
To scale to many instances, implement the same five functions on Redis (hash per room + INCR
version + pub/sub for change hints) or Firestore (one doc per room, entries subcollection);
main.py only touches state through ROOM, LOCK, reset_room() and bump().
"""
import asyncio

ROOM: dict = {}
LOCK = asyncio.Lock()


def reset_room() -> None:
    ROOM.clear()
    ROOM.update({"entries": {}, "groups": None, "insight": None, "version": 1,
                 "pacting": False, "late": set(), "hidden": 0})


def bump() -> None:
    ROOM["version"] += 1


reset_room()

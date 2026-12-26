"""Pair validation, deterministic fallback pairing, late joiners."""
from app.models import Group, PactResult

DEFAULT_WHY = "Your kasams pull in the same direction from different ends"
DEFAULT_STEP = "Tonight, text each other one line on how you did"


def _words(s: str) -> set[str]:
    return {w for w in (s or "").lower().replace(",", " ").split() if len(w) > 3}


def validate_pact(pact: PactResult, ids: list[str]) -> list[Group] | None:
    """Return groups if every id appears exactly once in groups of 2 (one trio allowed for odd counts)."""
    want = set(ids)
    seen: list[str] = []
    for g in pact.groups:
        seen.extend(g.ids)
    if len(seen) != len(set(seen)) or set(seen) != want:
        return None
    sizes = [len(g.ids) for g in pact.groups]
    if len(ids) < 2:
        return None
    trios = sizes.count(3)
    if any(s not in (2, 3) for s in sizes) or trios > (1 if len(ids) % 2 else 0) or (len(ids) % 2 and trios != 1):
        return None
    return pact.groups


def fallback_pairs(entries: list[dict]) -> list[Group]:
    """Greedy: best gives/needs word overlap, then cross-theme, then whatever is left. Odd count -> one trio."""
    pool = list(entries)
    groups: list[Group] = []
    while len(pool) >= 2:
        a = pool.pop(0)
        best, best_score = 0, -1
        for i, b in enumerate(pool):
            ta, tb = a.get("tag") or {}, b.get("tag") or {}
            score = len(_words(ta.get("gives", "")) & _words(tb.get("needs", "")))
            score += len(_words(tb.get("gives", "")) & _words(ta.get("needs", "")))
            if ta.get("theme") and tb.get("theme") and ta.get("theme") != tb.get("theme"):
                score += 1
            if score > best_score:
                best, best_score = i, score
        b = pool.pop(best)
        groups.append(Group(ids=[a["id"], b["id"]], why=DEFAULT_WHY, shared_first_step=DEFAULT_STEP))
    if pool and groups:
        groups[-1].ids.append(pool.pop()["id"])
    return groups


def add_late(groups: list[Group], entry_id: str) -> int:
    """Add a late joiner to the smallest group; return its index."""
    idx = min(range(len(groups)), key=lambda i: len(groups[i].ids))
    groups[idx].ids.append(entry_id)
    return idx

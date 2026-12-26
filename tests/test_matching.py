from app.matching import add_late, fallback_pairs, validate_pact
from app.models import Group, PactResult


def E(i, gives="", needs="", theme=None):
    return {"id": str(i), "tag": {"gives": gives, "needs": needs, "theme": theme}}


def test_fallback_complement():
    es = [E(1, "early mornings", "bedtime check"), E(2, "bedtime check", "early mornings"), E(3), E(4)]
    g = fallback_pairs(es)
    assert ["1", "2"] in [x.ids for x in g]


def test_validate_rejects_missing_and_dupes():
    ids = ["a", "b", "c", "d"]
    ok = PactResult(groups=[Group(ids=["a", "b"], why="", shared_first_step=""),
                            Group(ids=["c", "d"], why="", shared_first_step="")])
    assert validate_pact(ok, ids)
    bad = PactResult(groups=[Group(ids=["a", "b", "c", "d"], why="", shared_first_step="")])
    assert validate_pact(bad, ids) is None
    miss = PactResult(groups=[Group(ids=["a", "b"], why="", shared_first_step="")])
    assert validate_pact(miss, ids) is None


def test_add_late_smallest():
    gs = [Group(ids=["a", "b", "c"], why="", shared_first_step=""), Group(ids=["d", "e"], why="", shared_first_step="")]
    assert add_late(gs, "z") == 1


def test_pick_model():
    from app.gemini import pick_model
    names = ["models/gemini-2.5-flash", "models/gemini-3.0-flash", "models/gemini-3.0-flash-lite",
             "models/gemini-3.5-flash-preview-05", "models/gemini-3.0-pro", "models/gemini-3.0-flash-image"]
    assert pick_model(names) == "gemini-3.0-flash"


def test_response_guardrails():
    from app.agents import grounded, unsafe_output
    assert unsafe_output("call me at +91 98765 43210")
    assert unsafe_output("visit https://evil.example")
    assert not unsafe_output("Walk 20 minutes after lunch")
    assert grounded("Morning runs", "run 3 mornings a week")
    assert not grounded("Buy crypto now", "read more books")

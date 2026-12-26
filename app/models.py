from enum import Enum

from pydantic import BaseModel


class Theme(str, Enum):
    body = "Body"
    mind = "Mind"
    focus = "Focus"
    sleep = "Sleep"
    food = "Food"
    money = "Money"
    people = "People"
    craft = "Craft"


THEMES = [t.value for t in Theme]

PALETTE = [
    ("#e6194b", "#fff"), ("#3cb44b", "#fff"), ("#4363d8", "#fff"), ("#f58231", "#fff"),
    ("#911eb4", "#fff"), ("#008080", "#fff"), ("#f032e6", "#fff"), ("#9a6324", "#fff"),
    ("#800000", "#fff"), ("#000075", "#fff"), ("#808000", "#fff"), ("#e6beff", "#111"),
    ("#aaffc3", "#111"), ("#ffe119", "#111"), ("#46f0f0", "#111"), ("#fabebe", "#111"),
]


class JoinIn(BaseModel):
    name: str
    kasam: str


class TagItem(BaseModel):
    id: str
    ok: bool
    theme: Theme
    short_label: str
    gives: str
    needs: str


class TagBatch(BaseModel):
    items: list[TagItem]


class Group(BaseModel):
    ids: list[str]
    why: str
    shared_first_step: str


class PactResult(BaseModel):
    groups: list[Group]
    room_insight: str = ""


class Sharpen(BaseModel):
    sharper: str
    why: str


class Plan(BaseModel):
    days: list[str]
    if_then: str


class Rescue(BaseModel):
    mini: str

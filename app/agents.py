"""Agent registry: each Gemini job is a small agent with a versioned prompt, a schema and guardrails.

Mirrors the Agent Development Kit (ADK) shape (agent = instruction + output schema + tools/callbacks);
moving each entry to an ADK LlmAgent with an after_model callback for the response guardrail is the next step.
"""
import re
from dataclasses import dataclass

from app import config
from app.guard import CONTACT, screen


@dataclass(frozen=True)
class Agent:
    name: str
    prompt_file: str
    purpose: str


AGENTS = {
    "tagger": Agent("tagger", "tag_system.md", "Sort kasams into themes, flag off-topic or abusive entries"),
    "matchmaker": Agent("matchmaker", "pact_system.md", "Pair people whose gives fit others' needs, plus a room insight"),
    "coach": Agent("coach", "coach_system.md", "Sharpen a kasam, write a 7-day plan, give a 2-minute rescue"),
}


def describe() -> list[dict]:
    return [{"name": a.name, "prompt": f"{config.PROMPT_VERSION}/{a.prompt_file}", "purpose": a.purpose} for a in AGENTS.values()]


_WORD = re.compile(r"[a-zA-Z\u0900-\u097F]{4,}")


def unsafe_output(text: str) -> bool:
    """Response guardrail: model text must not carry contact details, links, injection or abuse."""
    return bool(CONTACT.search(text or "") or screen(text or ""))


def grounded(label: str, source: str) -> bool:
    """Grounding check: a label must reuse at least one real word of the person's own kasam."""
    src = {w.lower()[:5] for w in _WORD.findall(source)}
    if not src:
        return True
    return any(w.lower()[:5] in src for w in _WORD.findall(label))

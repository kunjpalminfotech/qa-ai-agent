"""Story-to-use-case generator.

Converts a user story into a structured use case with derived actors,
realistic basic/alternate flows, and success criteria instead of generic
boilerplate.
"""

from __future__ import annotations

import re
from typing import List

# Fallback titles used when a story's own phrasing is too short to form a step.
_FALLBACK_STEP_TITLES = [
    ("User initiates the flow", "The user triggers the primary action from the entry point."),
    ("System validates the request", "The system checks inputs, permissions, and business rules."),
    ("System completes the flow", "The system executes the action and confirms the outcome."),
]

# Known personas used as a fallback when no leading-actor clause is present.
_KNOWN_ACTORS = (
    "user", "customer", "client", "admin", "administrator", "manager",
    "seller", "buyer", "vendor", "agent", "support", "member",
)

# Verbs that signal a leading actor clause, e.g. "User requests ...".
_ACTOR_VERBS = (
    "requests", "creates", "enters", "submits", "clicks", "pays", "adds",
    "views", "logs", "uploads", "selects", "confirms", "receives", "sees",
    "opens", "completes", "cancels", "updates", "edits", "deletes",
    "downloads", "sends", "shares", "searches", "filters", "sorts",
    "approves", "generates", "processes", "can", "should",
)

_SKIP_ACTORS = ("system", "notifies")


def _strip_dangling(text: str) -> str:
    text = (text or "").strip()
    text = re.sub(r"\s+", " ", text)
    return text.rstrip(";.,|")


def _split_criteria_for_usecase(criteria: str) -> List[str]:
    """Split acceptance criteria into individual steps, accepting the delimiter styles already used in this app."""
    if not criteria:
        return []
    cleaned = re.sub(r"[\n;|]+", ";", criteria)
    cleaned = re.sub(r"\s[-*]\s+", ";", cleaned)
    parts = [p.strip(" -\t") for p in cleaned.split(";")]
    return [p for p in parts if len(p) > 3 and not p.lower().startswith("when")]


def _find_primary_actor(parts: List[str]) -> str:
    """Derive a persona for the use case from the criteria text.

    Prefers an explicit leading-actor clause ("User requests ...", "Admin approves ..."),
    then falls back to any known persona mentioned, then to "User".
    """
    verb_pattern = "|".join(_ACTOR_VERBS)
    for part in parts:
        match = re.match(
            rf"^(?:the\s+)?([a-zA-Z][a-zA-Z ]{{0,24}}?)\s+({verb_pattern})\b",
            part,
            flags=re.IGNORECASE,
        )
        if match:
            actor = match.group(1).strip().lower()
            if len(actor) > 2 and actor not in _SKIP_ACTORS:
                return match.group(1).strip().title()

    combined = " ".join(parts).lower()
    for known in _KNOWN_ACTORS:
        if re.search(rf"\b{known}\b", combined):
            return "Administrator" if known == "administrator" else known.title()
    return "User"


class StoryUseCaseGenerator:
    """Builds a structured use case from a story's title, description, and criteria."""

    def __init__(self, title: str, description: str = "", criteria: str = "") -> None:
        self.title = _strip_dangling(title or "Untitled Story")
        self.description = _strip_dangling(description)
        self.criteria = criteria or ""
        self._steps = _split_criteria_for_usecase(criteria)

    @property
    def steps(self) -> List[str]:
        return list(self._steps)

    @property
    def primary_actor(self) -> str:
        return _find_primary_actor(self._steps)

    @property
    def basic_flow(self) -> List[str]:
        if not self._steps:
            return [f"{title} — {detail}" for title, detail in _FALLBACK_STEP_TITLES]
        return [f"{step} — the system confirms the outcome." for step in self._steps]

    @property
    def alternate_flows(self) -> List[str]:
        if self._steps:
            return [
                f"Validation fails: the system rejects the {self.title.lower()} request and shows a clear error.",
                "Authorization missing: the user is asked to authenticate before proceeding.",
                "Timeout: the request times out and the system returns to a safe state with the partial work preserved.",
            ]
        return [
            "Validation fails: the system rejects the request and shows a clear error.",
            "Authorization missing: the user is asked to authenticate before proceeding.",
            "System unavailable: the request is queued and retried when the service recovers.",
        ]

    @property
    def postconditions(self) -> List[str]:
        if self._steps:
            last = self._steps[-1]
            return [
                f"The primary outcome is completed: {last}.",
                "The user receives a clear confirmation of the result.",
            ]
        return [
            "The requested outcome is completed and confirmed.",
            "The user receives a clear confirmation of the result.",
        ]

    def to_markdown(self) -> str:
        """Render the use case as a readable markdown document."""
        lines = [
            f"## Use Case: {self.title}",
            "",
            f"**Actor:** {self.primary_actor}",
        ]
        if self.description:
            lines += ["", f"**Description:** {self.description}"]
        lines += [
            "",
            "**Preconditions**",
            "- User has valid access to the relevant entry point.",
            "- Required data is available and the service is reachable.",
            "",
            "**Basic Flow**",
        ]
        lines += [f"{i}. {step}" for i, step in enumerate(self.basic_flow, start=1)]
        lines += ["", "**Alternate Flows**"]
        lines += [f"{i}. {flow}" for i, flow in enumerate(self.alternate_flows, start=1)]
        lines += [
            "",
            "**Postconditions**",
        ]
        lines += [f"- {cond}" for cond in self.postconditions]
        lines += [
            "",
            "**Success Criteria**",
            "- The primary objective is completed without user confusion.",
            "- The system reaches a correct, observable end state.",
            "- Errors and edge cases are handled safely and clearly.",
        ]
        return "\n".join(lines)


def build_use_case_from_story(title: str, description: str = "", criteria: str = "") -> str:
    """Generate a structured use case from a user story (public API kept from the original app)."""
    return StoryUseCaseGenerator(title, description, criteria).to_markdown()


def build_use_case_from_story_llm(title: str, description: str = "", criteria: str = "") -> str:
    """Build a rich prompt for an LLM to draft a detailed use case from the story.

    Falls back to the deterministic generator when no provider is available or
    when the LLM call fails, so the UI always returns a populated use case.
    """
    from reviewer_agent import call_gemini_chat, call_openai_chat, has_llm_provider

    prompt = f"""You are a senior business analyst. Convert this user story into a formal use case document.

Story Title: {title}
Story Description: {description}
Acceptance Criteria: {criteria}

Return ONLY the use case in markdown with these sections:
## Use Case: <title>
**Actor:** <specific persona>
**Description:** ...
**Preconditions**
**Basic Flow** (numbered steps derived from the acceptance criteria)
**Alternate Flows** (error, edge, and permission paths)
**Postconditions**
**Success Criteria**
Do not add commentary outside the use case. Keep every section present.
"""
    provider = "gemini"
    try:
        if has_llm_provider("gemini"):
            response = call_gemini_chat(prompt)
        elif has_llm_provider("openai"):
            provider = "openai"
            response = call_openai_chat(prompt)
        else:
            response = ""
        if response and not response.startswith("["):
            return response.strip()
    except Exception:
        pass
    return build_use_case_from_story(title, description, criteria)

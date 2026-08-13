"""Story reviewer agent.

Runs a structured gap analysis either through an LLM provider (Gemini ->
OpenAI -> OpenRouter free tier) or through a deep deterministic heuristic that
returns a professional, sectioned report.
"""

import os
import re
from typing import Dict, List, Tuple

# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
import requests

load_dotenv()

OPENAI_KEY = os.environ.get("OPENAI_API_KEY")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY")

try:
    from ponytail_loader import get_build_injected_context
except Exception:  # pragma: no cover - optional external
    get_build_injected_context = None

_PROVIDER_ORDER = ("gemini", "openai", "openrouter")


def has_llm_provider(provider: str | None = None) -> bool:
    """Return True when at least one AI provider is configured (optionally filtered by name)."""
    keys = {
        "gemini": GEMINI_KEY,
        "openai": OPENAI_KEY,
        "openrouter": OPENROUTER_KEY,
    }
    if provider:
        return bool(keys.get(provider))
    return any(keys.values())


def get_provider_status() -> str:
    configured = []
    if GEMINI_KEY:
        configured.append("Gemini")
    if OPENAI_KEY:
        configured.append("OpenAI")
    if OPENROUTER_KEY:
        configured.append("OpenRouter")

    if not configured:
        return "No AI provider configured — deep heuristic analysis active"

    chain = " -> ".join(configured) + " -> heuristic fallback"
    return f"{', '.join(configured)} configured — provider priority: {chain}"


def _criteria_split(criteria: str) -> List[str]:
    if not criteria:
        return []
    cleaned = re.sub(r"[\n;|]+", ";", criteria)
    cleaned = re.sub(r"\s[-*]\s+", ";", cleaned)
    return [c.strip(" -\t") for c in cleaned.split(";") if c.strip(" -\t") and len(c.strip()) > 3]


def _find_keywords(text: str, keywords: Tuple[str, ...]) -> List[str]:
    lowered = (text or "").lower()
    return [k for k in keywords if k in lowered]


# ---------------------------------------------------------------------------
# Heuristic gap analysis
# ---------------------------------------------------------------------------

def heuristic_review(title: str, description: str, criteria: str) -> Dict[str, List[str]]:
    """Run a structured deep review. Returns sectioned findings (no issues = empty lists)."""
    sections: Dict[str, List[str]] = {
        "Summary": [],
        "Flow Gaps and Risks": [],
        "Missing Requirements / Ambiguities": [],
        "Clarifying Questions for Product Owner": [],
        "Recommended Acceptance Criteria Improvements": [],
    }

    desc = description or ""
    words = desc.split()
    criteria_parts = _criteria_split(criteria)
    criteria_text = criteria or ""
    combined = f"{title} {desc} {criteria_text}"

    # Summary
    if not desc and not criteria:
        sections["Summary"].append(
            "Story is essentially empty — no description, no acceptance criteria. "
            "Block the story until requirements are added."
        )
    elif len(words) < 12:
        sections["Summary"].append(
            f"Description is short ({len(words)} words). The intent is likely under-specified "
            "and needs elaboration before it can be tested."
        )
    else:
        sections["Summary"].append(
            f"Story has a {len(words)}-word description and {len(criteria_parts)} acceptance "
            "criterion/criteria. Review focuses on flow completeness, error handling, and testability."
        )

    # Flow gaps
    error_words = _find_keywords(combined, ("error", "fail", "invalid", "exception", "timeout"))
    if error_words:
        sections["Flow Gaps and Risks"].append(
            "Story mentions failure conditions ("
            + ", ".join(error_words)
            + ") but does not define the expected recovery behavior — specify what the user "
            "sees and what state the system returns to."
        )
    else:
        sections["Flow Gaps and Risks"].append(
            "No failure/error paths are defined in the story. Add explicit error handling for "
            "invalid input, service downtime, and permission denials."
        )
    if _find_keywords(combined, ("send", "email", "notify", "notification", "confirmation")):
        sections["Flow Gaps and Risks"].append(
            "Story includes a notification/confirmation step — define delivery guarantees "
            "(retries, failure of the notification channel, duplicate sends)."
        )

    # Missing requirements / ambiguities
    if not criteria:
        sections["Missing Requirements / Ambiguities"].append(
            "Acceptance criteria are missing entirely. Add testable outcomes (Given/When/Then "
            "or equivalent) so callers can be traced to tests."
        )
    elif len(criteria_parts) < 3:
        sections["Missing Requirements / Ambiguities"].append(
            f"Only {len(criteria_parts)} acceptance criterion/criteria found. Break the story "
            "into smaller, individually testable outcomes."
        )
    if not _find_keywords(combined, ("login", "authenticated", "permission", "authorize", "access")):
        sections["Missing Requirements / Ambiguities"].append(
            "No authentication/authorization requirements are stated — clarify who is allowed "
            "to perform this action and what happens on denied access."
        )
    if not _find_keywords(combined, ("validation", "invalid", "required", "must", "cannot")):
        sections["Missing Requirements / Ambiguities"].append(
            "No input validation rules are stated — define required fields, formats, and "
            "boundary limits."
        )
    if not _find_keywords(combined, ("edge", "boundary", "empty", "limit", "maximum", "minimum", "length")):
        sections["Missing Requirements / Ambiguities"].append(
            "No boundary/edge cases are described — add empty input, max-length, and "
            "special-character handling."
        )

    # Clarifying questions
    sections["Clarifying Questions for Product Owner"].extend(
        [
            "What is the expected behavior when the request fails partway through?",
            "Who are all the actors/roles involved, and what can each role see or do?",
            "What are the performance expectations (response time, concurrent users)?",
            "Are there compliance, privacy, or audit-logging requirements?",
        ]
    )

    # Recommended criteria improvements
    sections["Recommended Acceptance Criteria Improvements"].append(
        "Rewrite criteria as testable statements: 'Given <context>, when <action>, then <observable outcome>'."
    )
    if criteria_parts:
        sections["Recommended Acceptance Criteria Improvements"].append(
            "Split long criteria into atomic outcomes — each criterion should map to one or "
            "more dedicated test cases."
        )
    else:
        sections["Recommended Acceptance Criteria Improvements"].append(
            "Add at least 3 acceptance criteria covering the happy path, one failure path, and "
            "one boundary/edge case."
        )

    return sections


def _render_heuristic_report(title: str, description: str, criteria: str, fallback_notes: List[str] = ()) -> str:
    sections = heuristic_review(title, description, criteria)
    lines = [f"# Gap Analysis — {title or 'Untitled Story'}", ""]
    for heading, items in sections.items():
        lines.append(f"## {heading}")
        lines.extend(f"- {item}" for item in items)
        lines.append("")
    if fallback_notes:
        lines.append("## Provider Notes")
        lines.extend(f"- {note}" for note in fallback_notes)
        lines.append("")
    return "\n".join(lines).rstrip() + "\n"


# ---------------------------------------------------------------------------
# LLM providers
# ---------------------------------------------------------------------------

def call_openai_chat(prompt: str) -> str:
    if not OPENAI_KEY:
        return "[No OPENAI_API_KEY found — cannot call LLM]"
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {OPENAI_KEY}", "Content-Type": "application/json"}
    data = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 1200,
    }
    r = requests.post(url, headers=headers, json=data, timeout=30)
    r.raise_for_status()
    j = r.json()
    return j["choices"][0]["message"]["content"]


def call_gemini_chat(prompt: str, model: str = "gemini-2.5-flash") -> str:
    """Call the Gemini generateContent API using ?key= authentication, with model fallback."""
    if not GEMINI_KEY:
        return "[No GEMINI_API_KEY found — cannot call Gemini]"

    models_to_try = [model, "gemini-2.5-flash-lite", "gemini-2.5-pro"]
    seen = set()

    for candidate in models_to_try:
        if candidate in seen:
            continue
        seen.add(candidate)
        url = (
            f"https://generativelanguage.googleapis.com/v1beta/models/{candidate}"
            f":generateContent?key={GEMINI_KEY}"
        )
        headers = {"Content-Type": "application/json"}
        payload = {
            "contents": [{"parts": [{"text": prompt}]}],
            "generationConfig": {"temperature": 0.2, "maxOutputTokens": 1200},
        }

        try:
            r = requests.post(url, headers=headers, json=payload, timeout=30)
            if r.status_code == 200:
                j = r.json()
                candidates = j.get("candidates", [])
                if candidates:
                    content = candidates[0].get("content", {})
                    parts = content.get("parts", [])
                    if parts:
                        return parts[0].get("text", "[Empty response from Gemini]")
                return "[No candidates in Gemini response]"
            if r.status_code == 404:
                continue
            return f"[Gemini API error: {r.status_code} — {r.text[:300]}]"
        except requests.RequestException as e:
            return f"[Gemini network error: {e}]"

    return "[Gemini models unavailable for this account or region]"


def call_openrouter_chat(prompt: str, model: str = "openai/gpt-oss-20b:free") -> str:
    if not OPENROUTER_KEY:
        return "[No OPENROUTER_API_KEY found — cannot call OpenRouter]"

    free_models = [
        model,
        "meta-llama/llama-3.1-8b-instruct:free",
        "openai/gpt-oss-20b:free",
        "deepseek/deepseek-r1-0528:free",
    ]
    seen = set()

    for candidate in free_models:
        if candidate in seen:
            continue
        seen.add(candidate)

        headers = {
            "Authorization": f"Bearer {OPENROUTER_KEY}",
            "Content-Type": "application/json",
            "HTTP-Referer": "http://localhost:8501",
            "X-Title": "QA AI Agent",
        }
        payload = {
            "model": candidate,
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 1200,
        }

        try:
            r = requests.post(
                "https://openrouter.ai/api/v1/chat/completions",
                headers=headers,
                json=payload,
                timeout=30,
            )
            if r.status_code == 200:
                j = r.json()
                return j["choices"][0]["message"]["content"]
            if r.status_code in (404, 422, 400):
                continue
            return f"[OpenRouter API error: {r.status_code} — {r.text[:300]}]"
        except requests.RequestException as e:
            return f"[OpenRouter network error: {e}]"

    return "[OpenRouter free models are unavailable in this account or region]"


def _inject_context(prompt: str) -> str:
    if not get_build_injected_context:
        return prompt
    try:
        ctx = get_build_injected_context()
        if ctx:
            return ctx + "\n\n" + prompt
    except Exception:
        pass
    return prompt


def _review_prompt(title: str, description: str, criteria: str) -> str:
    return f"""You are a senior QA lead and product risk reviewer. Review this story as if you are preparing a formal quality gate before implementation.

Story Title: {title}
Story Description: {description}
Acceptance Criteria: {criteria}

Provide a professional gap analysis in this exact structure, using markdown headings:
# Gap Analysis — {title}
## Summary
## Flow Gaps and Risks
## Missing Requirements / Ambiguities
## Clarifying Questions for Product Owner
## Recommended Acceptance Criteria Improvements

Focus on logical flow breaks, missing edge cases, contradictory steps, invalid assumptions, and execution risks. Be concise, practical, and production-oriented. Return only the analysis.
"""


def review_with_llm(title: str, description: str, criteria: str) -> str:
    """Return a structured gap-analysis report, preferring LLM providers."""
    prompt = _inject_context(_review_prompt(title, description, criteria))
    provider_errors: List[str] = []

    for provider in _PROVIDER_ORDER:
        try:
            if provider == "gemini" and GEMINI_KEY:
                response = call_gemini_chat(prompt)
            elif provider == "openai" and OPENAI_KEY:
                response = call_openai_chat(prompt)
            elif provider == "openrouter" and OPENROUTER_KEY:
                response = call_openrouter_chat(prompt)
            else:
                continue
            if response and not response.startswith("["):
                return response.strip()
            provider_errors.append(f"{provider.title()}: {response}")
        except Exception as e:  # pragma: no cover - network/API edge
            provider_errors.append(f"{provider.title()} call failed: {e}")

    report = _render_heuristic_report(title, description, criteria, fallback_notes=provider_errors)
    return report


def review_gap_summary(report: str) -> str:
    """Extract a one-paragraph plain-text summary from a gap-analysis report.

    Used to show a compact 'Gap Analysis' summary in the UI when the full report
    is long. Falls back to the first non-empty paragraph.
    """
    if not report:
        return ""
    cleaned = re.sub(r"[#*`>]+", "", report)
    lines = [ln.strip() for ln in cleaned.splitlines() if ln.strip() and not ln.startswith(("Summary", "Flow", "Missing", "Clarifying", "Recommended"))]
    if lines:
        return " ".join(lines)[:600]
    return report.strip()[:600]

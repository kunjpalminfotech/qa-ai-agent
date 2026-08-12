import os
from typing import List
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv
import requests

load_dotenv()
#pk_200551689_ACA57XY2BWGMJMN5YRVBPFUZGLJEJSAI clickup
OPENAI_KEY = os.environ.get("OPENAI_API_KEY")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")
OPENROUTER_KEY = os.environ.get("OPENROUTER_API_KEY")

try:
    from ponytail_loader import get_build_injected_context
except Exception:
    get_build_injected_context = None

def heuristic_review(title: str, description: str, criteria: str) -> List[str]:
    issues = []
    if not description or len(description.split()) < 5:
        issues.append("Description is very short or missing details.")
    if not criteria:
        issues.append("Acceptance criteria missing — add clear, testable outcomes.")
    else:
        parts = [c.strip() for c in criteria.split(";") if c.strip()]
        if len(parts) < 2:
            issues.append("Acceptance criteria looks minimal — consider breaking into smaller steps.")
    if "error" in description.lower() or "fail" in description.lower():
        issues.append("Mentions errors — add expected system behavior and recovery steps.")
    return issues


def get_provider_status() -> str:
    configured = []
    if GEMINI_KEY:
        configured.append("Gemini")
    if OPENAI_KEY:
        configured.append("OpenAI")
    if OPENROUTER_KEY:
        configured.append("OpenRouter")

    if not configured:
        return "No AI provider configured — heuristic fallback active"

    if len(configured) == 1:
        return f"{configured[0]} configured — active provider priority: {configured[0]} -> heuristic fallback"

    if OPENROUTER_KEY:
        return "Gemini + OpenAI + OpenRouter configured — active provider priority: Gemini -> OpenAI -> OpenRouter (free tier preferred) -> heuristic fallback"

    return "Gemini + OpenAI configured — active provider priority: Gemini -> OpenAI -> heuristic fallback"


def call_openai_chat(prompt: str) -> str:
    if not OPENAI_KEY:
        return "[No OPENAI_API_KEY found — cannot call LLM]"
    url = "https://api.openai.com/v1/chat/completions"
    headers = {"Authorization": f"Bearer {OPENAI_KEY}", "Content-Type": "application/json"}
    data = {
        "model": "gpt-4o-mini",
        "messages": [{"role":"user","content":prompt}],
        "max_tokens": 800,
    }
    r = requests.post(url, headers=headers, json=data, timeout=30)
    r.raise_for_status()
    j = r.json()
    return j["choices"][0]["message"]["content"]


def call_gemini_chat(prompt: str, model: str = "gemini-2.5-flash") -> str:
    """Call the Gemini generateContent API using ?key= authentication.

    Uses a supported Gemini model and keeps a fallback chain for newer/older
    availability differences between Google AI accounts and regions.
    """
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
            "contents": [
                {"parts": [{"text": prompt}]}
            ],
            "generationConfig": {
                "temperature": 0.2,
                "maxOutputTokens": 800,
            },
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
            "max_tokens": 800,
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


def review_with_llm(title: str, description: str, criteria: str) -> str:
    prompt = f"""You are a senior QA lead and product risk reviewer. Review this story as if you are preparing a formal quality gate before implementation.

Story Title: {title}
Story Description: {description}
Acceptance Criteria: {criteria}

Provide a professional gap analysis in this structure:
1. Summary
2. Flow Gaps and Risks
3. Missing Requirements / Ambiguities
4. Clarifying Questions for Product Owner
5. Recommended Acceptance Criteria Improvements

Focus on logical flow breaks, missing edge cases, contradictory steps, invalid assumptions, and execution risks. Be concise, practical, and production-oriented.
"""
    # If ponytail context is available, prepend it to the prompt
    if get_build_injected_context:
        try:
            ctx = get_build_injected_context()
            if ctx:
                prompt = ctx + "\n\n" + prompt
        except Exception:
            pass

    provider_errors = []

    # Prefer Gemini first, then OpenAI, then OpenRouter free model fallback
    if GEMINI_KEY:
        try:
            g_response = call_gemini_chat(prompt)
            if g_response and not g_response.startswith("["):
                return g_response
            provider_errors.append(f"Gemini: {g_response}")
        except Exception as e:
            provider_errors.append(f"Gemini call failed: {e}")

    if OPENAI_KEY:
        try:
            o_response = call_openai_chat(prompt)
            if o_response and not o_response.startswith("["):
                return o_response
            provider_errors.append(f"OpenAI: {o_response}")
        except Exception as e:
            provider_errors.append(f"OpenAI call failed: {e}")

    if OPENROUTER_KEY:
        try:
            or_response = call_openrouter_chat(prompt)
            if or_response and not or_response.startswith("["):
                return or_response
            provider_errors.append(f"OpenRouter: {or_response}")
        except Exception as e:
            provider_errors.append(f"OpenRouter call failed: {e}")

    # Fallback to heuristic
    issues = heuristic_review(title, description, criteria)
    if issues:
        result = "\n".join(f"- {i}" for i in issues)
        if provider_errors:
            return result + "\n\nLLM fallback notes:\n- " + "\n- ".join(provider_errors)
        return result

    if provider_errors:
        return "No obvious issues found by heuristic checks.\n\nLLM fallback notes:\n- " + "\n- ".join(provider_errors)

    return "No obvious issues found by heuristic checks. Consider running with an LLM for deeper analysis."

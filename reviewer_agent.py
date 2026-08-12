import os
from typing import List
from dotenv import load_dotenv
import requests

load_dotenv()

OPENAI_KEY = os.environ.get("OPENAI_API_KEY")
GEMINI_KEY = os.environ.get("GEMINI_API_KEY")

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

def review_with_llm(title: str, description: str, criteria: str) -> str:
    prompt = f"Review this story for flow gaps and provide suggestions:\nTitle: {title}\nDescription: {description}\nAcceptance criteria: {criteria}\nBe concise and list gaps and suggestions."
    # If ponytail context is available, prepend it to the prompt
    if get_build_injected_context:
        try:
            ctx = get_build_injected_context()
            if ctx:
                prompt = ctx + "\n\n" + prompt
        except Exception:
            pass
    if OPENAI_KEY:
        try:
            return call_openai_chat(prompt)
        except Exception as e:
            return f"[LLM call failed: {e}]"
    if GEMINI_KEY:
        return "[GEMINI_API_KEY set but automatic call not implemented — use OpenAI key or implement connector]"
    # fallback to heuristic
    issues = heuristic_review(title, description, criteria)
    if not issues:
        return "No obvious issues found by heuristic checks. Consider running with an LLM for deeper analysis."
    return "\n".join(f"- {i}" for i in issues)

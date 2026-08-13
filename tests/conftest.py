"""Test isolation.

Blocks real LLM/ClickUp credentials so tests never make live network calls.

Provider modules read env vars at import time AND call load_dotenv(), so we
must set the keys to empty strings: python-dotenv does not override variables
that already exist, and empty values are falsy for every provider check.
"""

import os

for var in (
    "GEMINI_API_KEY",
    "OPENAI_API_KEY",
    "OPENROUTER_API_KEY",
    "CLICKUP_API_TOKEN",
    "CLICKUP_LIST_ID",
):
    os.environ[var] = ""

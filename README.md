# QA AI Agent

Lightweight CLI to generate ClickUp tickets, produce test-case sheets, write use-cases, and perform a story review to find flow gaps and suggestions.

Prerequisites
- Python 3.11+ recommended (some packages provide wheels)
- `python -m venv venv` and activate the venv
- Install runtime requirements: `pip install -r requirements.txt`

Environment
- Set `OPENAI_API_KEY` or `GEMINI_API_KEY` to enable LLM-assisted suggestions (optional).

Quick usage

Generate a ClickUp-ready ticket (prints JSON and a markdown snippet):

```powershell
python main.py gen_ticket --title "Fix login bug" --desc "Login fails on Safari" --priority high
```

Generate test cases CSV from a short story/acceptance criteria:

```powershell
python main.py gen_testcases --story "User can reset password" --criteria "User requests reset; receives email; follows link; sets new password; logs in" --out testcases.csv
```

Write a use case:

```powershell
python main.py gen_usecase --title "Reset password" --actor "End user"
```

Review a story for flow gaps (heuristic if no API key configured):

```powershell
python main.py review_story --title "Reset password" --description "User requests reset via email" --criteria "..."
```

Files
- `main.py` — CLI entrypoint
- `clickup_generator.py` — ticket formatting helpers
- `testcase_writer.py` — test case generation & CSV export
- `usecase_writer.py` — use case templating
- `reviewer_agent.py` — story review and suggestions

Feel free to ask me to install dependencies in your venv and wire your API key.

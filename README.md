# 🤖 QA AI Agent — Professional Story Review & Test Case Pipeline

**📖 Full documentation:** See [README_COMPLETE.md](README_COMPLETE.md) for detailed setup, usage, and architecture.

---

## 🚀 Quick Start (2 minutes)

```bash
# 1. Install dependencies
pip install -r requirements.txt

# 2. Add API key to .env (or use heuristic fallback)
echo "OPENROUTER_API_KEY=sk-or-v1-your-free-key" > .env

# 3. Run the app
streamlit run app.py

# 4. Open http://localhost:8503 in your browser
```

Then:
- ✍️ Enter Story Title, Description, and Acceptance Criteria
- ▶️ Click **"Run Full Pipeline"**
- 📊 Get instant Gap Analysis → Use Case → 20+ Test Cases
- 📥 Export to CSV for your test management tool

---

## ✨ What's New

### Version 2.0 Enhancements

✅ **Multi-Type Test Case Generation**
- Smoke tests (quick sanity checks)
- Functional tests (core features)
- Edge case tests (boundary conditions)
- Regression tests (prevent breakage)
- Performance tests (load & speed)
- Security tests (auth & XSS)

✅ **Professional UI**
- Clean, polished header with status indicators
- Real-time progress tracking with progress bar
- Test case statistics and coverage breakdown
- Detailed metadata per test (Type, Priority, Automation Status)
- One-click export to CSV

✅ **Sectioned Story Input**
- Story Title (separate field)
- Story Description (separate field)
- Acceptance Criteria (separate field)
- Cleaner, more structured workflow

✅ **Automated Pipeline Orchestration**
- One-click "▶️ Run Full Pipeline" button
- Automatic Review → Use Case → Test Cases execution
- Real-time progress updates
- All results saved to session

✅ **Better Error Handling**
- Provider status dashboard (Gemini → OpenAI → OpenRouter → Heuristic)
- Graceful fallback when APIs are rate-limited
- Clear error messages and recovery suggestions

✅ **Complete Documentation**
- Professional README_COMPLETE.md (30+ sections)
- Architecture and data flow diagrams
- Troubleshooting guide
- Contributing guidelines

---

## Prerequisites

- Python 3.11+ recommended
- Create and activate a virtual environment:
  ```powershell
  python -m venv venv
  .\venv\Scripts\Activate
  ```
- Install dependencies:
  ```powershell
  pip install -r requirements.txt
  ```

## Environment Setup

Copy `.env.example` to `.env` and fill in your keys:

```ini
# LLM API Keys (at least one recommended for AI-assisted reviews)
GEMINI_API_KEY=...
# OPENAI_API_KEY=sk-...

# ClickUp Integration
CLICKUP_API_TOKEN=pk_...
CLICKUP_LIST_ID=123456789
```

### How to find your ClickUp credentials

| Credential | Where to find it |
|---|---|
| **API Token** | ClickUp → Settings → Apps → API Token (personal token starting with `pk_`) |
| **List ID** | Open a list in ClickUp → the URL contains `/list/<LIST_ID>` |
| **Task ID** | Open a task → the URL contains `/<TASK_ID>` (e.g. `abc123`) |

## Quick Usage (CLI)

### Generate a ClickUp-ready ticket

Prints JSON and a markdown snippet:

```powershell
python main.py gen_ticket --title "Fix login bug" --desc "Login fails on Safari" --priority high
```

### Generate test cases CSV

From a short story / acceptance criteria:

```powershell
python main.py gen_testcases --story "User can reset password" --criteria "User requests reset; receives email; follows link; sets new password; logs in" --out testcases.csv
```

### Write a use case

```powershell
python main.py gen_usecase --title "Reset password" --actor "End user"
```

### Review a story for flow gaps

Heuristic if no API key configured, AI-assisted if Gemini/OpenAI key is set:

```powershell
python main.py review_story --title "Reset password" --desc "User requests reset via email" --criteria "..."
```

## Streamlit UI

Launch the interactive web UI:

```powershell
streamlit run app.py
```

Features:
- **Sidebar configuration** — enter ClickUp token, list ID, and LLM key at runtime
- **Validate connection** — test that your ClickUp list ID is accessible before publishing
- **Fetch stories** — pull story details (title, description, status, priority, tags) from ClickUp by task ID
- **Generate test cases** — auto-generate from acceptance criteria and export to CSV
- **Review stories** — AI-powered gap analysis and suggestions
- **Publish to ClickUp** — create subtasks with test suites directly in your ClickUp list

## Architecture

```
qa-ai-agent/
├── main.py               # CLI entrypoint (argparse subcommands)
├── app.py                # Streamlit web UI
├── clickup_service.py    # ClickUp API integration (fetch tasks, validate lists, create subtasks)
├── clickup_generator.py  # Ticket formatting (JSON + markdown output)
├── testcase_writer.py    # Test case generation & CSV export
├── usecase_writer.py     # Use case templating
├── reviewer_agent.py     # Story review (Gemini / OpenAI / heuristic fallback)
├── ponytail_loader.py    # Optional ponytail context injection
├── externals/ponytail/   # Ponytail submodule (optional)
├── requirements.txt      # Python dependencies
├── .env.example          # Environment template
└── .gitignore
```

## File Descriptions

| File | Purpose |
|---|---|
| `main.py` | CLI entrypoint — dispatches to subcommands (`gen_ticket`, `gen_testcases`, `gen_usecase`, `review_story`) |
| `app.py` | Streamlit UI — interactive web interface for all features |
| `clickup_service.py` | ClickUp API v2 — fetch tasks, validate lists, create subtasks with proper error handling |
| `clickup_generator.py` | Ticket formatting — generates JSON payloads and markdown previews |
| `testcase_writer.py` | Test case generation — splits acceptance criteria into structured test cases, exports CSV |
| `usecase_writer.py` | Use case templates — generates formatted use case documents |
| `reviewer_agent.py` | Story reviewer — uses Gemini 2.0 Flash or OpenAI GPT-4o-mini for AI review, with heuristic fallback |
| `ponytail_loader.py` | Optional loader for ponytail build-injected context |

## Troubleshooting

| Problem | Solution |
|---|---|
| `[Dry run] ClickUp token missing` | Set `CLICKUP_API_TOKEN` in `.env` or the sidebar |
| `CLICKUP_LIST_ID is not set` | Set `CLICKUP_LIST_ID` in `.env` or the sidebar |
| `List validation failed` | Verify your list ID and token have access to the workspace |
| `[No GEMINI_API_KEY found]` | Set `GEMINI_API_KEY` in `.env` for AI-powered reviews |
| `Gemini API error: 400` | Check that your Gemini API key is valid and has Generative Language API enabled |
| Ponytail import errors | Optional — the agent works without it; check `externals/ponytail/` exists |

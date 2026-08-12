# 🤖 QA AI Agent — Professional Story Review & Test Case Pipeline

A **production-ready Streamlit application** that automates quality assurance workflows using AI. Transform raw user stories into comprehensive test suites in minutes.

---

## ✨ Features

### 🎯 Core Capabilities
- **🔍 AI-Powered Story Review** — Automated gap analysis and quality gate checks
- **📝 Smart Use Case Generation** — Professional structured use cases from stories
- **🧪 Intelligent Test Case Generation** — Multiple test types (Smoke, Regression, Edge Case, Performance)
- **🚀 One-Click Automation** — Full pipeline execution: Review → Use Case → Test Cases
- **📊 Multi-Format Export** — CSV export for integration with test management tools
- **🔗 ClickUp Integration** — Fetch tasks and publish results directly to ClickUp

### 🛠️ Advanced Features
- **Sectioned Story Input** — Break large stories into Title, Description, and Criteria
- **Multi-Type Test Cases** — 6+ test case types with different coverage strategies
- **Provider Status Dashboard** — Real-time LLM provider health and fallback indicators
- **Fallback Chain** — Gemini → OpenAI → OpenRouter → Heuristic (always works)
- **Session State Management** — Save progress and export results
- **Professional UI** — Clean, intuitive layout with progress tracking

---

## 🚀 Quick Start

### Prerequisites
- Python 3.11+
- pip or conda
- API key from one of: OpenRouter (free), OpenAI, or Google Gemini

### Installation

```bash
# Clone or navigate to the project
cd qa-ai-agent

# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
.\venv\Scripts\activate
# On macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### Environment Setup

Create a `.env` file in the project root:

```env
# LLM API Keys (at least one recommended)
OPENROUTER_API_KEY=sk-or-v1-your-key-here
# OPENAI_API_KEY=sk-your-key-here
# GEMINI_API_KEY=your-gemini-key-here

# ClickUp Integration (optional)
# CLICKUP_API_TOKEN=pk_your-token
# CLICKUP_LIST_ID=your-list-id
```

**📌 Recommended:** Use OpenRouter free tier for testing (no credit card required)

### Run the App

```bash
streamlit run app.py
```

Opens automatically at **http://localhost:8503**

---

## 📖 Usage Guide

### Basic Workflow

#### **Step 1: Enter Story Details**
```
Story Title:           "User Login with OAuth"
Story Description:     "Users should be able to log in using Google/GitHub OAuth..."
Acceptance Criteria:   "- OAuth provider selection works
                        - Login succeeds with valid credentials
                        - Session created and persisted"
```

#### **Step 2: Run Full Pipeline**
Click **▶️ Run Full Pipeline** — the app automatically:
1. Analyzes gaps in your story
2. Generates a professional use case
3. Creates comprehensive test cases (multiple types)
4. Displays all outputs with progress tracking

#### **Step 3: Export or Publish**
- **Export to CSV** — Download test cases for your test management tool
- **Publish to ClickUp** — Create subtasks with test cases directly

---

## 🧪 Test Case Types

The app generates 6 different test case types:

| Type | Purpose | Example |
|------|---------|---------|
| **Smoke** | Quick sanity checks | Login with valid credentials succeeds |
| **Functional** | Core feature verification | All OAuth providers available |
| **Edge Case** | Boundary & error conditions | Empty email field validation |
| **Regression** | Prevent feature breakage | Previous login session doesn't interfere |
| **Performance** | Load & speed validation | Login completes within 2 seconds |
| **Security** | Auth & data protection | XSS attack prevents script injection |

---

## 🏗️ Architecture

### Core Components

```
qa-ai-agent/
├── app.py                    # Main Streamlit UI
├── reviewer_agent.py         # AI review logic & LLM orchestration
├── testcase_writer.py        # Test case generation
├── usecase_writer.py         # Use case formatting
├── clickup_service.py        # ClickUp API integration
├── requirements.txt          # Python dependencies
└── README_COMPLETE.md        # This file
```

### Data Flow

```
User Story Input
    ↓
[Story Review] → Gap Analysis (AI or Heuristic)
    ↓
[Use Case Gen] → Structured Use Case
    ↓
[Test Gen] → 6 Test Types (Smoke, Functional, Edge, Regression, Performance, Security)
    ↓
Export (CSV) or Publish (ClickUp)
```

### LLM Provider Chain

The app tries providers in this order:
1. **Gemini** (if key available)
2. **OpenAI** (if key available)
3. **OpenRouter** (free models, recommended)
4. **Heuristic Fallback** (always works, no API key needed)

---

## ⚙️ Configuration

### In-App Settings (Sidebar)

| Setting | Purpose |
|---------|---------|
| **ClickUp List ID** | Target list for task fetch/publish |
| **ClickUp Token** | API authentication |
| **LLM Key** | Override env var for testing |
| **Dry Run** | Preview before publishing |

### Environment Variables

```bash
# Required for AI features (one of these)
OPENROUTER_API_KEY=sk-or-v1-...
OPENAI_API_KEY=sk-...
GEMINI_API_KEY=...

# Optional: ClickUp integration
CLICKUP_API_TOKEN=pk_...
CLICKUP_LIST_ID=...
```

---

## 🎯 Use Cases

### 1. **Agile/Scrum Teams**
- QA reviews stories in backlog refinement
- Generates test suite in minutes instead of hours
- Exports to TestRail, Jira, or ClickUp

### 2. **Quick Story Validation**
- Product managers validate story completeness
- Automated gap detection before dev sprint
- Ensures acceptance criteria are testable

### 3. **Test Automation Prep**
- Generate test case framework skeleton
- Identify edge cases early
- Structure tests by type (smoke, regression, etc.)

### 4. **Compliance & QA Audit**
- Maintain audit trail of review decisions
- Document gap analysis per story
- Export for compliance reporting

---

## 🔧 Advanced Features

### One-Click Pipeline
The **▶️ Run Full Pipeline** button orchestrates all steps with:
- ✅ Real-time progress indicator (0% → 100%)
- ✅ Step-by-step status updates
- ✅ Automatic result caching in session
- ✅ Error handling with fallbacks

### Manual Step Execution
Run individual steps:
- **Run Gap Analysis Only** — For quick story review
- **Generate Use Case Only** — For documentation
- **Generate Test Cases Only** — For test planning

### Session Persistence
- Results auto-saved to browser session
- Navigate between steps without losing work
- Clear session to start fresh

---

## 📊 Output Examples

### Gap Analysis Output
```
1. Summary
   - Story title is clear but acceptance criteria lacks measurable outcomes

2. Flow Gaps and Risks
   - Missing: Error handling for invalid OAuth tokens
   - Missing: Session timeout behavior

3. Missing Requirements
   - No mention of 2FA support
   - Fallback for OAuth provider unavailability undefined

4. Clarifying Questions
   - Should app support SAML-based enterprise login?
   - What's the session timeout duration?

5. Recommended Improvements
   - Add explicit success/failure criteria
   - Define performance SLAs
```

### Test Case Output
```
TC-001: Smoke - OAuth Provider Selection
  Status: AUTOMATED
  Steps: 
    1. Navigate to login page
    2. Click "Login with OAuth"
    3. Verify provider buttons visible
  Expected: All OAuth provider buttons displayed

TC-002: Functional - Valid Login Flow
  Status: MANUAL
  Steps:
    1. Select Google OAuth provider
    2. Enter valid credentials
    3. Approve permission request
  Expected: User logged in, redirected to dashboard

TC-003: Edge Case - Invalid Token Handling
  Status: AUTOMATED
  Steps:
    1. Intercept OAuth response
    2. Modify token to invalid value
    3. Submit to backend
  Expected: 401 error, clear error message shown
```

---

## 🐛 Troubleshooting

### Issue: "Provider Status: No AI provider configured"
**Solution:** Add at least one API key to `.env`:
```bash
OPENROUTER_API_KEY=sk-or-v1-your-key-here
```

### Issue: "OpenRouter free models temporarily rate-limited"
**Solution:** 
- Wait 15-30 minutes for rate limit to reset, OR
- Add an OpenAI or Gemini key for fallback, OR
- Use heuristic-only mode (no API needed)

### Issue: Streamlit app won't load
**Solution:**
```bash
# Restart with clear cache
streamlit run app.py --logger.level=debug
```

### Issue: ClickUp connection failed
**Solution:**
- Verify token in sidebar settings
- Check list ID format (should be numeric or full URL)
- Ensure token has read/write permissions

---

## 📈 Performance

| Operation | Time | Notes |
|-----------|------|-------|
| Story Review (AI) | 5-10s | Depends on LLM provider |
| Story Review (Heuristic) | <1s | Instant, no API call |
| Test Case Generation | 1-3s | Heuristic based |
| Full Pipeline | 10-20s | Review + Use Case + Tests |
| CSV Export | <1s | Local file generation |

---

## 🔐 Security & Privacy

- ✅ API keys stored in `.env` (not committed to git)
- ✅ No data sent to external servers except LLM providers
- ✅ ClickUp integration uses official API with token auth
- ✅ Session data stored locally in browser
- ✅ Supports "Dry Run" mode (no actual ClickUp publish)

---

## 🤝 Contributing

### Adding New Test Case Types

Edit `testcase_writer.py`:

```python
def generate_security_tests(story: str) -> List[dict]:
    """Generate security-focused test cases."""
    return [
        {
            "TC ID": "TC-xxx",
            "Type": "Security",
            "Test Case Title": "XSS Attack Prevention",
            "Test Steps": "...",
            "Expected Result": "...",
            "Status": "MANUAL",
        }
    ]
```

### Extending LLM Providers

Edit `reviewer_agent.py` to add new providers:

```python
def call_custom_llm(prompt: str) -> str:
    """Add support for custom LLM endpoint."""
    # Your implementation here
    pass
```

---

## 📝 License

This project is open-source and available under the MIT License.

---

## 💬 Support

For issues or questions:
1. Check [Troubleshooting](#-troubleshooting) section
2. Review `.env.example` for configuration
3. Check terminal logs for detailed error messages
4. Verify API keys have proper permissions

---

## 🎓 Learning Resources

- **Streamlit Docs:** https://docs.streamlit.io
- **OpenRouter Free Models:** https://openrouter.ai
- **ClickUp API:** https://clickup.com/api

---

## ✅ Roadmap

- [ ] Dark mode / theme customization
- [ ] Test case prioritization (P0, P1, P2)
- [ ] Jira integration (in addition to ClickUp)
- [ ] Test execution status tracking
- [ ] Requirement traceability matrix
- [ ] Batch story processing
- [ ] Test case templates library
- [ ] Web-based result dashboard

---

**Made with ❤️ for QA teams.**

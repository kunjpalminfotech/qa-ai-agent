import os
import sys

import streamlit as st
from dotenv import load_dotenv

from clickup_service import (
    create_clickup_subtask,
    fetch_clickup_list,
    fetch_clickup_task,
    parse_clickup_list_id,
    parse_clickup_task_id,
)
from qa_ai_workflow import build_use_case_from_story, qa_workflow
from reviewer_agent import get_provider_status, review_gap_summary, review_with_llm
from testcase_writer import (
    build_traceability_matrix,
    simple_testcases_from_criteria,
    summarize_test_cases,
    write_testcases_csv,
)

load_dotenv()

# Ensure stdout uses utf-8 to prevent UnicodeEncodeError on Windows
if sys.stdout.encoding != "utf-8":
    sys.stdout.reconfigure(encoding="utf-8")

st.set_page_config(
    page_title="QA AI Agent",
    page_icon="QA",
    layout="wide",
    initial_sidebar_state="expanded",
)

def apply_theme() -> None:
    st.markdown(
        """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

    :root {
        color-scheme: dark;
        --app-bg: #09090b;
        --surface: rgba(24, 24, 27, 0.6);
        --surface-soft: rgba(39, 39, 42, 0.4);
        --text: #f4f4f5;
        --muted: #a1a1aa;
        --border: rgba(255, 255, 255, 0.08);
        --border-strong: rgba(255, 255, 255, 0.15);
        --primary: #3b82f6;
        --primary-dark: #2563eb;
        --primary-glow: rgba(59, 130, 246, 0.5);
        --accent: #8b5cf6;
        --success: #10b981;
    }

    html, body, .stApp, input, textarea, select, button {
        color-scheme: dark !important;
        font-family: 'Outfit', sans-serif !important;
    }

    /* Hide default Streamlit clutter.
       NOTE: [data-testid="stToolbar"] must NOT be hidden — it hosts the
       sidebar expand/collapse buttons (stSidebarCollapseButton /
       stExpandSidebarButton). Hiding it made the sidebar impossible to reopen
       once collapsed, which was a shipped bug. */
    header[data-testid="stHeader"], [data-testid="stDecoration"], #MainMenu, footer {
        display: none !important;
    }

    /* Sidebar collapse/expand controls stay visible and styled */
    [data-testid="stSidebarCollapseButton"],
    [data-testid="stExpandSidebarButton"] {
        color: var(--muted) !important;
        border-radius: 8px !important;
        transition: color 0.2s ease, background 0.2s ease;
    }
    [data-testid="stSidebarCollapseButton"]:hover,
    [data-testid="stExpandSidebarButton"]:hover {
        color: #ffffff !important;
        background: rgba(255, 255, 255, 0.08) !important;
    }

    /* Background with subtle gradient meshes */
    .stApp, [data-testid="stAppViewContainer"] {
        background: radial-gradient(circle at 15% 50%, rgba(59, 130, 246, 0.08), transparent 25%),
                    radial-gradient(circle at 85% 30%, rgba(139, 92, 246, 0.08), transparent 25%),
                    var(--app-bg) !important;
        color: var(--text) !important;
    }

    .block-container {
        max-width: 1400px;
        padding: 3rem 4rem 5rem;
    }

    /* Sidebar Styling */
    [data-testid="stSidebar"] {
        background: rgba(9, 9, 11, 0.8) !important;
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border-right: 1px solid var(--border);
    }

    /* Typography Overrides */
    h1, h2, h3, h4, h5, h6, [data-testid="stMarkdownContainer"] h1, [data-testid="stMarkdownContainer"] h2, [data-testid="stMarkdownContainer"] h3, p, span, label {
        color: var(--text) !important;
        letter-spacing: -0.01em !important;
    }
    .muted { color: var(--muted) !important; }

    /* Hero Section */
    .hero {
        background: linear-gradient(145deg, rgba(39, 39, 42, 0.7), rgba(24, 24, 27, 0.5));
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 36px 48px;
        margin-bottom: 24px;
        box-shadow: 0 10px 30px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255, 255, 255, 0.05);
        position: relative;
        overflow: hidden;
    }
    .hero::before {
        content: ''; position: absolute; top: 0; left: 0; width: 6px; height: 100%;
        background: linear-gradient(to bottom, var(--primary), var(--accent));
    }
    .hero-title {
        margin: 0; font-size: 2.8rem; line-height: 1.1; font-weight: 700;
        background: linear-gradient(to right, #ffffff, #a1a1aa);
        -webkit-background-clip: text; -webkit-text-fill-color: transparent;
    }
    .hero-copy { margin: 12px 0 0; font-size: 1.1rem; color: var(--muted); font-weight: 300; }

    /* Status Panel */
    .status-panel {
        background: var(--surface); border: 1px solid var(--border); border-radius: 12px;
        padding: 16px 24px; margin-bottom: 24px; display: flex; gap: 16px; align-items: center;
        backdrop-filter: blur(10px);
    }
    .status-dot {
        width: 12px; height: 12px; border-radius: 50%; background: var(--success);
        box-shadow: 0 0 12px var(--success); flex: 0 0 12px;
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0.4); }
        70% { box-shadow: 0 0 0 10px rgba(16, 185, 129, 0); }
        100% { box-shadow: 0 0 0 0 rgba(16, 185, 129, 0); }
    }
    .status-title { font-size: 1rem; font-weight: 600; margin-bottom: 2px; }
    .status-message { color: var(--muted); font-size: 0.95rem; }

    /* Agent Flow Grid */
    .agent-flow {
        background: var(--surface); border: 1px solid var(--border); border-radius: 16px;
        padding: 28px; margin-bottom: 32px; backdrop-filter: blur(10px);
    }
    .agent-flow-title { font-size: 1.2rem; font-weight: 600; margin-bottom: 24px; }
    .flow-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(180px, 1fr)); gap: 16px; }
    .flow-card {
        border: 1px solid var(--border); border-radius: 12px; background: var(--surface-soft);
        padding: 20px; position: relative; transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    }
    .flow-card:hover { transform: translateY(-4px); box-shadow: 0 10px 25px rgba(0,0,0,0.3); border-color: rgba(255,255,255,0.2); }
    .flow-card.active {
        background: linear-gradient(145deg, rgba(59, 130, 246, 0.15), rgba(39, 39, 42, 0.4));
        border-color: rgba(59, 130, 246, 0.4);
        box-shadow: 0 0 20px rgba(59, 130, 246, 0.1);
    }
    .flow-step { color: var(--primary); font-size: 0.75rem; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; margin-bottom: 10px; }
    .flow-name { color: #fff; font-weight: 600; margin-bottom: 8px; font-size: 1.05rem; }
    .flow-desc { color: var(--muted); font-size: 0.9rem; line-height: 1.5; font-weight: 300; }

    /* Containers and Inputs */
    [data-testid="stVerticalBlockBorderWrapper"], div[data-testid="stExpander"] {
        background: var(--surface) !important; border: 1px solid var(--border) !important; border-radius: 16px !important;
        backdrop-filter: blur(10px); padding: 24px !important; margin-bottom: 24px !important;
    }

    [data-testid="stTextInput"] > div,
    [data-testid="stTextArea"] > div > div,
    [data-testid="stSelectbox"] > div > div {
        background: rgba(0, 0, 0, 0.35) !important;
        border: 1px solid var(--border-strong) !important;
        border-radius: 10px !important;
        transition: border-color 0.2s ease;
    }

    [data-testid="stTextInput"] input,
    [data-testid="stTextArea"] textarea {
        background: transparent !important;
        color: var(--text) !important;
        -webkit-text-fill-color: var(--text) !important;
        caret-color: var(--text) !important;
        padding: 12px 16px !important;
    }
    [data-testid="stTextInput"] input::placeholder,
    [data-testid="stTextArea"] textarea::placeholder {
        color: var(--muted) !important;
        -webkit-text-fill-color: var(--muted) !important;
        opacity: 1 !important;
    }

    [data-testid="stTextInput"] > div:focus-within,
    [data-testid="stTextArea"] > div > div:focus-within,
    [data-testid="stSelectbox"] > div > div:focus-within {
        border-color: var(--primary) !important;
        box-shadow: 0 0 0 3px var(--primary-glow) !important;
    }

    [data-testid="stSelectbox"] * {
        color: var(--text) !important;
    }

    /* Hide password eye icon inside the input container to keep the field clean */
    [data-testid="stTextInput"] [data-baseweb="base-input"] svg {
        fill: var(--muted) !important;
    }

    /* Primary Buttons — always aligned to the start (left) of their container */
    .stButton > button {
        background: linear-gradient(135deg, var(--primary), var(--accent)) !important;
        color: #ffffff !important; border: none !important; border-radius: 10px !important;
        min-height: 3rem; font-weight: 600; font-size: 1.05rem; letter-spacing: 0.02em;
        box-shadow: 0 8px 20px rgba(59, 130, 246, 0.3) !important;
        transition: all 0.2s cubic-bezier(0.4, 0, 0.2, 1) !important;
    }
    .stButton > button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 12px 25px rgba(139, 92, 246, 0.4) !important;
        filter: brightness(1.1);
    }
    .stButton > button:active {
        transform: translateY(0) scale(0.98);
    }
    .stButton > button:disabled {
        background: rgba(255,255,255,0.05) !important; color: rgba(255,255,255,0.2) !important;
        box-shadow: none !important; transform: none; filter: none; border: 1px solid var(--border) !important;
    }

    /* Metrics */
    [data-testid="stMetric"] {
        background: var(--surface-soft); border: 1px solid var(--border); border-radius: 12px;
        padding: 20px; transition: transform 0.2s ease, border-color 0.2s ease;
    }
    [data-testid="stMetric"]:hover { transform: translateY(-3px); border-color: rgba(255,255,255,0.3); }

    /* Tabs */
    button[data-baseweb="tab"] {
        color: var(--muted) !important; font-weight: 500; font-size: 1.1rem; padding: 12px 24px !important;
        transition: color 0.2s ease;
    }
    button[data-baseweb="tab"]:hover { color: #fff !important; }
    button[data-baseweb="tab"][aria-selected="true"] {
        color: #fff !important; font-weight: 600; border-bottom: 3px solid var(--primary) !important;
    }

    div[data-testid="stDataFrame"] {
        border: 1px solid var(--border); border-radius: 12px; overflow: hidden;
    }

    /* Results markdown styling inside bordered containers */
    [data-testid="stMarkdownContainer"] h1 { font-size: 1.6rem; margin-top: 0.5rem; }
    [data-testid="stMarkdownContainer"] h2 { font-size: 1.25rem; margin-top: 1.25rem; }
    [data-testid="stMarkdownContainer"] h3 { font-size: 1.05rem; margin-top: 1rem; }
    [data-testid="stMarkdownContainer"] li { line-height: 1.55; }

    @media (max-width: 900px) {
        .block-container { padding: 1.5rem 1rem 3rem; }
        .hero { padding: 24px; }
        .hero-title { font-size: 2rem; }
        .flow-grid { grid-template-columns: 1fr; }
    }
</style>
        """,
        unsafe_allow_html=True,
    )


def render_header() -> None:
    st.markdown(
        """
<div class="hero">
    <div class="hero-title">QA AI Agent</div>
    <div class="hero-copy">Story review, use case drafting, and test case coverage workspace.</div>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_provider_status() -> None:
    status = get_provider_status()
    st.markdown(
        f"""
<div class="status-panel">
    <div class="status-dot"></div>
    <div>
        <div class="status-title">Provider Status</div>
        <div class="status-message">{status}</div>
    </div>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_agent_flow() -> None:
    title, description, criteria = get_story_values()
    has_story = bool(title or description or criteria)
    has_review = bool(st.session_state.get("review_result"))
    has_use_case = bool(st.session_state.get("use_case"))
    has_cases = bool(st.session_state.get("cases"))

    steps = [
        ("01", "Story Intake", "Capture title, description, and acceptance criteria.", has_story),
        ("02", "Review Agent", "Find gaps, risks, and missing product questions.", has_review),
        ("03", "Use Case Agent", "Convert story intent into a structured use case.", has_use_case),
        ("04", "Test Case Agent", "Generate smoke, functional, edge, regression, performance, and security cases.", has_cases),
        ("05", "Export / Publish", "Send the test suite to CSV or ClickUp.", has_cases),
    ]
    cards = "\n".join(
        f"""
<div class="flow-card {'active' if active else ''}">
    <div class="flow-step">{step}</div>
    <div class="flow-name">{name}</div>
    <div class="flow-desc">{description}</div>
</div>
        """.strip()
        for step, name, description, active in steps
    )

    st.markdown(
        f"""
<div class="agent-flow">
    <div class="agent-flow-title">Agent Flow</div>
    <div class="flow-grid">{cards}</div>
</div>
        """,
        unsafe_allow_html=True,
    )


def render_sidebar() -> tuple[str, str]:
    with st.sidebar:
        st.header("Configuration")
        sidebar_list_id = st.text_input(
            "ClickUp List ID or List URL",
            value=os.environ.get("CLICKUP_LIST_ID", ""),
            key="list_id",
        )
        sidebar_token = st.text_input(
            "ClickUp Token",
            value=os.environ.get("CLICKUP_API_TOKEN", ""),
            type="password",
            key="clickup_token",
        )
        sidebar_llm_key = st.text_input(
            "Gemini or OpenAI Key",
            value=os.environ.get("GEMINI_API_KEY", os.environ.get("OPENAI_API_KEY", "")),
            type="password",
            key="llm_key",
        )
        st.checkbox("Dry run", value=True, key="dry_run")

        if sidebar_token:
            os.environ["CLICKUP_API_TOKEN"] = sidebar_token
        if sidebar_list_id:
            os.environ["CLICKUP_LIST_ID"] = sidebar_list_id
        if sidebar_llm_key:
            if sidebar_llm_key.startswith("sk-"):
                os.environ["OPENAI_API_KEY"] = sidebar_llm_key
            else:
                os.environ["GEMINI_API_KEY"] = sidebar_llm_key

        list_preview_id = parse_clickup_list_id(sidebar_list_id)
        if sidebar_list_id:
            if list_preview_id:
                st.caption(f"Detected list ID: {list_preview_id}")
            else:
                st.caption("List ID could not be detected from this value.")

        with st.container(horizontal=True):
            if st.button("Validate ClickUp Connection"):
                result = fetch_clickup_list(sidebar_list_id, sidebar_token)
                if result["ok"]:
                    st.success(f"Connected to {result['name']}")
                else:
                    st.error(f"Connection failed: {result['error']}")

    return sidebar_list_id, sidebar_token


def get_story_values() -> tuple[str, str, str]:
    return (
        st.session_state.get("story_title", ""),
        st.session_state.get("story_description", ""),
        st.session_state.get("acceptance_criteria", ""),
    )


def build_full_story(title: str, description: str, criteria: str) -> str:
    return f"{title}\n\n{description}\n\nAcceptance Criteria:\n{criteria}"


def run_pipeline(title: str, description: str, criteria: str, coverage: str) -> None:
    full_story = build_full_story(title, description, criteria)
    progress_bar = st.progress(0)
    status_text = st.empty()

    status_text.markdown("Running review")
    progress_bar.progress(20)

    result = qa_workflow(
        title,
        description,
        criteria or full_story,
        coverage=coverage,
    )

    status_text.markdown("Building outputs")
    progress_bar.progress(65)

    st.session_state["review_result"] = result["review"]
    st.session_state["use_case"] = result["use_case"]
    st.session_state["cases"] = result["test_cases"]
    st.session_state["traceability_matrix"] = build_traceability_matrix(
        criteria or full_story,
        result["test_cases"],
    )

    progress_bar.progress(100)
    status_text.markdown("Pipeline complete")
    st.success("Pipeline completed.")


def render_workflow(sidebar_token: str) -> None:
    with st.container(border=True):
        st.markdown("## Story Intake")
        left, right = st.columns([0.9, 2.1], gap="large")

        with left:
            task_id = st.text_input("ClickUp Task ID or URL", key="task_id")
            task_preview_id = parse_clickup_task_id(task_id)
            if task_id and task_preview_id:
                st.caption(f"Detected task ID: {task_preview_id}")
            elif task_id:
                st.caption("Task ID could not be detected from this value.")

            with st.container(horizontal=True):
                if st.button("Fetch Story"):
                    if not task_id:
                        st.warning("Enter a ClickUp task first.")
                    else:
                        result = fetch_clickup_task(task_id, sidebar_token)
                        if result["ok"]:
                            st.session_state["story_title"] = result["name"]
                            st.session_state["story_description"] = result.get("description", "")
                            st.success(f"Fetched {result['name']}")
                        else:
                            st.error(f"Fetch failed: {result['error']}")

        with right:
            st.text_input(
                "Story Title",
                value=st.session_state.get("story_title", ""),
                key="story_title",
            )
            st.text_area(
                "Story Description",
                value=st.session_state.get("story_description", ""),
                height=130,
                key="story_description",
            )
            st.text_area(
                "Acceptance Criteria",
                value=st.session_state.get("acceptance_criteria", ""),
                height=110,
                key="acceptance_criteria",
            )

    with st.container(border=True):
        st.markdown("## Pipeline")
        title, description, criteria = get_story_values()
        coverage_col, action_col = st.columns([1.2, 1], gap="large")

        with coverage_col:
            coverage = st.selectbox(
                "Coverage",
                ["Basic", "Standard", "Comprehensive"],
                index=2,
                key="pipeline_coverage",
            )

        with action_col:
            st.caption("Run the full review → use case → test case pipeline.")
            with st.container(horizontal=True):
                run_full = st.button("Run Full Pipeline")

        if run_full:
            if not title or not description:
                st.error("Story title and description are required.")
            else:
                run_pipeline(title, description, criteria, coverage)

    with st.container(border=True):
        st.markdown("## Manual Actions")
        title, description, criteria = get_story_values()
        manual_review, manual_usecase, manual_cases = st.columns(3)

        with manual_review:
            st.caption("Review gaps, risks, and clarifying questions.")
            with st.container(horizontal=True):
                if st.button("Run Gap Analysis"):
                    if not title or not description:
                        st.warning("Story title and description are required.")
                    else:
                        full_story = build_full_story(title, description, criteria)
                        st.session_state["review_result"] = review_with_llm(
                            title,
                            full_story,
                            criteria,
                        )
                        st.success("Gap analysis ready.")

        with manual_usecase:
            st.caption("Structured use case with flows and actors.")
            with st.container(horizontal=True):
                if st.button("Generate Use Case"):
                    if not title or not description:
                        st.warning("Story title and description are required.")
                    else:
                        st.session_state["use_case"] = build_use_case_from_story(
                            title,
                            description,
                            criteria,
                        )
                        st.success("Use case ready.")

        with manual_cases:
            manual_coverage = st.selectbox(
                "Manual Coverage",
                ["Basic", "Standard", "Comprehensive"],
                index=1,
                key="manual_coverage",
            )
            with st.container(horizontal=True):
                if st.button("Generate Test Cases"):
                    if not title and not description:
                        st.warning("Story title or description is required.")
                    else:
                        criteria_source = criteria or f"{title}\n{description}"
                        cases = simple_testcases_from_criteria(
                            title or "Story",
                            criteria_source,
                            coverage=manual_coverage,
                        )
                        st.session_state["cases"] = cases
                        st.session_state["traceability_matrix"] = build_traceability_matrix(
                            criteria_source,
                            cases,
                        )
                        st.success(f"Generated {len(cases)} test cases.")


def render_results() -> None:
    review = st.session_state.get("review_result")
    use_case = st.session_state.get("use_case")
    cases = st.session_state.get("cases", [])

    if not review and not use_case and not cases:
        st.info("No generated results yet.")
        return

    if review:
        with st.container(border=True):
            st.markdown("## Gap Analysis")
            summary = review_gap_summary(review)
            if summary:
                st.caption(summary)
            st.markdown(review, unsafe_allow_html=False)

    if use_case:
        with st.container(border=True):
            st.markdown("## Use Case")
            st.markdown(use_case, unsafe_allow_html=False)

    if cases:
        with st.container(border=True):
            st.markdown(f"## Test Cases ({len(cases)} total)")
            summary = summarize_test_cases(cases)
            auto_count = summary["automation"].get("AUTOMATED", 0)
            partial_auto = summary["automation"].get("PARTIAL_AUTOMATION", 0)
            high_priority = summary["priorities"].get("P0", 0) + summary["priorities"].get("P1", 0)
            manual_count = summary["automation"].get("MANUAL", 0)

            metric_1, metric_2, metric_3, metric_4 = st.columns(4)
            metric_1.metric("Total", len(cases))
            metric_2.metric("Automated", f"{auto_count + partial_auto}/{len(cases)}")
            metric_3.metric("P0/P1", high_priority)
            metric_4.metric("Manual", manual_count)

            st.markdown("### Coverage By Type")
            type_counts = summary["types"]
            if type_counts:
                type_columns = st.columns(max(len(type_counts), 1))
                ordered_types = sorted(type_counts, key=lambda t: (-type_counts[t], t))
                for index, test_type in enumerate(ordered_types):
                    with type_columns[index]:
                        st.metric(test_type, type_counts[test_type])

            if st.session_state.get("traceability_matrix"):
                st.markdown("### Traceability")
                matrix = st.session_state["traceability_matrix"]
                st.dataframe(
                    matrix,
                    width="stretch",
                    hide_index=True,
                )
                covered = sum(1 for row in matrix if row.get("Coverage Count", 0) > 0)
                st.caption(f"{covered}/{len(matrix)} requirements linked to at least one test case.")

            st.markdown("### Detailed Cases")
            for index, case in enumerate(cases, 1):
                title = case.get("Test Case Title", "Untitled")
                tc_id = case.get("TC ID", f"TC-{index:03d}")
                with st.expander(f"{tc_id} - {title}", expanded=False):
                    meta_1, meta_2, meta_3, meta_4 = st.columns(4)
                    meta_1.write(f"Type: {case.get('Type', 'N/A')}")
                    meta_2.write(f"Priority: {case.get('Priority', 'N/A')}")
                    meta_3.write(f"Automation: {case.get('Automation Status', 'MANUAL')}")
                    meta_4.write("Status: Pending")

                    details_left, details_right = st.columns(2)
                    with details_left:
                        st.markdown("### Preconditions")
                        st.write(case.get("Pre-Condition", "N/A"))
                        st.markdown("### Test Data")
                        st.write(case.get("Test Data", "N/A"))
                    with details_right:
                        st.markdown("### Expected Result")
                        st.write(case.get("Expected Result", "N/A"))
                        st.markdown("### Reference")
                        st.write(case.get("Reference", "N/A") or "—")

                    st.markdown("### Test Steps")
                    st.write(case.get("Test Steps", "N/A"))

            export_col, _, _ = st.columns([1, 1, 1])
            with export_col:
                with st.container(horizontal=True):
                    if st.button("Export CSV"):
                        output_path = "generated_testcases.csv"
                        write_testcases_csv(cases, output_path)
                        st.success(f"Exported to {output_path}")


def render_publish() -> None:
    with st.container(border=True):
        st.markdown("## Publish To ClickUp")
        subtask_title = st.text_input(
            "Subtask Title",
            value="QA Test Suite - Manual Execution",
        )
        parent_task = st.text_input(
            "Parent Task ID",
            value=st.session_state.get("task_id", ""),
        )

        with st.container(horizontal=True):
            if st.button("Publish Approved Cases"):
                if st.session_state.get("dry_run"):
                    st.info("Dry run is enabled. Nothing was published.")
                    return

                if not parent_task:
                    st.warning("Parent Task ID is required.")
                    return

                content = "\n\n".join(
                    [
                        f"### {case['TC ID']}\n{case['Test Case Title']}\nExpected: {case['Expected Result']}"
                        for case in st.session_state.get("cases", [])
                    ]
                )
                response = create_clickup_subtask(parent_task, subtask_title, content)
                if response["ok"]:
                    st.success(f"Created subtask: {response.get('task_url', response.get('task_id', 'OK'))}")
                else:
                    st.error(f"Publish failed: {response['error']}")


apply_theme()
sidebar_list_id, sidebar_token = render_sidebar()
render_header()
render_provider_status()
render_agent_flow()

workflow_tab, results_tab, publish_tab = st.tabs(["Workflow", "Results", "Publish"])
with workflow_tab:
    render_workflow(sidebar_token)
with results_tab:
    render_results()
with publish_tab:
    render_publish()

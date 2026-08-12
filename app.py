import streamlit as st
import os
from dotenv import load_dotenv
from reviewer_agent import review_with_llm
from testcase_writer import simple_testcases_from_criteria, write_testcases_csv
from clickup_service import fetch_clickup_task, create_clickup_subtask

load_dotenv()

st.set_page_config(page_title="QA AI Agent", layout="wide")

st.title("QA AI Agent — Local Control UI")

with st.sidebar:
    st.header("Configuration")
    st.text_input("ClickUp List ID", value=os.environ.get("CLICKUP_LIST_ID", ""), key="list_id")
    st.text_input("ClickUp Token (hidden)", value="" if os.environ.get("CLICKUP_API_TOKEN") else "", type="password", key="clickup_token")
    st.text_input("Gemini/OpenAI Key (hidden)", value="" if os.environ.get("GEMINI_API_KEY") else "", type="password", key="llm_key")
    st.checkbox("Dry run (do not publish)", value=True, key="dry_run")

st.header("Fetch or Paste Story")
col1, col2 = st.columns([1, 3])
with col1:
    task_id = st.text_input("ClickUp Task ID", key="task_id")
    if st.button("Fetch Story"):
        if not task_id:
            st.warning("Enter a Task ID to fetch.")
        else:
            story = fetch_clickup_task(task_id)
            st.session_state["story"] = story
with col2:
    story = st.text_area("Story / Acceptance Criteria (editable)", value=st.session_state.get("story", ""), height=200, key="story_area")

st.header("Generate Test Cases")
coverage = st.selectbox("Coverage", ["Basic", "Standard", "Comprehensive"], index=1)
if st.button("Generate Test Cases"):
    if not st.session_state.get("story") and not story:
        st.warning("Provide a story / acceptance criteria first.")
    else:
        criteria = story or st.session_state.get("story")
        cases = simple_testcases_from_criteria("Story", criteria)
        st.session_state["cases"] = cases
        st.success(f"Generated {len(cases)} test cases (heuristic)")

if st.session_state.get("cases"):
    st.subheader("Generated Test Cases")
    for c in st.session_state["cases"]:
        with st.expander(f"{c['TC ID']} — {c['Test Case Title']}"):
            st.write(c)
    if st.button("Export CSV"):
        out = "generated_testcases.csv"
        write_testcases_csv(st.session_state["cases"], out)
        st.success(f"Wrote {out}")

st.header("Review Story")
if st.button("Run Review"):
    result = review_with_llm("Story", story or st.session_state.get("story", ""), "")
    st.text_area("Review Result", value=result, height=200)

st.header("Publish to ClickUp")
subtask_title = st.text_input("Subtask Title", value="QA Test Suite - Manual Execution")
if st.button("Publish Approved Cases"):
    if st.session_state.get("dry_run"):
        st.info("Dry run enabled — not publishing to ClickUp.")
    else:
        parent = task_id or st.text_input("Parent Task ID")
        if not parent:
            st.warning("Parent Task ID required to publish.")
        else:
            content = "\n\n".join([f"### {c['TC ID']}\n{c['Test Case Title']}\nExpected: {c['Expected Result']}" for c in st.session_state.get('cases',[])])
            resp = create_clickup_subtask(parent, subtask_title, content)
            st.success(resp)

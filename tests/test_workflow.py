import os

from qa_ai_workflow import qa_workflow, build_use_case_from_story
from reviewer_agent import heuristic_review, review_with_llm, get_provider_status
from testcase_writer import (
    build_traceability_matrix,
    simple_testcases_from_criteria,
    summarize_test_cases,
)
from usecase_writer import StoryUseCaseGenerator


# ---------------------------------------------------------------------------
# Pipeline
# ---------------------------------------------------------------------------

def test_qa_workflow_orders_review_then_use_case_then_test_cases():
    result = qa_workflow(
        "Reset password",
        "A user requests to reset their password from the login page.",
        "User requests reset; receives reset email; clicks reset link; sets new password; logs in",
    )

    assert list(result.keys()) == ["review", "use_case", "test_cases"]
    assert "gap" in result["review"].lower() or "issue" in result["review"].lower()
    assert "Use Case:" in result["use_case"]
    assert "Basic Flow" in result["use_case"]
    assert len(result["test_cases"]) >= 10
    assert any(tc["Type"] == "Functional" for tc in result["test_cases"])


def test_qa_workflow_without_description_still_returns_structured_output():
    result = qa_workflow(
        "Refresh dashboard",
        "",
        "User refreshes the dashboard; data updates",
        coverage="Basic",
    )

    assert result["review"]
    assert "Use Case:" in result["use_case"]
    assert all(tc["Type"] in {"Smoke", "Functional"} for tc in result["test_cases"])


# ---------------------------------------------------------------------------
# Coverage tiers
# ---------------------------------------------------------------------------

def test_coverage_levels_control_generated_test_types():
    criteria = "User requests reset; receives reset email; sets new password"

    basic = simple_testcases_from_criteria("Reset password", criteria, coverage="Basic")
    standard = simple_testcases_from_criteria("Reset password", criteria, coverage="Standard")
    comprehensive = simple_testcases_from_criteria("Reset password", criteria, coverage="Comprehensive")

    assert {tc["Type"] for tc in basic} == {"Smoke", "Functional"}
    assert "Performance" not in {tc["Type"] for tc in standard}
    assert "Usability" in {tc["Type"] for tc in standard}
    assert "Security" in {tc["Type"] for tc in comprehensive}
    assert "Compatibility" in {tc["Type"] for tc in comprehensive}
    assert len(basic) < len(standard) < len(comprehensive)


def test_comprehensive_includes_negative_functional_cases():
    cases = simple_testcases_from_criteria(
        "Reset password",
        "User requests reset; receives reset email",
        coverage="Comprehensive",
    )
    negative = [tc for tc in cases if tc["Test Case Title"].startswith("Negative:")]
    assert negative, "Comprehensive coverage should include negative-path functional tests"


def test_each_generated_case_has_required_fields():
    cases = simple_testcases_from_criteria(
        "Checkout",
        "User adds item; user pays; order confirmed",
        coverage="Comprehensive",
    )
    required = {
        "TC ID", "Module", "Type", "Priority", "Test Case Title",
        "Pre-Condition", "Test Steps", "Test Data", "Expected Result",
        "Automation Status",
    }
    for tc in cases:
        assert required.issubset(tc.keys())
        assert tc["TC ID"]
        assert tc["Test Case Title"]


def test_smoke_tests_always_include_primary_criterion():
    criteria = "User pays with a credit card"
    cases = simple_testcases_from_criteria("Checkout", criteria, coverage="Basic")
    smoke_titles = " ".join(tc["Test Case Title"] for tc in cases if tc["Type"] == "Smoke")
    assert "credit" in smoke_titles.lower()


def test_verbose_criteria_with_newlines_are_split_correctly():
    criteria = "User opens the app\nUser enters valid credentials\nUser sees the dashboard"
    cases = simple_testcases_from_criteria("Login", criteria, coverage="Basic")
    titles = " ".join(tc["Test Case Title"].lower() for tc in cases)
    assert "opens the app" in titles
    assert "valid credentials" in titles
    assert "sees the dashboard" in titles


def test_only_title_seed_generates_fallback_cases():
    cases = simple_testcases_from_criteria("Checkout", "", coverage="Basic")
    assert len(cases) >= 2
    assert all(tc["Module"] == "Checkout" for tc in cases)


# ---------------------------------------------------------------------------
# Traceability
# ---------------------------------------------------------------------------

def test_traceability_matrix_links_requirements_to_test_cases():
    criteria = "User requests reset; receives reset email"
    cases = simple_testcases_from_criteria("Reset password", criteria, coverage="Basic")

    matrix = build_traceability_matrix(criteria, cases)

    assert len(matrix) == 2
    assert all(row["Coverage Count"] > 0 for row in matrix)


def test_traceability_fuzzy_match_links_closely_related_criterion():
    criteria = "Submits the password reset request"
    cases = simple_testcases_from_criteria(
        "Reset password",
        "User submits the password reset request form",
        coverage="Basic",
    )
    matrix = build_traceability_matrix(criteria, cases)
    assert matrix[0]["Coverage Count"] > 0


def test_traceability_reports_zero_when_not_linked():
    criteria = "Admin exports the monthly audit report"
    cases = simple_testcases_from_criteria("Checkout", "User pays with Credit Card", coverage="Basic")
    matrix = build_traceability_matrix(criteria, cases)
    assert matrix[0]["Coverage Count"] == 0
    assert matrix[0]["Linked Test Cases"] == "No direct link"


# ---------------------------------------------------------------------------
# Use case generator
# ---------------------------------------------------------------------------

def test_use_case_derives_actor_and_flows_from_criteria():
    uc = StoryUseCaseGenerator(
        "Reset password",
        "A user requests to reset their password from the login page.",
        "User requests a reset email; clicks the reset link; creates a new password",
    )
    assert uc.primary_actor == "User"
    assert len(uc.basic_flow) == 3
    assert all("request" not in step.lower() or "reset" in step.lower() for step in uc.basic_flow)
    assert len(uc.alternate_flows) >= 3
    assert any("validation" in flow.lower() for flow in uc.alternate_flows)


def test_use_case_without_criteria_uses_fallback_steps():
    uc = StoryUseCaseGenerator("Cancel subscription", "User cancels their plan.")
    assert len(uc.basic_flow) == 3
    assert uc.primary_actor == "User"
    assert "Basic Flow" in uc.to_markdown()
    assert "Cancel subscription" in uc.to_markdown()


def test_build_use_case_from_story_is_structured_markdown():
    text = build_use_case_from_story(
        "Refund order",
        "A customer requests a refund.",
        "Customer creates refund request; admin approves refund",
    )
    assert "## Use Case: Refund order" in text
    assert "**Actor:**" in text
    assert "**Basic Flow**" in text
    assert "**Alternate Flows**" in text
    assert "**Postconditions**" in text


# ---------------------------------------------------------------------------
# Reviewer
# ---------------------------------------------------------------------------

def test_heuristic_review_returns_sectioned_findings():
    sections = heuristic_review("Login", "A user logs in to the portal.", "User enters credentials")
    assert set(sections.keys()) == {
        "Summary", "Flow Gaps and Risks", "Missing Requirements / Ambiguities",
        "Clarifying Questions for Product Owner", "Recommended Acceptance Criteria Improvements",
    }
    all_findings = sections["Flow Gaps and Risks"] + sections["Recommended Acceptance Criteria Improvements"]
    assert all_findings


def test_heuristic_review_notes_missing_auth_for_sensitive_story():
    sections = heuristic_review("Pay bill", "A user pays an outstanding bill online.", "")
    missing = " ".join(sections["Missing Requirements / Ambiguities"]).lower()
    assert "acceptance criteria" in missing


def test_review_with_llm_falls_back_to_structured_report_without_keys():
    for var in ("GEMINI_API_KEY", "OPENAI_API_KEY", "OPENROUTER_API_KEY"):
        os.environ.pop(var, None)

    report = review_with_llm(
        "Track package",
        "A user tracks their package using a tracking number.",
        "User enters tracking number; system shows delivery status",
    )
    assert "# Gap Analysis" in report
    assert "## Summary" in report
    assert "## Flow Gaps and Risks" in report
    assert "## Clarifying Questions for Product Owner" in report


def test_get_provider_status_mentions_fallback():
    for var in ("GEMINI_API_KEY", "OPENAI_API_KEY", "OPENROUTER_API_KEY"):
        os.environ.pop(var, None)
    status = get_provider_status()
    assert "heuristic" in status.lower()


def test_review_gap_summary_returns_plain_text():
    from reviewer_agent import review_gap_summary

    report = "# Gap Analysis — Login\n## Summary\nStory is short.\n## Flow Gaps and Risks\n- No errors defined."
    summary = review_gap_summary(report)
    assert summary
    assert "#" not in summary
    assert "Story is short." in summary


# ---------------------------------------------------------------------------
# Summary helper
# ---------------------------------------------------------------------------

def test_summarize_test_cases_groups_types_and_priorities():
    cases = simple_testcases_from_criteria(
        "Register",
        "User registers with email; user verifies email",
        coverage="Standard",
    )
    summary = summarize_test_cases(cases)
    assert summary["types"]["Functional"] >= 2
    assert summary["types"]["Smoke"] >= 1
    assert summary["priorities"]["P0"] >= 1
    assert summary["automation"]["MANUAL"] >= 1

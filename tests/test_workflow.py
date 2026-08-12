from qa_ai_workflow import qa_workflow
from testcase_writer import build_traceability_matrix, simple_testcases_from_criteria


def test_qa_workflow_orders_review_then_use_case_then_test_cases():
    result = qa_workflow(
        "Reset password",
        "A user requests to reset their password from the login page.",
        "User requests reset; receives reset email; clicks reset link; sets new password; logs in",
    )

    assert list(result.keys()) == ["review", "use_case", "test_cases"]
    assert "gap" in result["review"].lower() or "issue" in result["review"].lower()
    assert "Use Case:" in result["use_case"]
    assert "Basic Flow:" in result["use_case"]
    assert len(result["test_cases"]) >= 3
    assert any(tc["Type"] == "Functional" for tc in result["test_cases"])


def test_coverage_levels_control_generated_test_types():
    criteria = "User requests reset; receives reset email; sets new password"

    basic = simple_testcases_from_criteria("Reset password", criteria, coverage="Basic")
    standard = simple_testcases_from_criteria("Reset password", criteria, coverage="Standard")
    comprehensive = simple_testcases_from_criteria("Reset password", criteria, coverage="Comprehensive")

    assert {tc["Type"] for tc in basic} == {"Smoke", "Functional"}
    assert "Performance" not in {tc["Type"] for tc in standard}
    assert "Security" in {tc["Type"] for tc in comprehensive}
    assert len(basic) < len(standard) < len(comprehensive)


def test_traceability_matrix_links_requirements_to_test_cases():
    criteria = "User requests reset; receives reset email"
    cases = simple_testcases_from_criteria("Reset password", criteria, coverage="Basic")

    matrix = build_traceability_matrix(criteria, cases)

    assert len(matrix) == 2
    assert all(row["Coverage Count"] > 0 for row in matrix)

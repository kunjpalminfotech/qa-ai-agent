from __future__ import annotations

from typing import Any, Dict, List

from reviewer_agent import review_with_llm
from testcase_writer import simple_testcases_from_criteria
from usecase_writer import generate_use_case


def _split_criteria(criteria: str) -> List[str]:
    if not criteria:
        return []
    cleaned = criteria.replace("\n", ";").replace("|", ";")
    return [part.strip() for part in cleaned.split(";") if part.strip()]


def build_use_case_from_story(title: str, description: str, criteria: str) -> str:
    steps = _split_criteria(criteria)
    if not steps:
        steps = [
            "User initiates the primary action",
            "System validates the request",
            "System completes the requested flow and provides feedback",
        ]

    return generate_use_case(
        title=title,
        actor="Primary Actor",
        description=description or "User performs the target business flow.",
        preconditions="User has valid access to the relevant entry point and required data is available.",
        postconditions="The requested outcome is completed, confirmed, or the user is directed to a safe recovery path.",
        basic_flow=steps,
        alt_flows=[
            "System rejects the action due to validation or authorization rules.",
            "System recovers gracefully and offers a next step for the user.",
        ],
    )


def qa_workflow(
    story_title: str,
    story_description: str,
    criteria: str,
    coverage: str = "Comprehensive",
) -> Dict[str, Any]:
    review = review_with_llm(story_title, story_description, criteria)
    use_case = build_use_case_from_story(story_title, story_description, criteria)
    test_cases = simple_testcases_from_criteria(story_title, criteria, coverage=coverage)
    return {
        "review": review,
        "use_case": use_case,
        "test_cases": test_cases,
    }

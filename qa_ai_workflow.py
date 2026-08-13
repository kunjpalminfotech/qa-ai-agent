from __future__ import annotations

from typing import Any, Dict, List

from reviewer_agent import review_with_llm
from testcase_writer import simple_testcases_from_criteria
from usecase_writer import build_use_case_from_story_llm


def _split_criteria(criteria: str) -> List[str]:
    if not criteria:
        return []
    cleaned = criteria.replace("\n", ";").replace("|", ";")
    return [part.strip() for part in cleaned.split(";") if part.strip()]


def build_use_case_from_story(title: str, description: str, criteria: str) -> str:
    """Generate a structured use case, using an LLM when a provider is available."""
    return build_use_case_from_story_llm(title, description, criteria)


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

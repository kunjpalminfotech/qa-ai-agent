"""Test case generator with tiered, story-aware coverage.

Coverage tiers:
- Basic:           smoke + functional (happy + verify)
- Standard:        + edge cases, regression, usability
- Comprehensive:   + performance, security, compatibility, negative functional
"""

import csv
import re
from typing import Dict, List

TC_HEADERS = [
    "TC ID",
    "Module",
    "Type",
    "Priority",
    "Test Case Title",
    "Pre-Condition",
    "Test Steps",
    "Test Data",
    "Expected Result",
    "Actual Result",
    "Status",
    "Automation Status",
    "Comments",
    "Reference",
]

_EDGE_SCENARIOS = [
    ("Empty/Null Input", "empty or null value"),
    ("Maximum Boundary", "maximum allowed value"),
    ("Minimum Boundary", "minimum allowed value"),
    ("Special Characters", "special characters and unusual encoding"),
    ("Whitespace Handling", "leading/trailing whitespace"),
    ("Duplicate Submission", "submitting the same request twice in a row"),
]

_SECURITY_SCENARIOS = [
    ("XSS Prevention", "script injection payload"),
    ("SQL Injection", "malicious SQL in user input"),
    ("Authentication Bypass", "request without a valid session"),
    ("Authorization Escalation", "request with lower-privilege role"),
    ("Payload Size Abuse", "oversized payload beyond limits"),
]

_USABILITY_SCENARIOS = [
    ("Navigation clarity", "A new user can locate and start the flow without guidance."),
    ("Inline help and feedback", "The UI explains validation failures and next steps."),
    ("Keyboard accessibility", "The entire flow is operable via keyboard only."),
]

_COMPATIBILITY_SCENARIOS = [
    ("Desktop browser", "Chrome latest on Windows/macOS"),
    ("Mobile browser", "Safari/Chrome on a 390px viewport"),
    ("Tablet viewport", "768px width layout integrity"),
    ("Legacy browser", "Two major versions back, graceful degradation"),
]


def generate_testcase_id(index: int, test_type: str = "FUNC") -> str:
    """Generate test case ID with type prefix."""
    type_map = {
        "Smoke": "SMK",
        "Functional": "FUNC",
        "Edge Case": "EDGE",
        "Regression": "REG",
        "Performance": "PERF",
        "Security": "SEC",
        "Usability": "UX",
        "Compatibility": "COMP",
    }
    prefix = type_map.get(test_type, "TC")
    return f"{prefix}-{index:03d}"


def _base_case(
    test_type: str,
    story_title: str,
    title: str,
    priority: str,
    pre_condition: str,
    steps: str,
    test_data: str,
    expected: str,
    automation: str,
    comments: str,
    reference: str = "",
    case_id: int | None = None,
) -> Dict:
    return {
        "TC ID": generate_testcase_id(case_id if case_id is not None else 0, test_type),
        "Module": story_title,
        "Type": test_type,
        "Priority": priority,
        "Test Case Title": title,
        "Pre-Condition": pre_condition,
        "Test Steps": steps,
        "Test Data": test_data,
        "Expected Result": expected,
        "Actual Result": "",
        "Status": "",
        "Automation Status": automation,
        "Comments": comments,
        "Reference": reference,
    }


def _primary_pre_condition(story_title: str) -> str:
    return f"System is accessible; user is logged in with rights to use '{story_title or 'the feature'}'"


def _parse_verb(step: str) -> str:
    """Return a present-tense verb phrase for a criterion, or a generic verb."""
    lowered = step.strip().lower()
    # Strip common leading clause fragments
    for prefix in ("user can ", "user should be able to ", "the system can ",
                   "user requests ", "the user can ", "system should ",
                   "user should ", "allow user to ", "users can "):
        if lowered.startswith(prefix):
            return step.strip()[len(prefix):] or step.strip()
    first = re.split(r"\s+", step.strip(), maxsplit=1)
    if len(first) >= 2 and first[0].lower() in ("when", "the", "a", "an", "then"):
        return first[1]
    return step.strip()


def generate_smoke_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate quick end-to-end sanity checks for the story's main flow."""
    cases = []
    primary = criteria_parts[0] if criteria_parts else "the primary action"
    primary_for_title = _parse_verb(primary)[:80]
    scenarios = [
        (
            "Core flow smoke",
            f"Complete the primary flow: {primary}.",
            f"Smoke: {primary_for_title} completes end to end",
            "AUTOMATED",
        ),
        (
            "Navigation smoke",
            "Open the feature entry point and confirm it renders.",
            f"Smoke: open entry point for {primary_for_title}",
            "MANUAL",
        ),
    ]
    for i, (title, step_extra, case_title, automation) in enumerate(scenarios, start=1):
        cases.append(
            _base_case(
                "Smoke",
                story_title,
                case_title,
                "P0",
                _primary_pre_condition(story_title),
                f"1. Navigate to feature\n2. {step_extra}\n3. Verify success state",
                "Valid standard data",
                f"{primary} completes without errors",
                automation,
                "Quick sanity check to gate the build",
                case_id=i,
            )
        )
    return cases


def generate_functional_tests(criteria_parts: List[str], story_title: str, coverage: str = "Comprehensive") -> List[Dict]:
    """Generate happy-path and verification functional tests per criterion."""
    cases = []
    comprehensive = (coverage or "").strip().lower() == "comprehensive"
    automation_verify = "PARTIAL_AUTOMATION" if comprehensive else "AUTOMATED"

    for i, part in enumerate(criteria_parts, start=1):
        verb = _parse_verb(part)
        cases.append(
            _base_case(
                "Functional",
                story_title,
                f"Verify: {part}",
                "P1",
                "System in initial state; valid user context",
                f"1. Initiate: {verb}\n2. Provide valid inputs\n3. Verify the outcome matches the criterion\n4. Confirm the resulting state change",
                "Valid, representative data",
                f"{part} completes successfully with the expected state",
                "AUTOMATED",
                "Happy path for the acceptance criterion",
                case_id=(i * 2) - 1,
            )
        )
        cases.append(
            _base_case(
                "Functional",
                story_title,
                f"Verify outcome persistence: {part}",
                "P2",
                "Feature used once; state saved",
                f"1. Complete: {verb}\n2. Leave the flow and return\n3. Confirm the state persisted\n4. Reload the page and re-check",
                "Valid data with a prior successful run",
                f"The outcome of '{part}' persists across sessions and reloads",
                automation_verify,
                "Confirms state durability, not just a single-run success",
                case_id=i * 2,
            )
        )

    if comprehensive:
        for i, part in enumerate(criteria_parts, start=1):
            negated = re.sub(r"\b(can|shall|should|must)\b", "cannot", part, flags=re.IGNORECASE)
            if negated == part:
                negated = f"Prevent invalid execution of: {_parse_verb(part)}"
            cases.append(
                _base_case(
                    "Functional",
                    story_title,
                    f"Negative: {negated}",
                    "P2",
                    "System ready; inputs available",
                    f"1. Attempt: {_parse_verb(part)} with invalid or unauthorized input\n2. Submit the action\n3. Verify the system rejects it safely",
                    "Invalid, missing, or unauthorized input",
                    f"The system rejects the action with a clear error and no partial state change for '{part}'",
                    "MANUAL",
                    "Negative path proving the criterion is enforced, not assumed",
                    case_id=1000 + i,
                )
            )

    return cases


def generate_edge_case_tests(criteria_parts: List[str], story_title: str, coverage: str = "Comprehensive") -> List[Dict]:
    """Generate boundary and robustness tests for the first few criteria."""
    criteria_slice = criteria_parts[:3] if (coverage or "").strip().lower() == "comprehensive" else criteria_parts[:2]
    automation = "PARTIAL_AUTOMATION" if (coverage or "").strip().lower() == "comprehensive" else "AUTOMATED"
    cases = []
    idx = 1
    for scenario_name, scenario_desc in _EDGE_SCENARIOS:
        for part in criteria_slice:
            cases.append(
                _base_case(
                    "Edge Case",
                    story_title,
                    f"Edge: {scenario_name} — {_parse_verb(part)}",
                    "P2",
                    "System ready; edge case setup complete",
                    f"1. Prepare input with {scenario_desc}\n2. Execute {_parse_verb(part)}\n3. Observe system behavior",
                    f"Boundary data: {scenario_desc}",
                    "System handles the input gracefully with a clear message or safe fallback",
                    automation,
                    f"Boundary/robustness validation: {scenario_name}",
                    case_id=idx,
                )
            )
            idx += 1
    return cases


def generate_regression_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate regression coverage so the story's behavior is not broken by later changes."""
    criteria_slice = criteria_parts[:2] or ["the feature behavior"]
    cases = []
    for i, part in enumerate(criteria_slice, start=1):
        cases.append(
            _base_case(
                "Regression",
                story_title,
                f"Regression: {part} still works after changes",
                "P1",
                "Previous version passed; new changes deployed to the same area",
                f"1. Re-run the flow: {_parse_verb(part)}\n2. Exercise it with legacy and edge data\n3. Confirm no side effects on adjacent screens",
                "Historical/legacy data plus edge inputs",
                f"'{part}' behaves as before with no new failures or regressions",
                "AUTOMATED",
                "Protects adjacent behavior from new changes",
                "Regression suite",
                case_id=i,
            )
        )
    return cases


def generate_performance_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate performance and load validation."""
    criteria_slice = criteria_parts[:2] or ["the primary flow"]
    cases = []
    for i, part in enumerate(criteria_slice, start=1):
        cases.append(
            _base_case(
                "Performance",
                story_title,
                f"Performance: {_parse_verb(part)} under load",
                "P2",
                "Load environment with baseline established; metrics collection on",
                f"1. Run {_parse_verb(part)} with 50 concurrent users\n2. Measure response time and throughput\n3. Check CPU/memory and database contention",
                "High-volume, realistic data set",
                f"Response within SLA (<2s p95); no timeout or resource exhaustion for '{part}'",
                "AUTOMATED",
                "Validates the story survives realistic concurrency",
                "SLA: <2s p95 response",
                case_id=i,
            )
        )
    return cases


def generate_security_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate security-focused adversarial tests."""
    criteria_slice = criteria_parts[:1] or ["the feature"]
    cases = []
    for i, (scenario_name, payload) in enumerate(_SECURITY_SCENARIOS, start=1):
        target = _parse_verb(criteria_slice[0])
        cases.append(
            _base_case(
                "Security",
                story_title,
                f"Security: {scenario_name} on {target}",
                "P0",
                "Security test environment; attack vectors prepared",
                f"1. Attempt {payload}\n2. Submit it to {target}\n3. Verify the protection mechanism blocks it",
                f"Malicious payload: {payload}",
                "Attack blocked; no data exposure, no execution, clear error to the user",
                "MANUAL",
                f"Adversarial validation: {scenario_name}",
                "OWASP Top 10",
                case_id=i,
            )
        )
    return cases


def generate_usability_tests(story_title: str) -> List[Dict]:
    """Generate human-centered UX checks (comprehensive tier)."""
    cases = []
    for i, (title, step) in enumerate(_USABILITY_SCENARIOS, start=1):
        cases.append(
            _base_case(
                "Usability",
                story_title,
                f"Usability: {title}",
                "P2",
                "Feature deployed; a fresh user session available",
                f"1. Open the feature as a first-time user\n2. {step}\n3. Record time-to-completion and confusion points",
                "Realistic user persona data",
                "A first-time user completes the flow without assistance and understands each step",
                "MANUAL",
                "Human-centered quality check",
                "WCAG 2.1 AA",
                case_id=i,
            )
        )
    return cases


def generate_compatibility_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate cross-environment checks (comprehensive tier)."""
    criteria_slice = criteria_parts[:2] or ["the feature"]
    cases = []
    idx = 1
    for scenario_name, env in _COMPATIBILITY_SCENARIOS:
        for part in criteria_slice:
            cases.append(
                _base_case(
                    "Compatibility",
                    story_title,
                    f"Compatibility: {scenario_name} — {_parse_verb(part)}",
                    "P2",
                    f"Testing on {env}; feature available",
                    f"1. Launch on {env}\n2. Execute {_parse_verb(part)}\n3. Verify layout, behavior, and error states render correctly",
                    "Cross-environment standard data",
                    f"'{part}' works correctly on {env} with no layout or behavior breakage",
                    "AUTOMATED",
                    "Cross-environment integrity check",
                    "Browser matrix",
                    case_id=idx,
                )
            )
            idx += 1
    return cases


def _parse_criteria(criteria: str) -> List[str]:
    cleaned = re.sub(r"[\n;|]+", ";", criteria or "")
    cleaned = re.sub(r"\s[-*]\s+", ";", cleaned)
    return [
        c.strip(" -\t")
        for c in cleaned.split(";")
        if c.strip(" -\t") and len(c.strip()) > 3
    ]


def simple_testcases_from_criteria(
    story_title: str,
    criteria: str,
    coverage: str = "Comprehensive",
) -> List[Dict]:
    """Generate test cases from acceptance criteria at the requested coverage level."""
    criteria_parts = _parse_criteria(criteria)
    if not criteria_parts:
        criteria_parts = ["Feature verification"]

    coverage_key = (coverage or "Comprehensive").strip().lower()

    all_cases: List[Dict] = []
    all_cases.extend(generate_smoke_tests(criteria_parts, story_title))
    all_cases.extend(
        generate_functional_tests(criteria_parts, story_title, coverage=coverage_key)
    )

    if coverage_key == "basic":
        return all_cases

    all_cases.extend(generate_edge_case_tests(criteria_parts, story_title, coverage=coverage_key))
    all_cases.extend(generate_regression_tests(criteria_parts, story_title))
    all_cases.extend(generate_usability_tests(story_title))

    if coverage_key == "standard":
        return all_cases

    all_cases.extend(generate_performance_tests(criteria_parts, story_title))
    all_cases.extend(generate_security_tests(criteria_parts, story_title))
    all_cases.extend(generate_compatibility_tests(criteria_parts, story_title))

    return all_cases


def summarize_test_cases(cases: List[Dict]) -> Dict[str, Dict[str, int]]:
    """Return grouped test case counts for dashboard metrics."""
    summary = {"types": {}, "priorities": {}, "automation": {}}
    for case in cases:
        test_type = case.get("Type", "Unknown")
        priority = case.get("Priority", "N/A")
        automation = case.get("Automation Status", "N/A")
        summary["types"][test_type] = summary["types"].get(test_type, 0) + 1
        summary["priorities"][priority] = summary["priorities"].get(priority, 0) + 1
        summary["automation"][automation] = summary["automation"].get(automation, 0) + 1
    return summary


def _case_text(case: Dict) -> str:
    return " ".join(
        str(case.get(field, ""))
        for field in ("Test Case Title", "Test Steps", "Expected Result", "Test Data")
    ).lower()


def _criterion_tokens(criterion: str) -> List[str]:
    """Meaningful tokens (words of length > 3, excluding stopwords) used for fuzzy linking."""
    stopwords = {"with", "from", "that", "this", "have", "will", "when", "then",
                 "user", "using", "into", "after", "before", "should", "being"}
    return [
        w for w in re.findall(r"[a-z0-9]{4,}", criterion.lower())
        if w not in stopwords
    ]


def _matches_criterion(criterion: str, case: Dict) -> bool:
    """True if the criterion is literally contained or shares meaningful tokens with the case."""
    lowered = criterion.lower()
    text = _case_text(case)
    if lowered in text or any(len(token) > 8 and token in text for token in _criterion_tokens(criterion)):
        return True
    tokens = _criterion_tokens(criterion)
    if not tokens:
        return False
    matches = sum(1 for token in tokens if token in text)
    return matches >= max(1, len(tokens) // 2)


def build_traceability_matrix(criteria: str, cases: List[Dict]) -> List[Dict]:
    """Map each acceptance criterion to related generated test cases.

    Linking is literal when the criterion text appears in a case, and falls back
    to a keyword-overlap match so real coverage is never reported as zero.
    """
    criteria_parts = _parse_criteria(criteria)
    if not criteria_parts:
        criteria_parts = ["Feature verification"]

    matrix = []
    for criterion in criteria_parts:
        linked_cases = [
            case["TC ID"]
            for case in cases
            if _matches_criterion(criterion, case)
        ]
        matrix.append(
            {
                "Requirement": criterion,
                "Linked Test Cases": ", ".join(linked_cases) if linked_cases else "No direct link",
                "Coverage Count": len(linked_cases),
            }
        )
    return matrix


def write_testcases_csv(cases: List[Dict], out_path: str) -> None:
    """Write test cases to CSV file with proper formatting."""
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=TC_HEADERS)
        writer.writeheader()
        for c in cases:
            row = {}
            for header in TC_HEADERS:
                row[header] = c.get(header, "")
            writer.writerow(row)
    print(f"Successfully wrote {len(cases)} test cases to {out_path}")

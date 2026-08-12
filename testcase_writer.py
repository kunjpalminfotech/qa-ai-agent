import csv
import re
from typing import List, Dict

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

def generate_testcase_id(index: int, test_type: str = "FUNC") -> str:
    """Generate test case ID with type prefix."""
    type_map = {
        "Smoke": "SMK",
        "Functional": "FUNC",
        "Edge Case": "EDGE",
        "Regression": "REG",
        "Performance": "PERF",
        "Security": "SEC",
    }
    prefix = type_map.get(test_type, "TC")
    return f"{prefix}-{index:03d}"

def generate_smoke_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate quick sanity check test cases."""
    cases = []
    for i, part in enumerate(criteria_parts[:2], start=1):  # Smoke tests are minimal
        tc = {
            "TC ID": generate_testcase_id(i, "Smoke"),
            "Module": story_title,
            "Type": "Smoke",
            "Priority": "P0",
            "Test Case Title": f"Smoke: Basic {part} validation",
            "Pre-Condition": "System is accessible; user is logged in",
            "Test Steps": f"1. Navigate to feature\n2. Execute: {part}\n3. Verify success state",
            "Test Data": "Valid standard data",
            "Expected Result": f"{part} completes without errors",
            "Actual Result": "",
            "Status": "",
            "Automation Status": "AUTOMATED",
            "Comments": "Quick sanity check",
            "Reference": "",
        }
        cases.append(tc)
    return cases

def generate_functional_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate comprehensive functional test cases."""
    cases = []
    for i, part in enumerate(criteria_parts, start=1):
        tc = {
            "TC ID": generate_testcase_id(i, "Functional"),
            "Module": story_title,
            "Type": "Functional",
            "Priority": "P1",
            "Test Case Title": f"Verify: {part}",
            "Pre-Condition": "System in initial state; valid user context",
            "Test Steps": f"1. Initiate {part}\n2. Provide valid inputs\n3. Verify outcome\n4. Confirm state change",
            "Test Data": "Valid, representative data",
            "Expected Result": f"{part} completes successfully with expected state",
            "Actual Result": "",
            "Status": "",
            "Automation Status": "AUTOMATED",
            "Comments": "Core functionality coverage",
            "Reference": "",
        }
        cases.append(tc)
    return cases

def generate_edge_case_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate edge case and boundary condition tests."""
    edge_scenarios = [
        ("Empty/Null Input", "empty or null value"),
        ("Maximum Boundary", "maximum allowed value"),
        ("Minimum Boundary", "minimum allowed value"),
        ("Special Characters", "special characters or encoding"),
        ("Whitespace Handling", "leading/trailing whitespace"),
    ]
    
    cases = []
    idx = 1
    for scenario_name, scenario_desc in edge_scenarios:
        for part in criteria_parts[:2]:  # Limit edge cases to first 2 criteria
            tc = {
                "TC ID": generate_testcase_id(idx, "Edge Case"),
                "Module": story_title,
                "Type": "Edge Case",
                "Priority": "P2",
                "Test Case Title": f"Edge: {scenario_name} - {part}",
                "Pre-Condition": "System ready; edge case setup complete",
                "Test Steps": f"1. Prepare test with {scenario_desc}\n2. Execute {part}\n3. Observe behavior",
                "Test Data": f"Edge case: {scenario_desc}",
                "Expected Result": f"System handles gracefully; error message or fallback provided",
                "Actual Result": "",
                "Status": "",
                "Automation Status": "AUTOMATED",
                "Comments": f"Boundary testing for {scenario_name}",
                "Reference": "",
            }
            cases.append(tc)
            idx += 1
    return cases

def generate_regression_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate regression test cases to prevent feature breakage."""
    cases = []
    for i, part in enumerate(criteria_parts[:1], start=1):
        tc = {
            "TC ID": generate_testcase_id(i, "Regression"),
            "Module": story_title,
            "Type": "Regression",
            "Priority": "P1",
            "Test Case Title": f"Regression: {part} not broken by changes",
            "Pre-Condition": "Previous version working; new changes deployed",
            "Test Steps": f"1. Execute {part} with legacy data\n2. Verify backward compatibility\n3. Confirm no side effects",
            "Test Data": "Historical/legacy data",
            "Expected Result": f"{part} works as before; no new failures introduced",
            "Actual Result": "",
            "Status": "",
            "Automation Status": "AUTOMATED",
            "Comments": "Prevent feature regression",
            "Reference": "",
        }
        cases.append(tc)
    return cases

def generate_performance_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate performance and load test cases."""
    cases = []
    for i, part in enumerate(criteria_parts[:1], start=1):
        tc = {
            "TC ID": generate_testcase_id(i, "Performance"),
            "Module": story_title,
            "Type": "Performance",
            "Priority": "P2",
            "Test Case Title": f"Performance: {part} under load",
            "Pre-Condition": "Load testing environment; baseline established",
            "Test Steps": f"1. Execute {part} with concurrent users (50+)\n2. Monitor response time\n3. Check resource usage",
            "Test Data": "High-volume realistic data",
            "Expected Result": f"{part} completes within SLA (<2s); CPU/Memory within limits",
            "Actual Result": "",
            "Status": "",
            "Automation Status": "AUTOMATED",
            "Comments": "Performance and load validation",
            "Reference": "SLA: <2s response time",
        }
        cases.append(tc)
    return cases

def generate_security_tests(criteria_parts: List[str], story_title: str) -> List[Dict]:
    """Generate security-focused test cases."""
    security_scenarios = [
        ("XSS Prevention", "script injection attack"),
        ("SQL Injection", "malicious SQL in input"),
        ("Authentication", "unauthorized access attempt"),
        ("Authorization", "privilege escalation attempt"),
    ]
    
    cases = []
    idx = 1
    for scenario_name, scenario_desc in security_scenarios:
        for part in criteria_parts[:1]:
            tc = {
                "TC ID": generate_testcase_id(idx, "Security"),
                "Module": story_title,
                "Type": "Security",
                "Priority": "P0",
                "Test Case Title": f"Security: {scenario_name} in {part}",
                "Pre-Condition": "Security testing environment; attack vectors prepared",
                "Test Steps": f"1. Attempt {scenario_desc}\n2. Submit malicious input to {part}\n3. Verify protection mechanism",
                "Test Data": "Malicious payload: {scenario_desc}",
                "Expected Result": f"Attack blocked; no code execution; appropriate error message",
                "Actual Result": "",
                "Status": "",
                "Automation Status": "MANUAL",
                "Comments": f"Security validation for {scenario_name}",
                "Reference": "OWASP Top 10",
            }
            cases.append(tc)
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
    # Parse criteria into individual items
    criteria_parts = _parse_criteria(criteria)
    
    if not criteria_parts:
        criteria_parts = ["Feature verification"]
    
    coverage_key = (coverage or "Comprehensive").strip().lower()

    all_cases = []
    all_cases.extend(generate_smoke_tests(criteria_parts, story_title))
    all_cases.extend(generate_functional_tests(criteria_parts, story_title))

    if coverage_key == "basic":
        return all_cases

    all_cases.extend(generate_edge_case_tests(criteria_parts, story_title))
    all_cases.extend(generate_regression_tests(criteria_parts, story_title))

    if coverage_key == "standard":
        return all_cases

    all_cases.extend(generate_performance_tests(criteria_parts, story_title))
    all_cases.extend(generate_security_tests(criteria_parts, story_title))
    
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


def build_traceability_matrix(criteria: str, cases: List[Dict]) -> List[Dict]:
    """Map each acceptance criterion to related generated test cases."""
    criteria_parts = _parse_criteria(criteria)
    if not criteria_parts:
        criteria_parts = ["Feature verification"]

    matrix = []
    for criterion in criteria_parts:
        needle = criterion.lower()
        linked_cases = [
            case["TC ID"]
            for case in cases
            if needle
            in f"{case.get('Test Case Title', '')} {case.get('Test Steps', '')} {case.get('Expected Result', '')}".lower()
        ]
        matrix.append(
            {
                "Requirement": criterion,
                "Linked Test Cases": ", ".join(linked_cases) if linked_cases else "No direct link",
                "Coverage Count": len(linked_cases),
            }
        )
    return matrix

def write_testcases_csv(cases: List[Dict], out_path: str):
    """Write test cases to CSV file with proper formatting."""
    with open(out_path, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=TC_HEADERS)
        writer.writeheader()
        for c in cases:
            row = {}
            for header in TC_HEADERS:
                row[header] = c.get(header, "")
            writer.writerow(row)
    print(f"✅ Wrote {len(cases)} test cases to {out_path}")

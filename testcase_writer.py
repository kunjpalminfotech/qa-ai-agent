import csv
from typing import List, Dict

TC_HEADERS = [
    "TC ID",
    "Module",
    "Test Case Title",
    "Pre-Condition",
    "Steps",
    "Test Data",
    "Expected Result",
    "Actual Result",
    "Result",
    "Type",
    "Comments",
    "Refrance",
]

def generate_testcase_id(index: int, prefix: str = "TC") -> str:
    return f"{prefix}-{index:04d}"

def simple_testcases_from_criteria(story_title: str, criteria: str) -> List[Dict]:
    parts = [c.strip() for c in criteria.split(";") if c.strip()]
    cases = []
    for i, part in enumerate(parts, start=1):
        tc = {
            "TC ID": generate_testcase_id(i),
            "Module": story_title,
            "Test Case Title": f"Verify: {part}",
            "Pre-Condition": "User exists / logged out",
            "Steps": f"1. {part}\n2. Verify result",
            "Test Data": "N/A",
            "Expected Result": f"{part} completes successfully",
            "Actual Result": "",
            "Result": "",
            "Type": "Functional",
            "Comments": "",
            "Refrance": "",
        }
        cases.append(tc)
    return cases

def write_testcases_csv(cases: List[Dict], out_path: str):
    with open(out_path, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=TC_HEADERS)
        writer.writeheader()
        for c in cases:
            writer.writerow({k: c.get(k, "") for k in TC_HEADERS})

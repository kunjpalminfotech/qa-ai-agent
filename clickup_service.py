import os
import requests
from dotenv import load_dotenv

load_dotenv()

CLICKUP_API_TOKEN = os.environ.get("CLICKUP_API_TOKEN")
CLICKUP_LIST_ID = os.environ.get("CLICKUP_LIST_ID")


def fetch_clickup_task(task_id: str) -> str:
    if not CLICKUP_API_TOKEN:
        return "[Dry run] ClickUp token missing — returning placeholder story."
    url = f"https://api.clickup.com/api/v2/task/{task_id}"
    headers = {"Authorization": CLICKUP_API_TOKEN}
    r = requests.get(url, headers=headers, timeout=15)
    if r.status_code == 200:
        data = r.json()
        return data.get("description") or f"[No description for task {task_id}]"
    return f"[Error fetching task: {r.status_code}]"


def create_clickup_subtask(parent_task_id: str, subtask_title: str, test_suite_content: str) -> str:
    if not CLICKUP_API_TOKEN or not CLICKUP_LIST_ID:
        return "[Dry run] ClickUp credentials missing — skipping create."
    url = f"https://api.clickup.com/api/v2/list/{CLICKUP_LIST_ID}/task"
    headers = {"Authorization": CLICKUP_API_TOKEN, "Content-Type": "application/json"}
    payload = {"name": subtask_title, "description": test_suite_content, "parent": parent_task_id}
    r = requests.post(url, headers=headers, json=payload, timeout=15)
    if r.status_code in (200, 201):
        return "Created ClickUp subtask successfully."
    return f"Failed to create subtask: {r.status_code} - {r.text}"

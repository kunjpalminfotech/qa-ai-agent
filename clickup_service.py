import os
import re
import requests
# pyrefly: ignore [missing-import]
from dotenv import load_dotenv

load_dotenv()

CLICKUP_API_TOKEN = os.environ.get("CLICKUP_API_TOKEN")
CLICKUP_LIST_ID = os.environ.get("CLICKUP_LIST_ID")

# ClickUp priority mapping (1=Urgent, 2=High, 3=Normal, 4=Low)
PRIORITY_MAP = {
    "urgent": 1,
    "high": 2,
    "normal": 3,
    "low": 4,
}


def parse_clickup_list_id(list_value: str | None) -> str | None:
    """Extract a ClickUp list ID from an ID or direct list URL."""
    if not list_value:
        return None
    value = list_value.strip()
    if value.lower().startswith("http"):
        # Dashboard/view URLs are not list IDs.
        if "/v/dc/" in value.lower() or "/dashboard/" in value.lower():
            return None

        for pattern in [
            r"/list/([A-Za-z0-9_-]+)",
            r"/l/([A-Za-z0-9_-]+)",
            r"/v/s/([A-Za-z0-9_-]+)(?:[/?#]|$)",
            r"/app/[^/]+/list/([A-Za-z0-9_-]+)(?:[/?#]|$)",
        ]:
            match = re.search(pattern, value)
            if match:
                return match.group(1)

        # Only fall back to the final segment for explicit list-like URL shapes.
        if "/list/" in value.lower() or "/l/" in value.lower() or "/v/s/" in value.lower():
            parts = [p for p in value.split("/") if p]
            if parts:
                candidate = parts[-1]
                if re.match(r"[A-Za-z0-9_-]+", candidate):
                    return candidate
        return None
    return value


def parse_clickup_task_id(task_value: str | None) -> str | None:
    """Extract a ClickUp task ID from an ID or direct task URL."""
    if not task_value:
        return None
    value = task_value.strip()
    if value.lower().startswith("http"):
        for pattern in [
            r"/task/([^/?#]+)",
            r"/t/([^/?#]+)",
            r"/app/[^/]+/task/([^/?#]+)",
            r"/app/[^/]+/t/([^/?#]+)",
        ]:
            match = re.search(pattern, value)
            if match:
                return match.group(1)
        # fallback: last path segment if it looks like a task id
        parts = [p for p in value.split("/") if p]
        if parts:
            candidate = parts[-1]
            if re.match(r"[A-Za-z0-9]+", candidate):
                return candidate
        return None
    return value


def _headers(token: str | None = None) -> dict:
    """Build standard ClickUp API headers."""
    t = token or CLICKUP_API_TOKEN
    return {"Authorization": t, "Content-Type": "application/json"}


def _parse_error(response: requests.Response) -> str:
    """Extract a human-readable error from a ClickUp API error response."""
    try:
        body = response.json()
        err = body.get("err", "")
        ecode = body.get("ECODE", "")
        if err:
            return f"{err} (ECODE: {ecode})" if ecode else err
    except Exception:
        pass
    return f"HTTP {response.status_code}: {response.text[:200]}"


def fetch_clickup_list(list_id: str | None = None, token: str | None = None) -> dict:
    """Validate and fetch list metadata from ClickUp.

    Returns a dict with keys: ok, name, task_count, id, error.
    """
    lid = parse_clickup_list_id(list_id or CLICKUP_LIST_ID)
    t = token or CLICKUP_API_TOKEN
    if not t:
        return {"ok": False, "error": "[Dry run] ClickUp token missing."}
    if not lid:
        return {"ok": False, "error": "CLICKUP_LIST_ID is not set or valid."}

    url = f"https://api.clickup.com/api/v2/list/{lid}"
    try:
        r = requests.get(url, headers=_headers(t), timeout=15)
    except requests.RequestException as e:
        return {"ok": False, "error": f"Network error: {e}"}

    if r.status_code == 200:
        data = r.json()
        return {
            "ok": True,
            "id": data.get("id"),
            "name": data.get("name"),
            "task_count": data.get("task_count"),
        }
    return {"ok": False, "error": _parse_error(r)}


def fetch_clickup_task(task_id: str, token: str | None = None) -> dict:
    """Fetch a ClickUp task and return structured data.

    Returns a dict with keys: ok, name, description, status, priority,
    tags, assignees, url, error.
    """
    t = token or CLICKUP_API_TOKEN
    if not t:
        return {
            "ok": False,
            "error": "[Dry run] ClickUp token missing — returning placeholder.",
            "name": "",
            "description": "",
        }

    parsed_task_id = parse_clickup_task_id(task_id)
    if not parsed_task_id:
        return {"ok": False, "error": "Task ID is empty or invalid. Ensure you use a Task URL or Task ID, not a list/dashboard URL.", "name": "", "description": ""}

    url = f"https://api.clickup.com/api/v2/task/{parsed_task_id}"
    try:
        r = requests.get(url, headers=_headers(t), timeout=15)
    except requests.RequestException as e:
        return {"ok": False, "error": f"Network error: {e}", "name": "", "description": ""}

    if r.status_code == 200:
        data = r.json()
        return {
            "ok": True,
            "name": data.get("name", ""),
            "description": data.get("description", ""),
            "status": (data.get("status") or {}).get("status", ""),
            "priority": (data.get("priority") or {}).get("priority", ""),
            "tags": [t.get("name", "") for t in (data.get("tags") or [])],
            "assignees": [
                a.get("username", a.get("email", ""))
                for a in (data.get("assignees") or [])
            ],
            "url": data.get("url", ""),
            "error": None,
        }
    if r.status_code == 404:
        return {
            "ok": False,
            "error": f"ClickUp task not found. Verify Task ID/URL and access rights. Tried task ID: {parsed_task_id}",
            "name": "",
            "description": "",
        }
    return {"ok": False, "error": _parse_error(r), "name": "", "description": ""}


def create_clickup_subtask(
    parent_task_id: str,
    subtask_title: str,
    test_suite_content: str,
    priority: str = "normal",
    list_id: str | None = None,
    token: str | None = None,
) -> dict:
    """Create a subtask under a parent task in a ClickUp list.

    Returns a dict with keys: ok, task_id, task_url, error.
    """
    t = token or CLICKUP_API_TOKEN
    lid = parse_clickup_list_id(list_id or CLICKUP_LIST_ID)
    parsed_parent_id = parse_clickup_task_id(parent_task_id)
    if not t:
        return {"ok": False, "error": "[Dry run] ClickUp token missing — skipping create."}
    if not lid:
        return {"ok": False, "error": "CLICKUP_LIST_ID is not set or valid — cannot create subtask."}
    if not parsed_parent_id:
        return {"ok": False, "error": "Parent task ID is empty or invalid."}

    # Validate list exists first
    list_check = fetch_clickup_list(lid, t)
    if not list_check["ok"]:
        return {"ok": False, "error": f"List validation failed: {list_check['error']}"}

    task_id = parent_task_id.strip()
    if "/" in task_id:
        task_id = task_id.split("/")[-1]

    url = f"https://api.clickup.com/api/v2/list/{lid}/task"
    payload = {
        "name": subtask_title,
        "description": test_suite_content,
        "parent": task_id,
        "priority": PRIORITY_MAP.get(priority.lower(), 3),
    }

    try:
        r = requests.post(url, headers=_headers(t), json=payload, timeout=15)
    except requests.RequestException as e:
        return {"ok": False, "error": f"Network error: {e}"}

    if r.status_code in (200, 201):
        data = r.json()
        return {
            "ok": True,
            "task_id": data.get("id", ""),
            "task_url": data.get("url", ""),
            "error": None,
        }
    return {"ok": False, "error": f"Failed to create subtask: {_parse_error(r)}"}

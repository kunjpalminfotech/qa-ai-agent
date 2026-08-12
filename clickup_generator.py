import json
from datetime import datetime

def generate_clickup_ticket(title: str, description: str, priority: str = "normal", assignee: str | None = None, tags: list | None = None, due_date: str | None = None) -> dict:
    ticket = {
        "name": title,
        "description": description,
        "priority": priority,
        "assignee": assignee,
        "tags": tags or [],
        "created_at": datetime.utcnow().isoformat() + "Z",
    }
    if due_date:
        ticket["due_date"] = due_date
    return ticket

def ticket_to_markdown(ticket: dict) -> str:
    md = [f"# {ticket.get('name')}", ""]
    md.append(f"**Description:**\n{ticket.get('description')}\n")
    md.append(f"**Priority:** {ticket.get('priority')}  ")
    if ticket.get('assignee'):
        md.append(f"**Assignee:** {ticket.get('assignee')}  ")
    if ticket.get('tags'):
        md.append(f"**Tags:** {', '.join(ticket.get('tags'))}  ")
    if ticket.get('due_date'):
        md.append(f"**Due:** {ticket.get('due_date')}  ")
    md.append(f"**Created:** {ticket.get('created_at')}")
    return "\n".join(md)

def ticket_to_clickup_json(ticket: dict) -> str:
    # ClickUp API fields can be adapted; this returns a compact JSON for copy-paste.
    return json.dumps(ticket, indent=2, ensure_ascii=False)

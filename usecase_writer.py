def generate_use_case(title: str, actor: str, description: str = "", preconditions: str = "", postconditions: str = "", basic_flow: list | None = None, alt_flows: list | None = None) -> str:
    basic_flow = basic_flow or ["Describe primary steps here"]
    alt_flows = alt_flows or []
    lines = []
    lines.append(f"Use Case: {title}")
    lines.append(f"Actor: {actor}")
    if description:
        lines.append(f"Description: {description}")
    if preconditions:
        lines.append(f"Preconditions: {preconditions}")
    if postconditions:
        lines.append(f"Postconditions: {postconditions}")
    lines.append("\nBasic Flow:")
    for i, s in enumerate(basic_flow, start=1):
        lines.append(f"  {i}. {s}")
    if alt_flows:
        lines.append("\nAlternate Flows:")
        for idx, af in enumerate(alt_flows, start=1):
            lines.append(f"  {idx}. {af}")
    return "\n".join(lines)

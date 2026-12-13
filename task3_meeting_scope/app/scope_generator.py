
import re


def generate_scope(
    client_name: str,
    project_name: str,
    transcript: str,
    knowledge_context: str,
) -> dict:
    """Create a structured first draft of a project scope."""

    lines = [
        line.strip(" -*\t")
        for line in transcript.splitlines()
        if line.strip()
    ]

    requirements = [
        line for line in lines
        if any(
            word in line.lower()
            for word in [
                "need", "want", "require", "should",
                "must", "feature", "include", "support",
                "build", "create", "allow", "enable",
            ]
        )
    ]

    if not requirements:
        requirements = [
            "Review the meeting transcript and confirm the requirements with the client."
        ]

    tasks = []
    for requirement in requirements:
        tasks.append({
            "task": requirement,
            "estimated_hours": 4,
        })

    total_hours = sum(task["estimated_hours"] for task in tasks)

    return {
        "client_name": client_name,
        "project_name": project_name,
        "project_summary": (
            f"A proposed project for {client_name} named {project_name}, "
            "based on the supplied meeting transcript."
        ),
        "objectives": requirements[:5],
        "deliverables": requirements,
        "out_of_scope": [
            "Features not explicitly agreed upon in the transcript.",
            "Production deployment until separately approved.",
        ],
        "assumptions": [
            "The client will confirm requirements and priorities.",
            "Estimates are preliminary and need technical review.",
        ],
        "risks": [
            "Requirements may be incomplete or ambiguous.",
            "Estimated hours may change after technical discovery.",
        ],
        "product_capabilities": knowledge_context,
        "tasks": tasks,
        "total_estimated_hours": total_hours,
        "proposal_text": (
            f"Proposal for {project_name}\n"
            f"Client: {client_name}\n"
            f"Estimated effort: {total_hours} hours.\n"
            "The final scope, timeline, and price require client and "
            "technical approval."
        ),
        "requires_human_approval": True,
        "proposal_sent": False,
    }


def compare_scopes(previous_scope: dict, new_scope: dict) -> dict:
    """Compare the deliverables in two scope drafts."""

    old_items = set(previous_scope.get("deliverables", []))
    new_items = set(new_scope.get("deliverables", []))

    return {
        "added_requirements": sorted(new_items - old_items),
        "removed_requirements": sorted(old_items - new_items),
        "unchanged_requirements": sorted(old_items & new_items),
        "requires_human_review": True,
    }

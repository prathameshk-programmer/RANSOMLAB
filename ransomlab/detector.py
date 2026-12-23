
from ransomlab.models import VALID_ACTIONS


RULES = [
    {
        "id": "R001",
        "name": "Rapid File Modification",
        "severity": "HIGH",
        "description": "High-volume simulated file modification activity."
    },
    {
        "id": "R002",
        "name": "Unusual File Deletion",
        "severity": "MEDIUM",
        "description": "Repeated simulated deletion activity."
    },
    {
        "id": "R003",
        "name": "Repeated Rename Activity",
        "severity": "HIGH",
        "description": "Repeated simulated file rename activity."
    },
    {
        "id": "R004",
        "name": "High-Volume File Activity",
        "severity": "HIGH",
        "description": "Unusually high total file activity."
    },
    {
        "id": "R005",
        "name": "Combined Suspicious Behaviour",
        "severity": "CRITICAL",
        "description": "Multiple suspicious activity types occurred together."
    }
]


def _validate_events(events):
    """Validate and safely collect security events."""

    if events is None:
        raise TypeError("Events must be an iterable of security events.")

    if isinstance(events, (str, bytes, dict)):
        raise TypeError(
            "Events must be an iterable of event objects, not text or a dictionary."
        )

    try:
        event_list = list(events)
    except TypeError as exc:
        raise TypeError(
            "Events must be an iterable of security events."
        ) from exc

    for index, event in enumerate(event_list):

        if not hasattr(event, "action"):
            raise ValueError(
                f"Event at index {index} is missing the action attribute."
            )

        action = event.action

        if not isinstance(action, str):
            raise TypeError(
                f"Event action at index {index} must be a string."
            )

        if action not in VALID_ACTIONS:
            raise ValueError(
                f"Unsupported event action at index {index}: {action}"
            )

    return event_list


def analyze_events(events):
    """Analyse synthetic security events using behavioural rules."""

    events = _validate_events(events)

    modified = sum(e.action == "MODIFIED" for e in events)
    renamed = sum(e.action == "RENAMED" for e in events)
    deleted = sum(e.action == "DELETED" for e in events)
    total = len(events)

    counts = {
        "modified": modified,
        "renamed": renamed,
        "deleted": deleted,
        "total": total
    }

    # Weighted behavioural scoring.
    score = (
        modified * 3
        + renamed * 5
        + deleted * 8
        + max(0, total - 5) * 2
    )

    # Combined behavioural bonuses.
    if modified >= 4 and renamed >= 2:
        score += 10

    if modified >= 4 and deleted >= 1:
        score += 8

    if renamed >= 3 and deleted >= 1:
        score += 7

    score = min(100, score)

    conditions = [
        modified >= 5,
        deleted >= 2,
        renamed >= 3,
        total >= 10,
        modified >= 4 and renamed >= 2 and deleted >= 1
    ]

    findings = []

    for rule, triggered in zip(RULES, conditions):
        if triggered:
            findings.append({
                **rule,
                "evidence": rule["description"]
            })

    if score >= 75:
        band = "CRITICAL"
    elif score >= 50:
        band = "HIGH"
    elif score >= 25:
        band = "ELEVATED"
    else:
        band = "LOW"

    return {
        "score": score,
        "band": band,
        "findings": findings,
        "counts": counts
    }

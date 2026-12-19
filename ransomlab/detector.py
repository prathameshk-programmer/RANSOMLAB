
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


def analyze_events(events):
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

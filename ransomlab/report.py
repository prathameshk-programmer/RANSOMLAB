
from datetime import datetime


def _validate_analysis(analysis):
    """Check that the analysis contains the required report fields."""
    if not isinstance(analysis, dict):
        raise ValueError("Analysis data must be a dictionary.")

    required_fields = ("score", "band", "counts", "findings")

    for field in required_fields:
        if field not in analysis:
            raise ValueError(
                f"Cannot generate report: missing analysis field '{field}'."
            )

    counts = analysis["counts"]

    if not isinstance(counts, dict):
        raise ValueError("Analysis counts must be a dictionary.")

    for field in ("total", "modified", "renamed", "deleted"):
        if field not in counts:
            raise ValueError(
                f"Cannot generate report: missing count '{field}'."
            )

        if (
            isinstance(counts[field], bool)
            or not isinstance(counts[field], int)
            or counts[field] < 0
        ):
            raise ValueError(
                f"Invalid event count for '{field}'."
            )

    if (
        isinstance(analysis["score"], bool)
        or not isinstance(analysis["score"], int)
        or not 0 <= analysis["score"] <= 100
    ):
        raise ValueError("Risk score must be an integer between 0 and 100.")

    if not isinstance(analysis["band"], str):
        raise ValueError("Risk classification must be text.")

    if not isinstance(analysis["findings"], list):
        raise ValueError("Detection findings must be a list.")

    return counts


def build_report(analysis, events=None):
    """Generate a readable security analysis report."""
    counts = _validate_analysis(analysis)

    lines = [
        "RANSOMLAB — SECURITY ANALYSIS REPORT",
        "=" * 48,
        f"Generated: {datetime.now().astimezone().isoformat(timespec='seconds')}",
        "",
        "THREAT ASSESSMENT",
        "-" * 48,
        f"Risk Score: {analysis['score']}/100",
        f"Risk Classification: {analysis['band']}",
        "",
        "ACTIVITY SUMMARY",
        "-" * 48,
        f"Total Events: {counts['total']}",
        f"Modified: {counts['modified']}",
        f"Renamed: {counts['renamed']}",
        f"Deleted: {counts['deleted']}",
        "",
        "DETECTION FINDINGS",
        "-" * 48
    ]

    if analysis["findings"]:
        for index, finding in enumerate(analysis["findings"], start=1):
            if not isinstance(finding, dict):
                raise ValueError(
                    f"Invalid detection finding at position {index}."
                )

            for field in ("id", "name", "severity", "evidence"):
                if field not in finding:
                    raise ValueError(
                        f"Detection finding {index} is missing '{field}'."
                    )

            lines.extend([
                f"{finding['id']} — {finding['name']}",
                f"Severity: {finding['severity']}",
                f"Evidence: {finding['evidence']}",
                ""
            ])
    else:
        lines.append("No detection rules were triggered.")

    if events:
        lines.extend([
            "",
            "EVENT LOG",
            "-" * 48
        ])

        for event in events:
            try:
                lines.append(
                    f"{event.timestamp} | {event.action} | "
                    f"{event.filename} | {event.department}"
                )
            except AttributeError as error:
                raise ValueError(
                    "An event contains missing report information."
                ) from error

    lines.extend([
        "",
        "SAFETY NOTICE",
        "-" * 48,
        "This report describes simulated activity in an educational",
        "environment. It does not establish that a real ransomware",
        "incident has occurred."
    ])

    return "\n".join(lines)

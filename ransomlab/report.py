
from datetime import datetime


def build_report(analysis, events=None):
    counts = analysis["counts"]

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
        for finding in analysis["findings"]:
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
            lines.append(
                f"{event.timestamp} | {event.action} | "
                f"{event.filename} | {event.department}"
            )

    lines.extend([
        "",
        "SAFETY NOTICE",
        "-" * 48,
        "This report describes simulated activity in an educational",
        "environment. It does not establish that a real ransomware",
        "incident has occurred."
    ])

    return "\n".join(lines)

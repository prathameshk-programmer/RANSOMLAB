
import random

from .models import SecurityEvent


PROFILES = [
    "Rapid File Churn",
    "Targeted File Activity",
    "Slow Behavioural Drift",
    "Benign Bulk Operation"
]

SAMPLE_FILENAMES = [
    "finance_report.txt",
    "employee_records.txt",
    "project_notes.txt",
    "customer_data.txt",
    "backup_log.txt",
    "meeting_minutes.txt",
    "database_export.txt",
    "security_policy.txt",
    "invoice_archive.txt",
    "research_notes.txt"
]

DEPARTMENTS = ["Finance", "IT", "HR", "Operations"]


def generate_events(profile, filenames=None):
    if profile not in PROFILES:
        raise ValueError(f"Unknown simulation profile: {profile}")

    filenames = list(filenames or SAMPLE_FILENAMES)

    if not filenames:
        raise ValueError("No sample filenames available.")

    if profile == "Rapid File Churn":
        counts = {
            "MODIFIED": random.randint(7, 12),
            "RENAMED": random.randint(3, 7),
            "DELETED": random.randint(1, 4)
        }

    elif profile == "Targeted File Activity":
        counts = {
            "MODIFIED": random.randint(3, 7),
            "RENAMED": random.randint(1, 4),
            "DELETED": random.randint(0, 1)
        }

    elif profile == "Slow Behavioural Drift":
        counts = {
            "MODIFIED": random.randint(1, 4),
            "RENAMED": random.randint(0, 2),
            "DELETED": random.randint(0, 1)
        }

    else:
        counts = {
            "MODIFIED": random.randint(1, 3),
            "RENAMED": random.randint(0, 1),
            "DELETED": 0
        }

    actions = []

    for action, count in counts.items():
        actions.extend([action] * count)

    random.shuffle(actions)

    return [
        SecurityEvent.create(
            action=action,
            filename=random.choice(filenames),
            department=random.choice(DEPARTMENTS),
            profile=profile
        )
        for action in actions
    ]

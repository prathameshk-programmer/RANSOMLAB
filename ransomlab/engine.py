
import random

from .models import SecurityEvent


PROFILES = [
    "Rapid File Churn",
    "Targeted File Activity",
    "Slow Behavioural Drift",
    "Benign Bulk Operation",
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
    "research_notes.txt",
]

DEPARTMENTS = [
    "Finance",
    "IT",
    "HR",
    "Operations",
]


def _validate_filenames(filenames):
    """Validate and prepare the supplied filename collection."""

    if isinstance(filenames, (str, bytes, dict)):
        raise TypeError(
            "Filenames must be supplied as a list or iterable of strings."
        )

    try:
        filenames = list(filenames)
    except TypeError as error:
        raise TypeError(
            "Filenames must be an iterable of strings."
        ) from error

    if not filenames:
        raise ValueError("No sample filenames available.")

    for filename in filenames:
        if not isinstance(filename, str):
            raise TypeError("Every filename must be a string.")

        if not filename.strip():
            raise ValueError("Filenames cannot be empty.")

        if filename != filename.strip():
            raise ValueError(
                "Filenames cannot contain surrounding whitespace."
            )

        if filename in {".", ".."}:
            raise ValueError("Filename is not valid.")

        if "/" in filename or "\\" in filename or "\0" in filename:
            raise ValueError(
                "Filenames must not contain directory paths."
            )

    return filenames


def generate_events(profile, filenames=None):
    """Generate synthetic file activity for a supported profile."""

    if not isinstance(profile, str):
        raise TypeError("Simulation profile must be a string.")

    if profile not in PROFILES:
        raise ValueError(f"Unknown simulation profile: {profile}")

    if filenames is None:
        filenames = SAMPLE_FILENAMES

    filenames = _validate_filenames(filenames)

    if profile == "Rapid File Churn":
        counts = {
            "MODIFIED": random.randint(7, 12),
            "RENAMED": random.randint(3, 7),
            "DELETED": random.randint(1, 4),
        }

    elif profile == "Targeted File Activity":
        counts = {
            "MODIFIED": random.randint(3, 7),
            "RENAMED": random.randint(1, 4),
            "DELETED": random.randint(0, 1),
        }

    elif profile == "Slow Behavioural Drift":
        counts = {
            "MODIFIED": random.randint(1, 4),
            "RENAMED": random.randint(0, 2),
            "DELETED": random.randint(0, 1),
        }

    else:
        counts = {
            "MODIFIED": random.randint(1, 3),
            "RENAMED": random.randint(0, 1),
            "DELETED": 0,
        }

    actions = []

    for action, count in counts.items():
        actions.extend([action] * count)

    random.shuffle(actions)

    events = []

    for action in actions:
        event = SecurityEvent.create(
            action=action,
            filename=random.choice(filenames),
            department=random.choice(DEPARTMENTS),
            profile=profile,
        )

        events.append(event)

    return events

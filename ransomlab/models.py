
from dataclasses import asdict, dataclass
from datetime import datetime


VALID_ACTIONS = {
    "READ",
    "MODIFIED",
    "RENAMED",
    "DELETED",
}


def _validate_text(value, field_name):
    """Validate required text fields."""
    if not isinstance(value, str):
        raise TypeError(f"{field_name} must be a string.")

    if not value.strip():
        raise ValueError(f"{field_name} cannot be empty.")

    if value != value.strip():
        raise ValueError(
            f"{field_name} cannot contain surrounding whitespace."
        )

    return value


def _validate_filename(filename):
    """Accept safe filename-only values."""
    filename = _validate_text(filename, "Filename")

    if filename in {".", ".."}:
        raise ValueError("Filename is not valid.")

    if "/" in filename or "\\" in filename:
        raise ValueError("Filename cannot contain directory paths.")

    if "\0" in filename:
        raise ValueError("Filename cannot contain null characters.")

    return filename


@dataclass
class SecurityEvent:
    timestamp: str
    action: str
    filename: str
    department: str
    profile: str

    def to_dict(self):
        return asdict(self)

    @classmethod
    def create(cls, action, filename, department, profile):
        """Create a validated synthetic security event."""

        action = _validate_text(action, "Action")

        if action not in VALID_ACTIONS:
            raise ValueError(f"Unsupported security action: {action}")

        filename = _validate_filename(filename)
        department = _validate_text(department, "Department")
        profile = _validate_text(profile, "Profile")

        return cls(
            timestamp=datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            action=action,
            filename=filename,
            department=department,
            profile=profile,
        )

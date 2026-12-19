
from dataclasses import dataclass, asdict
from datetime import datetime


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
        return cls(
            timestamp=datetime.now().astimezone().isoformat(
                timespec="seconds"
            ),
            action=action,
            filename=filename,
            department=department,
            profile=profile
        )

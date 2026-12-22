
import pytest

from ransomlab.models import SecurityEvent, VALID_ACTIONS


def test_all_supported_actions_are_accepted():
    for action in VALID_ACTIONS:
        event = SecurityEvent.create(
            action=action,
            filename="sample.txt",
            department="IT",
            profile="Rapid File Churn",
        )

        assert event.action == action


def test_event_contains_valid_timestamp():
    event = SecurityEvent.create(
        "MODIFIED", "sample.txt", "IT", "Rapid File Churn"
    )

    assert event.timestamp
    assert "T" in event.timestamp


def test_event_to_dict_returns_expected_fields():
    event = SecurityEvent.create(
        "MODIFIED", "sample.txt", "IT", "Rapid File Churn"
    )

    result = event.to_dict()

    assert set(result) == {
        "timestamp",
        "action",
        "filename",
        "department",
        "profile",
    }


@pytest.mark.parametrize("action", ["", " ", "INVALID", "modified"])
def test_invalid_actions_are_rejected(action):
    with pytest.raises(ValueError):
        SecurityEvent.create(
            action, "sample.txt", "IT", "Rapid File Churn"
        )


@pytest.mark.parametrize("action", [None, 123, True])
def test_non_string_actions_are_rejected(action):
    with pytest.raises(TypeError):
        SecurityEvent.create(
            action, "sample.txt", "IT", "Rapid File Churn"
        )


@pytest.mark.parametrize(
    "filename",
    ["", " ", "../secret.txt", "folder/file.txt",
     "folder\\file.txt", ".", "..", "bad\0name.txt"],
)
def test_invalid_filenames_are_rejected(filename):
    with pytest.raises(ValueError):
        SecurityEvent.create(
            "MODIFIED", filename, "IT", "Rapid File Churn"
        )


@pytest.mark.parametrize("filename", [None, 123, True])
def test_non_string_filenames_are_rejected(filename):
    with pytest.raises(TypeError):
        SecurityEvent.create(
            "MODIFIED", filename, "IT", "Rapid File Churn"
        )


@pytest.mark.parametrize("department", ["", " "])
def test_empty_departments_are_rejected(department):
    with pytest.raises(ValueError):
        SecurityEvent.create(
            "MODIFIED", "sample.txt", department, "Rapid File Churn"
        )


@pytest.mark.parametrize("department", [None, 123])
def test_invalid_department_types_are_rejected(department):
    with pytest.raises(TypeError):
        SecurityEvent.create(
            "MODIFIED", "sample.txt", department, "Rapid File Churn"
        )


@pytest.mark.parametrize("profile", ["", " "])
def test_empty_profiles_are_rejected(profile):
    with pytest.raises(ValueError):
        SecurityEvent.create(
            "MODIFIED", "sample.txt", "IT", profile
        )


@pytest.mark.parametrize("profile", [None, 123])
def test_invalid_profile_types_are_rejected(profile):
    with pytest.raises(TypeError):
        SecurityEvent.create(
            "MODIFIED", "sample.txt", "IT", profile
        )


def test_event_fields_are_preserved():
    event = SecurityEvent.create(
        "RENAMED",
        "finance_report.txt",
        "Finance",
        "Targeted File Activity",
    )

    assert event.action == "RENAMED"
    assert event.filename == "finance_report.txt"
    assert event.department == "Finance"
    assert event.profile == "Targeted File Activity"


import pytest

from ransomlab.engine import (
    PROFILES,
    SAMPLE_FILENAMES,
    DEPARTMENTS,
    generate_events,
)


SUPPORTED_ACTIONS = {
    "MODIFIED",
    "RENAMED",
    "DELETED",
}


PROFILE_LIMITS = {
    "Rapid File Churn": {
        "modified": (7, 12),
        "renamed": (3, 7),
        "deleted": (1, 4),
    },
    "Targeted File Activity": {
        "modified": (3, 7),
        "renamed": (1, 4),
        "deleted": (0, 1),
    },
    "Slow Behavioural Drift": {
        "modified": (1, 4),
        "renamed": (0, 2),
        "deleted": (0, 1),
    },
    "Benign Bulk Operation": {
        "modified": (1, 3),
        "renamed": (0, 1),
        "deleted": (0, 0),
    },
}


def get_action_counts(events):
    return {
        "modified": sum(
            event.action == "MODIFIED" for event in events
        ),
        "renamed": sum(
            event.action == "RENAMED" for event in events
        ),
        "deleted": sum(
            event.action == "DELETED" for event in events
        ),
    }


# --------------------------------------------------
# PROFILE GENERATION TESTS
# --------------------------------------------------

def test_all_supported_profiles_generate_events():
    for profile in PROFILES:
        events = generate_events(profile)

        assert events

        assert all(
            event.profile == profile
            for event in events
        )


@pytest.mark.parametrize("profile", PROFILES)
def test_profile_generates_expected_event_counts(profile):
    events = generate_events(profile)
    counts = get_action_counts(events)

    expected = PROFILE_LIMITS[profile]

    for action, (minimum, maximum) in expected.items():
        assert minimum <= counts[action] <= maximum


@pytest.mark.parametrize("profile", PROFILES)
def test_profile_generates_only_supported_actions(profile):
    events = generate_events(profile)

    assert all(
        event.action in SUPPORTED_ACTIONS
        for event in events
    )


@pytest.mark.parametrize("profile", PROFILES)
def test_profile_generates_known_departments(profile):
    events = generate_events(profile)

    assert all(
        event.department in DEPARTMENTS
        for event in events
    )


@pytest.mark.parametrize("profile", PROFILES)
def test_profile_generates_known_filenames(profile):
    events = generate_events(profile)

    assert all(
        event.filename in SAMPLE_FILENAMES
        for event in events
    )


@pytest.mark.parametrize("profile", PROFILES)
def test_profile_generates_valid_timestamps(profile):
    events = generate_events(profile)

    for event in events:
        assert isinstance(event.timestamp, str)
        assert event.timestamp.strip()


# --------------------------------------------------
# PROFILE-SPECIFIC BEHAVIOUR TESTS
# --------------------------------------------------

def test_rapid_file_churn_generates_high_activity():
    events = generate_events("Rapid File Churn")
    counts = get_action_counts(events)

    assert counts["modified"] >= 7
    assert counts["renamed"] >= 3
    assert counts["deleted"] >= 1


def test_targeted_file_activity_generates_moderate_activity():
    events = generate_events("Targeted File Activity")
    counts = get_action_counts(events)

    assert 3 <= counts["modified"] <= 7
    assert 1 <= counts["renamed"] <= 4
    assert counts["deleted"] <= 1


def test_slow_behavioural_drift_generates_limited_activity():
    events = generate_events("Slow Behavioural Drift")
    counts = get_action_counts(events)

    assert 1 <= counts["modified"] <= 4
    assert counts["renamed"] <= 2
    assert counts["deleted"] <= 1


def test_benign_bulk_operation_never_deletes_files():
    events = generate_events("Benign Bulk Operation")

    assert all(
        event.action != "DELETED"
        for event in events
    )


def test_benign_bulk_operation_has_limited_activity():
    events = generate_events("Benign Bulk Operation")
    counts = get_action_counts(events)

    assert 1 <= counts["modified"] <= 3
    assert counts["renamed"] <= 1
    assert counts["deleted"] == 0


# --------------------------------------------------
# CUSTOM INPUT TESTS
# --------------------------------------------------

def test_custom_filename_list_is_respected():
    filenames = ["alpha.txt", "beta.txt"]

    events = generate_events(PROFILES[0], filenames)

    assert events
    assert all(
        event.filename in filenames
        for event in events
    )


def test_tuple_of_filenames_is_supported():
    filenames = ("alpha.txt", "beta.txt")

    events = generate_events(PROFILES[0], filenames)

    assert events
    assert all(
        event.filename in filenames
        for event in events
    )


def test_default_filenames_are_used_when_none_is_given():
    events = generate_events(PROFILES[0], None)

    assert events
    assert all(
        event.filename in SAMPLE_FILENAMES
        for event in events
    )


def test_empty_filename_list_is_rejected():
    with pytest.raises(ValueError, match="No sample filenames"):
        generate_events(PROFILES[0], [])


@pytest.mark.parametrize(
    "filenames",
    ["sample.txt", b"sample.txt", {"file": "sample.txt"}, 123],
)
def test_invalid_filename_collection_is_rejected(filenames):
    with pytest.raises(TypeError):
        generate_events(PROFILES[0], filenames)


@pytest.mark.parametrize(
    "filenames",
    [
        [""],
        [" "],
        ["../secret.txt"],
        ["folder/file.txt"],
        ["folder\\file.txt"],
        [".", ".."],
        ["bad\0name.txt"],
        [" sample.txt"],
        ["sample.txt "],
    ],
)
def test_invalid_filename_entries_are_rejected(filenames):
    with pytest.raises(ValueError):
        generate_events(PROFILES[0], filenames)


@pytest.mark.parametrize(
    "filenames",
    [[None], [123], [True]],
)
def test_non_string_filename_entries_are_rejected(filenames):
    with pytest.raises(TypeError):
        generate_events(PROFILES[0], filenames)


@pytest.mark.parametrize("profile", ["", "Unknown Profile"])
def test_unknown_profiles_are_rejected(profile):
    with pytest.raises(ValueError):
        generate_events(profile)


@pytest.mark.parametrize("profile", [None, 123, True])
def test_non_string_profiles_are_rejected(profile):
    with pytest.raises(TypeError):
        generate_events(profile)


def test_generator_of_filenames_is_supported():
    filenames = (name for name in ["alpha.txt", "beta.txt"])

    events = generate_events(PROFILES[0], filenames)

    assert events
    assert all(
        event.filename in {"alpha.txt", "beta.txt"}
        for event in events
    )


def test_original_filename_list_is_not_modified():
    filenames = ["alpha.txt", "beta.txt"]
    original = filenames.copy()

    generate_events(PROFILES[0], filenames)

    assert filenames == original

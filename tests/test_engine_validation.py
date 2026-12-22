
import pytest

from ransomlab.engine import (
    PROFILES,
    SAMPLE_FILENAMES,
    generate_events,
)


def test_all_supported_profiles_generate_events():
    for profile in PROFILES:
        events = generate_events(profile)

        assert len(events) > 0

        for event in events:
            assert event.profile == profile


def test_generated_events_use_supported_actions():
    supported = {"MODIFIED", "RENAMED", "DELETED"}

    for profile in PROFILES:
        events = generate_events(profile)

        assert all(event.action in supported for event in events)


def test_generated_events_use_known_departments():
    supported = {"Finance", "IT", "HR", "Operations"}

    for profile in PROFILES:
        events = generate_events(profile)

        assert all(event.department in supported for event in events)


def test_custom_filename_list_is_respected():
    filenames = ["alpha.txt", "beta.txt"]

    events = generate_events(PROFILES[0], filenames)

    assert events
    assert all(event.filename in filenames for event in events)


def test_tuple_of_filenames_is_supported():
    filenames = ("alpha.txt", "beta.txt")

    events = generate_events(PROFILES[0], filenames)

    assert events
    assert all(event.filename in filenames for event in events)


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

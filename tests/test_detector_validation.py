
from types import SimpleNamespace

import pytest

from ransomlab.detector import analyze_events


def make_event(action="MODIFIED"):
    return SimpleNamespace(action=action)


# --------------------------------------------------
# INVALID COLLECTION TESTS
# --------------------------------------------------

@pytest.mark.parametrize(
    "invalid_input",
    [
        None,
        "MODIFIED",
        b"MODIFIED",
        {"action": "MODIFIED"},
        123,
        12.5,
    ]
)
def test_rejects_invalid_event_collections(invalid_input):
    with pytest.raises(TypeError):
        analyze_events(invalid_input)


# --------------------------------------------------
# INVALID EVENT OBJECT TESTS
# --------------------------------------------------

def test_rejects_event_without_action_attribute():
    event = SimpleNamespace(filename="sample.txt")

    with pytest.raises(ValueError, match="action attribute"):
        analyze_events([event])


def test_rejects_non_string_event_action():
    event = SimpleNamespace(action=123)

    with pytest.raises(TypeError, match="must be a string"):
        analyze_events([event])


def test_rejects_unsupported_event_action():
    event = make_event("ENCRYPTED")

    with pytest.raises(ValueError, match="Unsupported event action"):
        analyze_events([event])


def test_rejects_invalid_action_after_valid_events():
    events = [
        make_event("MODIFIED"),
        make_event("RENAMED"),
        make_event("INVALID")
    ]

    with pytest.raises(ValueError):
        analyze_events(events)


# --------------------------------------------------
# VALID ITERABLE TESTS
# --------------------------------------------------

def test_accepts_generator_input():
    events = (
        make_event("MODIFIED")
        for _ in range(4)
    )

    result = analyze_events(events)

    assert result["counts"]["modified"] == 4
    assert result["counts"]["total"] == 4


def test_accepts_read_events():
    events = [
        make_event("READ"),
        make_event("MODIFIED")
    ]

    result = analyze_events(events)

    assert result["counts"]["total"] == 2
    assert result["counts"]["modified"] == 1


def test_read_events_do_not_add_operation_score():
    events = [
        make_event("READ"),
        make_event("READ")
    ]

    result = analyze_events(events)

    assert result["score"] == 0
    assert result["band"] == "LOW"


# --------------------------------------------------
# INPUT INTEGRITY TESTS
# --------------------------------------------------

def test_analysis_does_not_modify_input_list():
    events = [
        make_event("MODIFIED"),
        make_event("RENAMED"),
        make_event("DELETED")
    ]

    original_events = events.copy()

    analyze_events(events)

    assert events == original_events


def test_generator_is_consumed_only_once():
    events = (
        make_event("MODIFIED")
        for _ in range(3)
    )

    result = analyze_events(events)

    assert result["counts"]["modified"] == 3
    assert result["counts"]["total"] == 3


def test_empty_generator_returns_low_risk():
    events = (event for event in [])

    result = analyze_events(events)

    assert result["score"] == 0
    assert result["band"] == "LOW"
    assert result["findings"] == []

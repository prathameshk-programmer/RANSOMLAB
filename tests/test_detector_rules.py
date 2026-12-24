
from types import SimpleNamespace

import pytest

from ransomlab.detector import analyze_events


def make_events(modified=0, renamed=0, deleted=0, read=0):
    """Create synthetic events for detection-rule boundary tests."""

    events = []

    for _ in range(modified):
        events.append(SimpleNamespace(action="MODIFIED"))

    for _ in range(renamed):
        events.append(SimpleNamespace(action="RENAMED"))

    for _ in range(deleted):
        events.append(SimpleNamespace(action="DELETED"))

    for _ in range(read):
        events.append(SimpleNamespace(action="READ"))

    return events


def get_finding_ids(events):
    analysis = analyze_events(events)
    return [
        finding["id"]
        for finding in analysis["findings"]
    ]


# --------------------------------------------------
# R001 - MODIFICATION THRESHOLD
# --------------------------------------------------

def test_r001_triggers_at_exact_threshold():
    assert "R001" in get_finding_ids(
        make_events(modified=5)
    )


def test_r001_does_not_trigger_below_threshold():
    assert "R001" not in get_finding_ids(
        make_events(modified=4)
    )


def test_r001_remains_valid_with_unrelated_read_events():
    assert "R001" in get_finding_ids(
        make_events(modified=5, read=1)
    )


# --------------------------------------------------
# R002 - DELETION THRESHOLD
# --------------------------------------------------

def test_r002_triggers_at_exact_threshold():
    assert "R002" in get_finding_ids(
        make_events(deleted=2)
    )


def test_r002_does_not_trigger_below_threshold():
    assert "R002" not in get_finding_ids(
        make_events(deleted=1)
    )


def test_r002_remains_valid_with_unrelated_read_events():
    assert "R002" in get_finding_ids(
        make_events(deleted=2, read=1)
    )


# --------------------------------------------------
# R003 - RENAME THRESHOLD
# --------------------------------------------------

def test_r003_triggers_at_exact_threshold():
    assert "R003" in get_finding_ids(
        make_events(renamed=3)
    )


def test_r003_does_not_trigger_below_threshold():
    assert "R003" not in get_finding_ids(
        make_events(renamed=2)
    )


def test_r003_remains_valid_with_unrelated_read_events():
    assert "R003" in get_finding_ids(
        make_events(renamed=3, read=1)
    )


# --------------------------------------------------
# R004 - TOTAL EVENT VOLUME THRESHOLD
# --------------------------------------------------

def test_r004_triggers_at_exact_threshold():
    assert "R004" in get_finding_ids(
        make_events(read=10)
    )


def test_r004_does_not_trigger_below_threshold():
    assert "R004" not in get_finding_ids(
        make_events(read=9)
    )


def test_r004_detects_volume_without_modification_activity():
    events = make_events(read=10)

    result = analyze_events(events)

    assert "R004" in [
        finding["id"]
        for finding in result["findings"]
    ]

    assert result["counts"]["modified"] == 0
    assert result["counts"]["renamed"] == 0
    assert result["counts"]["deleted"] == 0
    assert result["counts"]["total"] == 10


# --------------------------------------------------
# R005 - COMBINED BEHAVIOUR THRESHOLD
# --------------------------------------------------

def test_r005_triggers_at_exact_threshold():
    assert "R005" in get_finding_ids(
        make_events(
            modified=4,
            renamed=2,
            deleted=1,
        )
    )


@pytest.mark.parametrize(
    "modified,renamed,deleted",
    [
        (3, 2, 1),
        (4, 1, 1),
        (4, 2, 0),
    ],
)
def test_r005_does_not_trigger_when_any_requirement_is_missing(
    modified,
    renamed,
    deleted,
):
    findings = get_finding_ids(
        make_events(
            modified=modified,
            renamed=renamed,
            deleted=deleted,
        )
    )

    assert "R005" not in findings


def test_r005_remains_valid_with_unrelated_read_events():
    assert "R005" in get_finding_ids(
        make_events(
            modified=4,
            renamed=2,
            deleted=1,
            read=1,
        )
    )


# --------------------------------------------------
# RULE ISOLATION TESTS
# --------------------------------------------------

@pytest.mark.parametrize(
    "events,expected_rule",
    [
        (make_events(modified=5), "R001"),
        (make_events(deleted=2), "R002"),
        (make_events(renamed=3), "R003"),
        (make_events(read=10), "R004"),
        (
            make_events(modified=4, renamed=2, deleted=1),
            "R005",
        ),
    ],
)
def test_exact_rule_threshold_does_not_trigger_other_rules(
    events,
    expected_rule,
):
    findings = get_finding_ids(events)

    assert findings == [expected_rule]


def test_read_events_do_not_trigger_file_operation_rules():
    findings = get_finding_ids(
        make_events(read=5)
    )

    assert findings == []


def test_detection_rules_return_unique_finding_ids():
    findings = get_finding_ids(
        make_events(
            modified=8,
            renamed=5,
            deleted=3,
        )
    )

    assert len(findings) == len(set(findings))


from types import SimpleNamespace

import pytest

from ransomlab.detector import analyze_events


def make_events(modified=0, renamed=0, deleted=0):
    """Create synthetic events for detection-engine testing."""
    events = []

    for _ in range(modified):
        events.append(SimpleNamespace(action="MODIFIED"))

    for _ in range(renamed):
        events.append(SimpleNamespace(action="RENAMED"))

    for _ in range(deleted):
        events.append(SimpleNamespace(action="DELETED"))

    return events


def get_finding_ids(analysis):
    return [finding["id"] for finding in analysis["findings"]]


# --------------------------------------------------
# BASIC ANALYSIS TESTS
# --------------------------------------------------

def test_empty_event_list_returns_zero_risk():
    result = analyze_events([])

    assert result["score"] == 0
    assert result["band"] == "LOW"
    assert result["counts"] == {
        "modified": 0,
        "renamed": 0,
        "deleted": 0,
        "total": 0
    }
    assert result["findings"] == []


def test_analysis_counts_all_event_types():
    result = analyze_events(make_events(4, 2, 1))

    assert result["counts"] == {
        "modified": 4,
        "renamed": 2,
        "deleted": 1,
        "total": 7
    }


def test_modified_events_receive_correct_base_weight():
    result = analyze_events(make_events(modified=1))

    assert result["score"] == 3


def test_renamed_events_receive_correct_base_weight():
    result = analyze_events(make_events(renamed=1))

    assert result["score"] == 5


def test_deleted_events_receive_correct_base_weight():
    result = analyze_events(make_events(deleted=1))

    assert result["score"] == 8


# --------------------------------------------------
# WEIGHTED SCORING TESTS
# --------------------------------------------------

def test_volume_adjustment_applies_after_five_events():
    result = analyze_events(make_events(modified=6))

    assert result["score"] == 20


def test_first_bonus_condition_is_applied():
    result = analyze_events(make_events(modified=4, renamed=2))

    # 12 + 10 + 2 volume adjustment + 10 bonus
    assert result["score"] == 34


def test_second_bonus_condition_is_applied():
    result = analyze_events(make_events(modified=4, deleted=1))

    # 12 + 8 + 8 bonus
    assert result["score"] == 28


def test_third_bonus_condition_is_applied():
    result = analyze_events(make_events(renamed=3, deleted=1))

    # 15 + 8 + 7 bonus
    assert result["score"] == 30


def test_all_bonus_conditions_are_applied_together():
    result = analyze_events(make_events(4, 3, 1))

    # Base: 12 + 15 + 8 + 6 volume adjustment
    # Bonuses: 10 + 8 + 7
    assert result["score"] == 66


def test_risk_score_never_exceeds_100():
    result = analyze_events(make_events(30, 30, 30))

    assert result["score"] == 100


def test_risk_score_is_an_integer():
    result = analyze_events(make_events(4, 2, 1))

    assert isinstance(result["score"], int)


# --------------------------------------------------
# RISK CLASSIFICATION TESTS
# --------------------------------------------------

@pytest.mark.parametrize(
    "events, expected_score, expected_band",
    [
        (make_events(0, 5, 0), 25, "ELEVATED"),
        (make_events(0, 0, 6), 50, "HIGH"),
        (make_events(0, 4, 5), 75, "CRITICAL"),
    ]
)
def test_exact_risk_classification_boundaries(
    events,
    expected_score,
    expected_band
):
    result = analyze_events(events)

    assert result["score"] == expected_score
    assert result["band"] == expected_band


@pytest.mark.parametrize(
    "events, expected_band",
    [
        (make_events(1), "LOW"),
        (make_events(0, 4, 0), "LOW"),
        (make_events(0, 5, 0), "ELEVATED"),
        (make_events(0, 0, 6), "HIGH"),
        (make_events(0, 4, 5), "CRITICAL"),
    ]
)
def test_risk_classification_for_different_activity_levels(
    events,
    expected_band
):
    result = analyze_events(events)

    assert result["band"] == expected_band


# --------------------------------------------------
# DETECTION RULE TESTS
# --------------------------------------------------

def test_rule_r001_detects_rapid_file_modification():
    result = analyze_events(make_events(modified=5))

    assert "R001" in get_finding_ids(result)


def test_rule_r002_detects_repeated_file_deletion():
    result = analyze_events(make_events(deleted=2))

    assert "R002" in get_finding_ids(result)


def test_rule_r003_detects_repeated_rename_activity():
    result = analyze_events(make_events(renamed=3))

    assert "R003" in get_finding_ids(result)


def test_rule_r004_detects_high_volume_activity():
    result = analyze_events(make_events(modified=10))

    assert "R004" in get_finding_ids(result)


def test_rule_r005_detects_combined_suspicious_behaviour():
    result = analyze_events(make_events(4, 2, 1))

    assert "R005" in get_finding_ids(result)


def test_all_five_detection_rules_can_trigger():
    result = analyze_events(make_events(5, 3, 2))

    assert get_finding_ids(result) == [
        "R001",
        "R002",
        "R003",
        "R004",
        "R005"
    ]


def test_findings_contain_required_information():
    result = analyze_events(make_events(5, 3, 2))

    for finding in result["findings"]:
        assert "id" in finding
        assert "name" in finding
        assert "severity" in finding
        assert "description" in finding
        assert "evidence" in finding


def test_findings_follow_detection_rule_order():
    result = analyze_events(make_events(5, 3, 2))

    assert get_finding_ids(result) == [
        "R001",
        "R002",
        "R003",
        "R004",
        "R005"
    ]


# --------------------------------------------------
# RELIABILITY AND CONSISTENCY TESTS
# --------------------------------------------------

def test_repeated_analysis_returns_identical_results():
    events = make_events(4, 2, 1)

    first_result = analyze_events(events)
    second_result = analyze_events(events)

    assert first_result == second_result


def test_analysis_does_not_modify_original_events():
    events = make_events(4, 2, 1)

    original_actions = [event.action for event in events]

    analyze_events(events)

    assert [event.action for event in events] == original_actions


def test_analysis_preserves_event_count():
    events = make_events(7, 4, 3)

    result = analyze_events(events)

    assert result["counts"]["total"] == len(events)


def test_analysis_returns_expected_top_level_structure():
    result = analyze_events(make_events(4, 2, 1))

    assert set(result.keys()) == {
        "score",
        "band",
        "findings",
        "counts"
    }


def test_analysis_does_not_duplicate_detection_rules():
    result = analyze_events(make_events(5, 3, 2))

    finding_ids = get_finding_ids(result)

    assert len(finding_ids) == len(set(finding_ids))

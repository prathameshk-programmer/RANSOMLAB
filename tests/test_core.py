
import pytest

from ransomlab.engine import PROFILES, generate_events
from ransomlab.detector import analyze_events
from ransomlab.models import SecurityEvent
from ransomlab.storage import (
    SAMPLE_DIR,
    ensure_sample_files,
    create_snapshot,
    restore_snapshot
)
from ransomlab.integrity import create_manifest, verify_manifest


# --------------------------------------------------
# TEST HELPERS
# --------------------------------------------------

def make_events(action, count, profile="Test Profile"):
    """Create predictable synthetic events for testing."""
    return [
        SecurityEvent.create(
            action=action,
            filename=f"test_file_{i}.txt",
            department="Testing",
            profile=profile
        )
        for i in range(count)
    ]


def make_mixed_events():
    """Create a predictable combination of suspicious events."""
    return (
        make_events("MODIFIED", 4)
        + make_events("RENAMED", 2)
        + make_events("DELETED", 1)
    )


# --------------------------------------------------
# SIMULATION ENGINE TESTS
# --------------------------------------------------

def test_all_profiles_generate_events():
    for profile in PROFILES:
        events = generate_events(profile)

        assert len(events) > 0
        assert all(event.profile == profile for event in events)


def test_invalid_profile_is_rejected():
    with pytest.raises(ValueError):
        generate_events("Unknown Profile")


# --------------------------------------------------
# DETECTION ENGINE TESTS
# --------------------------------------------------

def test_detection_result_structure():
    events = generate_events("Rapid File Churn")
    result = analyze_events(events)

    assert 0 <= result["score"] <= 100
    assert result["band"] in {
        "LOW", "ELEVATED", "HIGH", "CRITICAL"
    }
    assert result["counts"]["total"] == len(events)
    assert isinstance(result["findings"], list)


def test_empty_events_produce_zero_risk():
    result = analyze_events([])

    assert result["score"] == 0
    assert result["band"] == "LOW"
    assert result["findings"] == []
    assert result["counts"] == {
        "modified": 0,
        "renamed": 0,
        "deleted": 0,
        "total": 0
    }


def test_benign_profile_has_low_risk():
    events = generate_events("Benign Bulk Operation")
    result = analyze_events(events)

    assert result["band"] == "LOW"


def test_weighted_risk_score_calculation():
    events = make_mixed_events()
    result = analyze_events(events)

    # MODIFIED: 4 * 3 = 12
    # RENAMED:  2 * 5 = 10
    # DELETED:  1 * 8 = 8
    # Volume:   (7 - 5) * 2 = 4
    # Bonuses:  10 + 8
    # Total:    52

    assert result["score"] == 52
    assert result["band"] == "HIGH"


@pytest.mark.parametrize(
    "events, expected_band",
    [
        ([], "LOW"),
        (make_events("MODIFIED", 9), "ELEVATED"),
        (make_events("RENAMED", 10), "HIGH"),
        (make_events("RENAMED", 15), "CRITICAL"),
    ]
)
def test_all_risk_classifications(events, expected_band):
    result = analyze_events(events)

    assert result["band"] == expected_band


def test_risk_score_never_exceeds_100():
    events = make_events("DELETED", 30)
    result = analyze_events(events)

    assert result["score"] == 100


def test_detection_event_counts_are_accurate():
    events = make_mixed_events()
    result = analyze_events(events)

    assert result["counts"] == {
        "modified": 4,
        "renamed": 2,
        "deleted": 1,
        "total": 7
    }


@pytest.mark.parametrize(
    "events, expected_rule",
    [
        (make_events("MODIFIED", 5), "R001"),
        (make_events("DELETED", 2), "R002"),
        (make_events("RENAMED", 3), "R003"),
        (make_events("READ", 10), "R004"),
        (make_mixed_events(), "R005"),
    ]
)
def test_individual_detection_rules(events, expected_rule):
    result = analyze_events(events)

    triggered_rules = [
        finding["id"]
        for finding in result["findings"]
    ]

    assert triggered_rules == [expected_rule]


def test_detection_findings_contain_required_fields():
    result = analyze_events(make_mixed_events())

    assert len(result["findings"]) > 0

    for finding in result["findings"]:
        assert "id" in finding
        assert "name" in finding
        assert "severity" in finding
        assert "description" in finding
        assert "evidence" in finding


# --------------------------------------------------
# FILE INTEGRITY TESTS
# --------------------------------------------------

def test_manifest_creation_and_verification():
    ensure_sample_files()

    result = create_manifest()
    verified = verify_manifest()

    assert result["total"] == 6
    assert verified["unchanged"] == 6
    assert verified["modified"] == 0
    assert verified["missing"] == 0
    assert verified["added"] == 0


# --------------------------------------------------
# BACKUP AND RECOVERY TESTS
# --------------------------------------------------

def test_snapshot_and_restore():
    ensure_sample_files()

    snapshot_count = create_snapshot()
    assert snapshot_count == 6

    test_file = SAMPLE_DIR / "finance_report.txt"
    original = test_file.read_text(encoding="utf-8")

    try:
        test_file.write_text(
            "Temporary test modification",
            encoding="utf-8"
        )

        restored_count = restore_snapshot()

        assert restored_count == 6
        assert test_file.read_text(encoding="utf-8") == original

    finally:
        restore_snapshot()

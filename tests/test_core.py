
from pathlib import Path

from ransomlab.engine import PROFILES, generate_events
from ransomlab.detector import analyze_events
from ransomlab.storage import (
    SAMPLE_DIR,
    SNAPSHOT_DIR,
    ensure_sample_files,
    create_snapshot,
    restore_snapshot
)
from ransomlab.integrity import create_manifest, verify_manifest


def test_all_profiles_generate_events():
    for profile in PROFILES:
        events = generate_events(profile)
        assert len(events) > 0
        assert all(event.profile == profile for event in events)


def test_invalid_profile_is_rejected():
    try:
        generate_events("Unknown Profile")
    except ValueError:
        pass
    else:
        raise AssertionError("Invalid profile was not rejected.")


def test_detection_result_structure():
    events = generate_events("Rapid File Churn")
    result = analyze_events(events)

    assert 0 <= result["score"] <= 100
    assert result["band"] in {
        "LOW", "ELEVATED", "HIGH", "CRITICAL"
    }
    assert result["counts"]["total"] == len(events)
    assert isinstance(result["findings"], list)


def test_benign_profile_has_low_risk():
    events = generate_events("Benign Bulk Operation")
    result = analyze_events(events)

    assert result["band"] == "LOW"


def test_manifest_creation_and_verification():
    ensure_sample_files()

    result = create_manifest()
    verified = verify_manifest()

    assert result["total"] == 6
    assert verified["unchanged"] == 6
    assert verified["modified"] == 0
    assert verified["missing"] == 0
    assert verified["added"] == 0


def test_snapshot_and_restore():
    ensure_sample_files()

    snapshot_count = create_snapshot()
    assert snapshot_count == 6

    test_file = SAMPLE_DIR / "finance_report.txt"
    original = test_file.read_text(encoding="utf-8")

    try:
        test_file.write_text("Temporary test modification", encoding="utf-8")
        restored_count = restore_snapshot()

        assert restored_count == 6
        assert test_file.read_text(encoding="utf-8") == original
    finally:
        restore_snapshot()

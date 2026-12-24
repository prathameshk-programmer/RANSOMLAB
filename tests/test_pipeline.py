
import pytest

from ransomlab.engine import (
    PROFILES,
    SAMPLE_FILENAMES,
    DEPARTMENTS,
    generate_events,
)
from ransomlab.detector import analyze_events
from ransomlab.report import build_report
from ransomlab.models import VALID_ACTIONS


VALID_BANDS = {
    "LOW",
    "ELEVATED",
    "HIGH",
    "CRITICAL",
}


# --------------------------------------------------
# END-TO-END SIMULATION PIPELINE TESTS
# --------------------------------------------------

@pytest.mark.parametrize("profile", PROFILES)
def test_complete_simulation_pipeline(profile):
    """Test event generation, detection and report generation."""

    # Step 1: Generate synthetic events.
    events = generate_events(profile)

    assert isinstance(events, list)
    assert len(events) > 0

    # Step 2: Validate generated event information.
    for event in events:
        assert event.action in VALID_ACTIONS
        assert event.filename in SAMPLE_FILENAMES
        assert event.department in DEPARTMENTS
        assert event.profile == profile
        assert event.timestamp

    # Step 3: Analyse generated events.
    analysis = analyze_events(events)

    assert 0 <= analysis["score"] <= 100
    assert analysis["band"] in VALID_BANDS

    counts = analysis["counts"]

    assert counts["total"] == len(events)

    assert counts["modified"] == sum(
        event.action == "MODIFIED" for event in events
    )

    assert counts["renamed"] == sum(
        event.action == "RENAMED" for event in events
    )

    assert counts["deleted"] == sum(
        event.action == "DELETED" for event in events
    )

    # Step 4: Generate the security report.
    report = build_report(analysis, events)

    assert isinstance(report, str)
    assert "RANSOMLAB" in report
    assert "THREAT ASSESSMENT" in report
    assert "ACTIVITY SUMMARY" in report
    assert "DETECTION FINDINGS" in report
    assert "SAFETY NOTICE" in report

    # Step 5: Verify report analysis information.
    assert f"Risk Score: {analysis['score']}/100" in report
    assert f"Risk Classification: {analysis['band']}" in report
    assert f"Total Events: {len(events)}" in report

    # Step 6: Verify generated event details in report.
    for event in events:
        event_record = (
            f"{event.timestamp} | {event.action} | "
            f"{event.filename} | {event.department}"
        )

        assert event_record in report


# --------------------------------------------------
# CUSTOM FILENAME PIPELINE TESTS
# --------------------------------------------------

def test_pipeline_with_custom_filenames():
    """Verify that custom filenames survive the complete pipeline."""

    filenames = [
        "integration_alpha.txt",
        "integration_beta.txt",
    ]

    events = generate_events(
        "Rapid File Churn",
        filenames=filenames,
    )

    assert len(events) > 0

    assert all(
        event.filename in filenames
        for event in events
    )

    analysis = analyze_events(events)
    report = build_report(analysis, events)

    assert analysis["counts"]["total"] == len(events)

    for filename in filenames:
        if any(event.filename == filename for event in events):
            assert filename in report


# --------------------------------------------------
# EMPTY EVENT PIPELINE TESTS
# --------------------------------------------------

def test_empty_event_pipeline():
    """Verify that empty activity produces a valid security report."""

    events = []

    analysis = analyze_events(events)

    assert analysis["score"] == 0
    assert analysis["band"] == "LOW"
    assert analysis["findings"] == []

    report = build_report(analysis, events)

    assert "Risk Score: 0/100" in report
    assert "Risk Classification: LOW" in report
    assert "Total Events: 0" in report
    assert "No detection rules were triggered." in report
    assert "SAFETY NOTICE" in report

    assert "EVENT LOG" not in report


# --------------------------------------------------
# REPORT CONSISTENCY TESTS
# --------------------------------------------------

@pytest.mark.parametrize("profile", PROFILES)
def test_pipeline_report_preserves_event_count(profile):
    """Verify report event totals remain consistent."""

    events = generate_events(profile)

    analysis = analyze_events(events)
    report = build_report(analysis, events)

    assert analysis["counts"]["total"] == len(events)

    event_log = report.split("EVENT LOG", 1)[1]

    event_lines = [
        line
        for line in event_log.splitlines()
        if " | " in line
    ]

    assert len(event_lines) == len(events)


def test_pipeline_does_not_modify_generated_events():
    """Verify analysis and reporting do not alter generated events."""

    events = generate_events("Rapid File Churn")

    original_events = [
        event.to_dict()
        for event in events
    ]

    analysis = analyze_events(events)
    build_report(analysis, events)

    updated_events = [
        event.to_dict()
        for event in events
    ]

    assert updated_events == original_events

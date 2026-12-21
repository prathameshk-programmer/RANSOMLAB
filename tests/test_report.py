
import pytest

from ransomlab.report import build_report
from ransomlab.models import SecurityEvent


# --------------------------------------------------
# TEST DATA
# --------------------------------------------------

def make_analysis(
    score=52,
    band="HIGH",
    modified=4,
    renamed=2,
    deleted=1,
    findings=None
):
    """Create predictable analysis data for report testing."""

    if findings is None:
        findings = [
            {
                "id": "R005",
                "name": "Suspicious File Activity",
                "severity": "HIGH",
                "description": "Multiple suspicious operations detected.",
                "evidence": "Modified, renamed and deleted file activity."
            }
        ]

    return {
        "score": score,
        "band": band,
        "counts": {
            "total": modified + renamed + deleted,
            "modified": modified,
            "renamed": renamed,
            "deleted": deleted
        },
        "findings": findings
    }


def make_event():
    """Create a synthetic security event."""
    return SecurityEvent.create(
        action="MODIFIED",
        filename="finance_report.txt",
        department="Finance",
        profile="Test Profile"
    )


# --------------------------------------------------
# BASIC REPORT GENERATION
# --------------------------------------------------

def test_report_returns_string():
    report = build_report(make_analysis())

    assert isinstance(report, str)
    assert len(report) > 0


def test_report_contains_correct_title():
    report = build_report(make_analysis())

    assert "RANSOMLAB" in report
    assert "SECURITY ANALYSIS REPORT" in report


def test_report_contains_risk_score_and_classification():
    report = build_report(
        make_analysis(score=85, band="CRITICAL")
    )

    assert "Risk Score: 85/100" in report
    assert "Risk Classification: CRITICAL" in report


def test_report_contains_activity_counts():
    report = build_report(
        make_analysis(
            modified=4,
            renamed=2,
            deleted=1
        )
    )

    assert "Total Events: 7" in report
    assert "Modified: 4" in report
    assert "Renamed: 2" in report
    assert "Deleted: 1" in report


# --------------------------------------------------
# DETECTION FINDING TESTS
# --------------------------------------------------

def test_report_contains_detection_findings():
    report = build_report(make_analysis())

    assert "DETECTION FINDINGS" in report
    assert "R005" in report
    assert "Suspicious File Activity" in report
    assert "Severity: HIGH" in report
    assert "Evidence:" in report


def test_report_handles_empty_findings():
    analysis = make_analysis(findings=[])

    report = build_report(analysis)

    assert "No detection rules were triggered." in report


def test_report_handles_multiple_findings():
    analysis = make_analysis(
        findings=[
            {
                "id": "R001",
                "name": "High Modification Activity",
                "severity": "MEDIUM",
                "evidence": "Multiple modifications detected."
            },
            {
                "id": "R002",
                "name": "File Deletion Activity",
                "severity": "HIGH",
                "evidence": "Multiple deletions detected."
            }
        ]
    )

    report = build_report(analysis)

    assert "R001" in report
    assert "R002" in report
    assert "High Modification Activity" in report
    assert "File Deletion Activity" in report


# --------------------------------------------------
# EVENT LOG TESTS
# --------------------------------------------------

def test_report_includes_event_log():
    event = make_event()

    report = build_report(
        make_analysis(),
        events=[event]
    )

    assert "EVENT LOG" in report
    assert "MODIFIED" in report
    assert "finance_report.txt" in report
    assert "Finance" in report


def test_report_without_events_omits_event_log():
    report = build_report(make_analysis(), events=[])

    assert "EVENT LOG" not in report


def test_report_accepts_none_as_events():
    report = build_report(make_analysis(), events=None)

    assert isinstance(report, str)
    assert "THREAT ASSESSMENT" in report


# --------------------------------------------------
# SAFETY NOTICE TESTS
# --------------------------------------------------

def test_report_contains_educational_safety_notice():
    report = build_report(make_analysis())

    assert "SAFETY NOTICE" in report
    assert "educational" in report
    assert "real ransomware" in report


# --------------------------------------------------
# ANALYSIS VALIDATION TESTS
# --------------------------------------------------

def test_report_rejects_non_dictionary_analysis():
    with pytest.raises(ValueError, match="dictionary"):
        build_report("invalid analysis")


@pytest.mark.parametrize(
    "missing_field",
    ["score", "band", "counts", "findings"]
)
def test_report_rejects_missing_analysis_fields(missing_field):
    analysis = make_analysis()
    del analysis[missing_field]

    with pytest.raises(ValueError, match="missing analysis field"):
        build_report(analysis)


def test_report_rejects_invalid_counts_container():
    analysis = make_analysis()
    analysis["counts"] = []

    with pytest.raises(ValueError, match="counts must be a dictionary"):
        build_report(analysis)


@pytest.mark.parametrize(
    "invalid_count",
    [-1, 1.5, "five", True]
)
def test_report_rejects_invalid_event_counts(invalid_count):
    analysis = make_analysis()
    analysis["counts"]["modified"] = invalid_count

    with pytest.raises(ValueError, match="Invalid event count"):
        build_report(analysis)


def test_report_rejects_missing_count():
    analysis = make_analysis()
    del analysis["counts"]["modified"]

    with pytest.raises(ValueError, match="missing count"):
        build_report(analysis)


@pytest.mark.parametrize(
    "invalid_score",
    [-1, 101, 50.5, "high", True]
)
def test_report_rejects_invalid_risk_scores(invalid_score):
    analysis = make_analysis()
    analysis["score"] = invalid_score

    with pytest.raises(ValueError, match="Risk score"):
        build_report(analysis)


def test_report_rejects_non_string_risk_classification():
    analysis = make_analysis()
    analysis["band"] = 100

    with pytest.raises(ValueError, match="classification must be text"):
        build_report(analysis)


def test_report_rejects_non_list_findings():
    analysis = make_analysis()
    analysis["findings"] = {}

    with pytest.raises(ValueError, match="findings must be a list"):
        build_report(analysis)


# --------------------------------------------------
# FINDING AND EVENT VALIDATION
# --------------------------------------------------

def test_report_rejects_non_dictionary_finding():
    analysis = make_analysis(findings=["invalid finding"])

    with pytest.raises(ValueError, match="Invalid detection finding"):
        build_report(analysis)


@pytest.mark.parametrize(
    "missing_field",
    ["id", "name", "severity", "evidence"]
)
def test_report_rejects_incomplete_findings(missing_field):
    finding = {
        "id": "R001",
        "name": "Test Finding",
        "severity": "HIGH",
        "evidence": "Synthetic evidence"
    }

    del finding[missing_field]

    analysis = make_analysis(findings=[finding])

    with pytest.raises(ValueError, match="is missing"):
        build_report(analysis)


def test_report_rejects_event_with_missing_attributes():
    class InvalidEvent:
        pass

    with pytest.raises(
        ValueError,
        match="missing report information"
    ):
        build_report(
            make_analysis(),
            events=[InvalidEvent()]
        )

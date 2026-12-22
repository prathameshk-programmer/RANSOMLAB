
# RANSOMLAB – Development Notes

## Project Information

**Project:** RANSOMLAB – Blackout Edition

**Category:** Educational Cybersecurity / Defensive Security

**Primary Language:** Python

**GUI Framework:** PySide6

**Testing Framework:** Pytest

## Project Overview

RANSOMLAB is an educational ransomware-behaviour simulation and defensive analysis platform.

It demonstrates synthetic file activity generation, rule-based behavioural detection, risk classification, file integrity monitoring and controlled recovery workflows.

The application uses synthetic data rather than implementing actual ransomware functionality.

## Main Modules

| Module | Responsibility |
|---|---|
| `models.py` | Security event representation and input validation |
| `engine.py` | Synthetic activity generation |
| `detector.py` | Behavioural analysis and risk scoring |
| `integrity.py` | SHA-256 integrity monitoring |
| `storage.py` | Sample-file preparation and recovery operations |
| `report.py` | Analysis report generation |
| `logging_config.py` | Application logging configuration |
| `ui.py` | PySide6 graphical interface |
| `main.py` | Application startup |

## Main Development Objectives

1. Reliable application startup.
2. Controlled synthetic activity simulation.
3. Behavioural detection rules.
4. Risk classification.
5. SHA-256 integrity monitoring.
6. Controlled recovery snapshots.
7. Security analytics.
8. Report generation.
9. Automated testing.
10. Security documentation and GitHub maintenance.

## Input Validation

The event model validates:

- Supported event actions.
- Required string fields.
- Filename values.
- Empty and whitespace-only inputs.
- Directory separators and invalid filename values.

The simulation engine validates:

- Supported simulation profiles.
- Filename collection types.
- Individual filename entries.
- Empty filename collections.

Invalid inputs are rejected with appropriate exceptions.

## File Operation Protections

The storage workflow includes:

- Directory path validation.
- Source and destination overlap checks.
- Symbolic-link and junction checks.
- Regular-file checks.
- Destination validation.
- Controlled snapshot creation and restoration.

The integrity module uses SHA-256 hashes and validates the designated sample directory and manifest data.

## Safety Boundaries

- No real ransomware implementation.
- No destructive encryption.
- No arbitrary system-wide file operations.
- No unauthorized network activity.
- No live endpoint monitoring.
- Recovery is intended for controlled project sample data.
- Simulations use synthetic security events.

## Automated Testing

The project uses Pytest to test:

- Core application behaviour.
- Detection rules and risk scoring.
- File integrity operations.
- Snapshot creation and restoration.
- Report generation.
- Application logging.
- Input validation.
- File operation security checks.

Some symbolic-link tests may be skipped on Windows systems where the account lacks permission to create symbolic links.

## Current Development Status

The project has completed several rounds of implementation, testing and documentation improvements.

Recent development work includes:

- Expanded automated test coverage.
- Detection engine validation.
- Application logging and diagnostics.
- File operation security checks.
- Input validation for security events.
- Recovery and detection documentation.

## Future Development

Potential improvements include:

- Additional security tests.
- More detailed event correlation.
- Enhanced recovery history.
- Improved investigation reporting.
- Additional defensive analysis capabilities.
- Further documentation and code quality improvements.

---

**RANSOMLAB – Simulate. Analyse. Detect. Recover.**

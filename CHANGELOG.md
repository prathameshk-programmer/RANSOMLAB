
# RANSOMLAB – Changelog

All notable project updates are documented in this file.

## [2.0.0] – Blackout Edition

### Added
- Interactive PySide6 desktop dashboard.
- Synthetic ransomware-like file activity simulation.
- Multiple behavioural simulation profiles.
- Rule-based threat detection and risk scoring.
- Security event monitoring and analysis.
- SHA-256 file integrity verification.
- Sample-file snapshot and recovery workflow.
- Security report generation.
- Dashboard session clearing functionality.
- Rotating application logging.
- Automated tests for core modules and security controls.
- Security model and technical documentation.

### Improved
- Input validation for security events and simulation profiles.
- Detection engine input validation.
- File-operation path validation and symlink protections.
- Snapshot and recovery operation safety.
- Logging handler reconfiguration and duplicate-handler prevention.
- Error handling across storage, integrity and reporting modules.
- Dependency management and installation instructions.
- README architecture, screenshots and documentation links.
- Git ignore configuration and repository organisation.

### Security and Scope
- Uses synthetic events for educational simulation.
- Does not deploy actual ransomware or encrypt real user files.
- Detection is rule-based and intended for learning and demonstration.
- Recovery operations are designed around project sample files.
- Includes automated checks for selected storage and input-validation risks.

### Testing
- Expanded automated test coverage across application modules.
- Added detection, model, engine and storage security validation tests.
- Added logging reconfiguration tests.
- Windows symbolic-link tests may be skipped when the operating system does not grant the required permissions.

---

*RANSOMLAB – Simulate. Analyse. Detect. Recover.*

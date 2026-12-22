
# RANSOMLAB – Security Model

## 1. Purpose

This document describes the security boundaries, validation controls and limitations of RANSOMLAB.

RANSOMLAB is designed as an educational cybersecurity project that demonstrates ransomware-like behavioural patterns through synthetic events.

It is not intended to operate as a production endpoint security solution.

## 2. Security Objectives

The project aims to:

- Demonstrate suspicious file activity patterns.
- Analyse synthetic security events.
- Validate user and simulation inputs.
- Restrict file operations to designated project data.
- Demonstrate file integrity verification.
- Provide controlled snapshot and restoration workflows.
- Maintain application logs for troubleshooting.

## 3. Application Trust Boundaries

The project operates across three main areas:

### Simulation Layer

Generates synthetic security events using predefined behavioural profiles.

It does not encrypt real files or perform live malware activity.

### Analysis Layer

Processes generated events using predefined detection rules and calculates a behavioural risk score.

The analysis output is educational and should not be treated as a confirmed security incident.

### Storage Layer

Works with designated sample files, recovery snapshots and integrity manifests.

Its operations include path validation, file-type checks and destination validation.

## 4. Input Validation Controls

The event model validates:

- Action values.
- Filename values.
- Department values.
- Simulation profile values.
- Required string fields.

The simulation engine validates:

- Profile selection.
- Filename collection types.
- Individual filename entries.
- Empty collections.
- Invalid filename paths.

Invalid inputs are rejected using Python exceptions instead of being silently accepted.

## 5. File Operation Security

The storage module applies protective checks before performing snapshot and restoration operations.

These include:

- Checking path components for symbolic links and junctions.
- Rejecting overlapping source and destination directories.
- Rejecting symbolic-link destinations.
- Rejecting directory destinations where a regular file is expected.
- Skipping symbolic links and non-regular files during copy operations.
- Validating existing synthetic sample-file entries.

The integrity module restricts monitoring to the designated sample directory and validates manifest filenames and SHA-256 hash values.

## 6. Logging and Diagnostics

RANSOMLAB uses application logging to record important operational events.

The logging system uses a rotating file handler with:

- A configured maximum log-file size.
- A limited number of backup log files.
- UTF-8 encoding.
- Application initialization and shutdown messages.
- Operational and error diagnostics.

Logs support debugging and development review.

They are not a substitute for a centralized security monitoring system.

## 7. Security Limitations

RANSOMLAB has important limitations:

- It does not provide operating-system-level sandboxing.
- It does not monitor live endpoint activity.
- It does not implement actual ransomware detection.
- It does not guarantee protection against every filesystem attack.
- Path validation and copying are not an atomic security operation; filesystem changes between checks and operations may still create race-condition risks.
- It does not provide production-grade backup guarantees.
- Its detection engine uses predefined rules rather than a trained machine-learning model.

## 8. Safe Usage Guidelines

Users should:

1. Use the designated synthetic sample files.
2. Avoid pointing the application at personal or system directories.
3. Keep independent backups of important data.
4. Review generated reports as educational analysis.
5. Avoid treating simulated risk classifications as real incident confirmation.
6. Run automated tests before accepting code changes.

## 9. Security Testing

Security-related automated tests cover:

- Invalid event inputs.
- Invalid simulation profiles.
- Unsafe filename values.
- Directory overlap.
- Symbolic-link handling where the operating system permits link creation.
- Snapshot and restoration behaviour.
- Integrity manifest validation.

Some symbolic-link tests may be skipped on Windows systems without the required permissions.

A skipped test does not establish that the corresponding security behaviour has passed on that system.

## 10. Conclusion

RANSOMLAB demonstrates selected defensive cybersecurity concepts through controlled simulation, input validation, behavioural analysis, integrity monitoring and recovery workflows.

Its security controls are intended to support learning and experimentation within a designated project environment.

---

**RANSOMLAB – Simulate. Analyse. Detect. Recover.**

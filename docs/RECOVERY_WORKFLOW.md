
# RANSOMLAB – Recovery Workflow

## 1. Introduction

The Recovery Workflow module demonstrates controlled file backup and restoration concepts in an educational cybersecurity environment.

It uses designated synthetic sample files and recovery snapshots to demonstrate how saved copies can be restored after simulated file changes.

## 2. Recovery Architecture

The recovery module primarily uses two directories:

- `data/sample_files/` – designated synthetic sample files.
- `data/recovery_snapshot/` – stored copies used for restoration.

The snapshot acts as a recovery reference for the controlled sample environment.

## 3. Snapshot Creation

The snapshot creation process involves:

1. Validating the source directory.
2. Checking that the source and destination do not overlap.
3. Creating the snapshot directory when required.
4. Identifying regular files in the source directory.
5. Copying eligible files into the snapshot directory.
6. Recording the number of files copied.

Symbolic links and non-regular files are skipped.

Existing destination files are checked before copying. Symbolic-link destinations and directory destinations are rejected.

## 4. Restoration Process

The restoration workflow:

1. Validates that a snapshot directory exists.
2. Checks that the snapshot and destination directories do not overlap.
3. Creates the destination directory when required.
4. Identifies eligible regular files in the snapshot.
5. Copies saved files into the destination.
6. Reports the number of files restored.

Restoration does not automatically delete unrelated files already present in the destination directory.

Symbolic links and non-regular snapshot entries are skipped. Unsafe destination paths are rejected.

## 5. File Operation Protections

The storage module includes several protective checks:

- Rejects source and destination directory overlap.
- Rejects symbolic links and junctions in validated path components.
- Rejects symbolic-link destinations.
- Rejects existing directory destinations where a file copy is expected.
- Skips symbolic links and non-regular files during copying.
- Validates sample-file entries before preparing synthetic files.

These controls help prevent unintended file access and unsafe copying within the project workflow.

They are not a substitute for operating-system isolation or a comprehensive filesystem security boundary.

## 6. File Integrity Verification

RANSOMLAB uses SHA-256 hashing to verify sample-file integrity.

A SHA-256 hash acts as a digital fingerprint of file contents.

The integrity module compares current file hashes against a previously generated manifest.

Possible verification results include:

| Status | Meaning |
|---|---|
| UNCHANGED | Current file hash matches the recorded hash. |
| MODIFIED | Current file hash differs from the recorded hash. |
| MISSING | A previously recorded file is unavailable. |
| ADDED | A file exists but was not included in the original manifest. |

The integrity workflow is restricted to the designated project sample directory.

The manifest is stored alongside that directory.

## 7. Recovery and Integrity Relationship

Snapshot restoration and integrity verification serve different purposes.

- Snapshot restoration copies saved file contents back into the sample directory.
- Integrity verification checks whether current files match their recorded reference hashes.

A successful restoration does not automatically prove that every file is correct.

Running integrity verification after restoration provides an additional check.

## 8. Safety Considerations

- Recovery operations are intended for controlled project sample data.
- The project does not recover files encrypted by real ransomware.
- The snapshot mechanism is not a replacement for professional backup solutions.
- Important personal files should not be used as experimental sample data.
- The project does not guarantee protection against every filesystem attack or race condition.

## 9. Future Improvements

Potential improvements include:

- Multiple snapshot versions.
- Snapshot timestamps and history.
- Recovery verification summaries.
- Detailed recovery reports.
- Automated integrity checks after restoration.
- Additional filesystem security tests.

## 10. Conclusion

The recovery workflow demonstrates how controlled backups, safe file handling and integrity verification contribute to defensive cybersecurity practices.

---

**RANSOMLAB – Simulate. Analyse. Detect. Recover.**

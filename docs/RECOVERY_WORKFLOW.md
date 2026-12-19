# RANSOMLAB – Recovery Workflow

## 1. Introduction

The Recovery Workflow module demonstrates basic file recovery concepts in a controlled cybersecurity simulation environment.

It uses designated sample files and recovery snapshots to demonstrate how saved file copies can be restored after simulated file changes.

## 2. Purpose

The recovery module aims to:

- Demonstrate the importance of backup copies.
- Provide a controlled file restoration workflow.
- Explain recovery after simulated suspicious file activity.
- Support educational testing of file integrity and backup concepts.

## 3. Recovery Architecture

The recovery workflow uses two main directories:

- **Sample Files:** Contains designated files used during simulations.
- **Recovery Snapshot:** Stores copies of sample files for restoration.

The snapshot acts as a recovery reference for the controlled sample environment.

## 4. Snapshot Creation

The snapshot creation process generally involves:

1. Accessing the designated sample-file directory.
2. Identifying available sample files.
3. Copying the files into the recovery snapshot directory.
4. Preserving the saved copies for later restoration.

## 5. Restoration Process

The restoration workflow uses stored snapshot copies to restore designated sample files.

The general process involves:

1. Accessing the recovery snapshot.
2. Identifying available saved files.
3. Copying saved files back into the sample-file directory.
4. Making restored files available for further integrity checks.

## 6. File Integrity Verification

RANSOMLAB uses SHA-256 hashing to verify sample-file integrity.

A SHA-256 hash acts as a digital fingerprint of file contents.

The integrity module compares current file hashes against previously recorded hashes.

Possible verification results include:

- **Unchanged:** File contents match the recorded hash.
- **Modified:** File contents differ from the recorded hash.
- **Missing:** A previously recorded file cannot be found.
- **Added:** A new file exists that was not included in the original manifest.

## 7. Recovery and Integrity Relationship

Snapshot restoration and integrity verification serve different purposes.

- Snapshot restoration copies saved files back into the sample directory.
- Integrity verification checks whether current files match their recorded reference hashes.

Together, these features demonstrate two important defensive concepts: maintaining recovery copies and checking file integrity.

## 8. Safety Considerations

- Recovery operations are intended for designated sample files.
- The project does not recover files encrypted by real ransomware.
- The simulation is not a replacement for professional backup solutions.
- Important personal files should not be used as experimental sample data.

## 9. Future Improvements

Potential improvements include:

- Multiple snapshot versions.
- Snapshot timestamps and history.
- Recovery verification summaries.
- More detailed recovery reports.
- Automated integrity checks after restoration.

## 10. Conclusion

The recovery workflow demonstrates how controlled backups and file integrity verification can contribute to a defensive cybersecurity strategy.

---

**RANSOMLAB – Simulate. Analyse. Detect. Recover.**
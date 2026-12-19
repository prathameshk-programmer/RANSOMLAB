# RANSOMLAB – Detection Methodology

## 1. Overview

RANSOMLAB uses a rule-based behavioural detection approach to identify suspicious patterns in simulated file activity.

Instead of detecting actual malware, the system analyses synthetic security events and evaluates whether their behaviour resembles potentially harmful file operations.

## 2. Event Monitoring

The simulation engine generates synthetic events representing different file activity patterns.

The monitored operations include:

- File modifications
- File renaming
- File deletion

Each event contains information such as its timestamp, action, filename, department and simulation profile.

## 3. Behavioural Analysis

The detection engine evaluates the generated events using predefined rules.

It considers:

- Number of modified files.
- Number of renamed files.
- Number of deleted files.
- Total number of generated events.
- Combinations of suspicious file operations.

These indicators help identify unusual activity patterns.

## 4. Risk Scoring

RANSOMLAB calculates a numerical risk score using event counts.

The base scoring formula is:

Risk Score = (Modified × 3) + (Renamed × 5) + (Deleted × 8) + (Additional Events × 2)

Where:

Additional Events = max(0, Total Events − 5)

Additional scoring bonuses are applied when certain combinations of suspicious operations occur:

- Multiple modifications combined with renaming.
- Multiple modifications combined with deletion.
- Multiple renaming operations combined with deletion.

The final score is capped at 100.

## 5. Threat Severity

The calculated score is classified into a threat severity band:

- LOW
- ELEVATED
- HIGH
- CRITICAL

The classification is based on the configured thresholds in the detection engine.

## 6. Detection Findings

The detection engine generates findings to explain suspicious activity.

Each finding contains:

- A unique identification code.
- A finding name.
- A severity level.
- Evidence supporting the finding.

This provides users with more information than a numerical risk score alone.

## 7. Analysis Output

The detection engine returns:

- Overall risk score.
- Threat severity band.
- Detection findings.
- Modified file count.
- Renamed file count.
- Deleted file count.
- Total event count.

These results are presented through the RANSOMLAB graphical interface.

## 8. Limitations

- Detection relies on predefined behavioural rules.
- It does not use a trained machine-learning model.
- It analyses synthetic events rather than live endpoint activity.
- A high score indicates suspicious simulated behaviour, not confirmed ransomware infection.
- Its rules may not identify every possible ransomware technique.

## 9. Future Improvements

Potential improvements include:

- Additional behavioural indicators.
- Event correlation.
- Configurable detection thresholds.
- More detailed investigation reports.
- Optional anomaly-detection techniques.

---

**RANSOMLAB – Simulate. Analyse. Detect. Recover.**
# RANSOMLAB

### Ransomware Behaviour Simulation & Defensive Analysis Platform

RANSOMLAB is an educational cybersecurity project designed to simulate ransomware-like file activity using synthetic events and demonstrate how suspicious behaviour can be identified through rule-based analysis.

The project provides an interactive desktop environment where users can explore simulated file activity, analyse threat indicators, monitor file integrity and practise recovery workflows using sample files.

> RANSOMLAB is a defensive learning and simulation tool. It does not execute ransomware or perform destructive encryption.

## Key Features

- **Behaviour Simulation:** Generates synthetic file activity across multiple behavioural profiles.
- **Threat Detection:** Uses rule-based analysis to identify suspicious activity patterns.
- **Risk Scoring:** Calculates a risk score and assigns a threat severity level.
- **Event Monitoring:** Displays simulated file operations and security events.
- **Integrity Monitoring:** Uses SHA-256 hashes to identify modified, missing or added sample files.
- **Recovery Simulation:** Demonstrates snapshot creation and restoration using sample files.
- **Security Reports:** Generates reports containing analysis results and event information.
- **Session Management:** Allows users to clear the current dashboard session without closing the application.
- **Desktop Interface:** Features a red, black and gold cybersecurity-themed interface.

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application logic |
| PySide6 | Desktop graphical interface |
| SHA-256 | File integrity verification |
| JSON | Data and manifest storage |
| pathlib | File and directory handling |
| shutil | Sample-file snapshot and recovery operations |

## Project Architecture

```text
RANSOMLAB/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── ransomlab/
│   ├── models.py
│   ├── engine.py
│   ├── detector.py
│   ├── integrity.py
│   ├── storage.py
│   ├── report.py
│   └── ui.py
├── data/
│   ├── sample_files/
│   ├── recovery_snapshot/
│   └── integrity_manifest.json
├── docs/
└── tests/
```

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/YOUR-USERNAME/RANSOMLAB.git
cd RANSOMLAB
```

### 2. Install dependencies

```bash
pip install -r requirements.txt
```

### 3. Run the application

```bash
python main.py
```

## How It Works

1. Select a simulation profile.
2. Generate synthetic file activity.
3. Allow the detection engine to analyse the generated events.
4. Review the risk score, severity and detection findings.
5. Inspect file integrity using the integrity monitoring module.
6. Create a recovery snapshot and explore the restoration workflow.
7. Generate a security analysis report.

## Detection Methodology

RANSOMLAB uses transparent, rule-based behavioural analysis. It examines simulated file operations such as:

- File modifications
- File renaming
- File deletion
- Repeated or unusual activity patterns

The engine combines event counts and behavioural indicators to calculate a risk score. This score is used to categorise the simulated activity into severity levels.

## Security and Safety

RANSOMLAB is designed for controlled cybersecurity education.

- Uses synthetic security events.
- Uses designated sample files for integrity and recovery demonstrations.
- Does not deploy malware.
- Does not encrypt real user documents.
- Does not conduct unauthorised system or network activity.

## Limitations

- Detection is based on predefined rules rather than a trained machine-learning model.
- Simulated activity does not represent every real-world ransomware behaviour.
- Results should not be treated as a replacement for enterprise endpoint detection and response solutions.
- Recovery demonstrations are limited to the project's designated sample data.

## Future Enhancements

- More behavioural detection rules.
- Advanced event correlation.
- Improved visual analytics.
- Expanded automated testing.
- Additional defensive investigation and reporting features.

## Project Purpose

This project was developed as a hands-on cybersecurity learning initiative to explore ransomware behaviour, defensive monitoring, file integrity verification and recovery concepts.

## Author

**Prathamesh Kombe**

BSc IT Student | Cybersecurity Enthusiast

GitHub: https://github.com/prathameshk-programmer

---
## Documentation

Explore the technical documentation of RANSOMLAB:

- [System Architecture](docs/ARCHITECTURE.md) – Overview of the application structure, modules and workflow.
- [Detection Methodology](docs/DETECTION_METHODOLOGY.md) – Explanation of behavioural analysis, risk scoring and threat findings.
- [Recovery Workflow](docs/RECOVERY_WORKFLOW.md) – Details about snapshot creation, file restoration and integrity verification.


*RANSOMLAB – Simulate. Analyse. Detect. Recover.*

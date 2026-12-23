
# RANSOMLAB

### Ransomware Behaviour Simulation & Defensive Analysis Platform

RANSOMLAB is an educational cybersecurity project designed to simulate ransomware-like file activity using synthetic events and demonstrate how suspicious behaviour can be identified through rule-based analysis.

It provides an interactive desktop environment where users can explore simulated file activity, analyse threat indicators, monitor file integrity, and practise recovery workflows using designated sample files.

> **Safety Notice:** RANSOMLAB is a defensive learning and simulation tool. It does not execute ransomware or perform destructive encryption.

---

## Application Screenshots

### 1. Main Dashboard

![RANSOMLAB Dashboard](screenshots/dashboard.png)

### 2. Threat Detection

![RANSOMLAB Threat Detection](screenshots/threat_detection.png)

### 3. Integrity Centre

![RANSOMLAB Integrity Centre](screenshots/integrity_centre.png)

### 4. Recovery Centre

![RANSOMLAB Recovery Centre](screenshots/recovery_centre.png)

---

## Key Features

- **Behaviour Simulation:** Generates synthetic file activity across multiple behavioural profiles.
- **Threat Detection:** Uses rule-based analysis to identify suspicious activity patterns.
- **Risk Scoring:** Calculates a risk score and assigns a threat severity level.
- **Event Monitoring:** Displays simulated file operations and security events.
- **Integrity Monitoring:** Uses SHA-256 hashes to identify modified, missing, or added sample files.
- **Recovery Simulation:** Demonstrates snapshot creation and restoration using sample files.
- **Security Reports:** Generates reports containing analysis results and event information.
- **Session Management:** Allows users to clear the current dashboard session without closing the application.
- **Application Logging:** Records application activity and diagnostic information using rotating log files.
- **Desktop Interface:** Features five selectable visual themes.

---

## Technology Stack

| Technology | Purpose |
|---|---|
| Python 3.13 | Core application logic |
| PySide6 | Desktop graphical interface |
| SHA-256 | File integrity verification |
| JSON | Data and manifest storage |
| pathlib | File and directory handling |
| shutil | Snapshot and recovery operations |
| logging | Application logging and diagnostics |
| pytest | Automated testing |
| Git & GitHub | Version control |

---

## Project Architecture

```text
RANSOMLAB/
├── main.py
├── requirements.txt
├── README.md
├── CHANGELOG.md
├── .gitignore
│
├── ransomlab/
│   ├── __init__.py
│   ├── models.py
│   ├── engine.py
│   ├── detector.py
│   ├── integrity.py
│   ├── storage.py
│   ├── report.py
│   ├── logging_config.py
│   └── ui.py
│
├── data/
│   ├── sample_files/
│   ├── recovery_snapshot/
│   ├── logs/
│   └── integrity_manifest.json
│
├── docs/
│   ├── ARCHITECTURE.md
│   ├── DETECTION_METHODOLOGY.md
│   ├── PROJECT_NOTES.md
│   ├── RECOVERY_WORKFLOW.md
│   └── SECURITY_MODEL.md
│
├── screenshots/
│   ├── dashboard.png
│   ├── threat_detection.png
│   ├── integrity_centre.png
│   └── recovery_centre.png
│
└── tests/
    ├── __init__.py
    ├── test_core.py
    ├── test_detector.py
    ├── test_detector_validation.py
    ├── test_engine_validation.py
    ├── test_integrity.py
    ├── test_logging.py
    ├── test_models_validation.py
    ├── test_recovery.py
    ├── test_report.py
    └── test_storage_security.py
```

---

## Installation and Setup

### Prerequisites

- Windows 10 or Windows 11.
- Python 3.13 recommended.
- Git.
- Internet connection for initial dependency installation.

### 1. Clone the repository

```bash
git clone https://github.com/prathameshk-programmer/RANSOMLAB.git
cd RANSOMLAB
```

### 2. Create a virtual environment

```bash
python -m venv .venv
```

### 3. Activate the virtual environment

**Git Bash:**

```bash
source .venv/Scripts/activate
```

**Windows PowerShell:**

```powershell
.\.venv\Scripts\Activate.ps1
```

### 4. Install dependencies

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Verify installation

```bash
python -m pip show PySide6
python -m pip show pytest
python -m pip check
```

### 6. Run the application

```bash
python main.py
```

---

## Running Automated Tests

RANSOMLAB includes automated tests covering its core functionality and supporting modules.

Run the complete test suite:

```bash
python -m pytest -v
```

Check Python syntax:

```bash
python -m compileall -q main.py ransomlab tests
```

Test coverage includes:

- Core application functionality.
- Detection engine scoring and behavioural rules.
- Input validation for events and simulation profiles.
- File integrity verification.
- Snapshot and recovery operations.
- Storage path and file-operation security.
- Security report generation and validation.
- Application logging and diagnostics.

---

## Application Logging

RANSOMLAB uses Python's built-in logging framework to record application activity and support troubleshooting.

Default log location:

```text
data/logs/ransomlab.log
```

Logging includes:

- Application startup and shutdown.
- Main window initialization.
- Sample-file preparation.
- Storage-related operations.
- Diagnostic information when errors occur.

The application uses a rotating file handler with a maximum log size of approximately 1 MB and retains up to three backup log files.

View the application log:

```bash
cat data/logs/ransomlab.log
```

---

## How It Works

1. Select a simulation profile.
2. Generate synthetic file activity.
3. Allow the detection engine to analyse the generated events.
4. Review the risk score, severity, and detection findings.
5. Inspect file integrity using the integrity monitoring module.
6. Create a recovery snapshot and explore the restoration workflow.
7. Generate a security analysis report.
8. Clear the current dashboard session when required.

---

## Detection Methodology

RANSOMLAB uses transparent, rule-based behavioural analysis.

It examines simulated file operations such as:

- File modifications.
- File renaming.
- File deletion.
- Repeated or unusual activity patterns.

The detection engine combines event counts and behavioural indicators to calculate a risk score. This score is used to categorise simulated activity into severity levels.

The detection system demonstrates the fundamentals of behavioural threat analysis rather than providing production-grade malware detection.

For the detailed detection rules and scoring methodology, see [Detection Methodology](docs/DETECTION_METHODOLOGY.md).

---

## Security and Safety

RANSOMLAB is designed for controlled cybersecurity education.

- Uses synthetic security events.
- Uses designated sample files for integrity and recovery demonstrations.
- Does not deploy malware.
- Does not encrypt real user documents.
- Does not conduct unauthorised system or network activity.
- Restricts integrity monitoring to the designated sample directory.
- Preserves unrelated files during recovery demonstrations.

For additional information, see [Security Model](docs/SECURITY_MODEL.md).

---

## Limitations

- Detection is based on predefined rules rather than a trained machine-learning model.
- Simulated activity does not represent every real-world ransomware behaviour.
- Results should not be treated as a replacement for enterprise endpoint detection and response solutions.
- Recovery demonstrations are limited to the project's designated sample data.
- The application is an educational prototype, not a production security product.

---

## Troubleshooting

### PySide6 is not found

```bash
python -m pip install -r requirements.txt
```

### Python command uses the wrong environment

```bash
which python
```

In Git Bash, the path should point inside:

```text
RANSOMLAB/.venv/Scripts/
```

### Tests are not running

```bash
python -m pip install pytest
python -m pytest -v
```

### Windows permission errors

Check whether another application is using the project files. OneDrive synchronisation or Windows folder permissions may also interfere with file operations.

If permission errors continue, consider moving the project to a local folder outside OneDrive.

---

## Future Enhancements

- More behavioural detection rules.
- Advanced event correlation.
- Improved visual analytics.
- Expanded automated testing.
- Additional defensive investigation and reporting features.

---

## Project Documentation

Explore the technical documentation:

- [System Architecture](docs/ARCHITECTURE.md)
- [Detection Methodology](docs/DETECTION_METHODOLOGY.md)
- [Recovery Workflow](docs/RECOVERY_WORKFLOW.md)
- [Security Model](docs/SECURITY_MODEL.md)
- [Project Notes](docs/PROJECT_NOTES.md)
- [Changelog](CHANGELOG.md)

---

## Author

**Prathamesh Kombe**

BSc IT Student | Cybersecurity Enthusiast

GitHub: [prathameshk-programmer](https://github.com/prathameshk-programmer)

---

*RANSOMLAB – Simulate. Analyse. Detect. Recover.*

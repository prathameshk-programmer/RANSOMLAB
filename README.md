# RANSOMLAB

### Ransomware Behaviour Simulation & Defensive Analysis Platform

RANSOMLAB is an educational cybersecurity project designed to simulate ransomware-like file activity using synthetic events and demonstrate how suspicious behaviour can be identified through rule-based analysis.

The project provides an interactive desktop environment where users can explore simulated file activity, analyse threat indicators, monitor file integrity and practise recovery workflows using sample files.

> **Safety Notice:** RANSOMLAB is a defensive learning and simulation tool. It does not execute ransomware or perform destructive encryption.

---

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
| Python 3.13 | Core application logic |
| PySide6 | Desktop graphical interface |
| SHA-256 | File integrity verification |
| JSON | Data and manifest storage |
| pathlib | File and directory handling |
| shutil | Sample-file snapshot and recovery operations |
| pytest | Automated testing |

## Project Architecture

```text
RANSOMLAB/
├── main.py
├── requirements.txt
├── README.md
├── .gitignore
├── ransomlab/
│   ├── __init__.py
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
│   ├── ARCHITECTURE.md
│   ├── DETECTION_METHODOLOGY.md
│   ├── RECOVERY_WORKFLOW.md
│   └── PROJECT_NOTES.md
└── tests/
    ├── __init__.py
    └── test_core.py
```

## Installation and Setup

### Prerequisites

- Windows 10 or Windows 11.
- Python 3.13 recommended.
- Git.
- Internet connection for initial dependency installation.

### 1. Clone the repository

Replace `YOUR-USERNAME` with your GitHub username.

```bash
git clone https://github.com/YOUR-USERNAME/RANSOMLAB.git
cd RANSOMLAB
```

### 2. Create a virtual environment

A virtual environment keeps project dependencies separate from other Python installations.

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

Upgrade pip and install the project requirements:

```bash
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
```

### 5. Verify the installation

Check the installed packages:

```bash
python -m pip show PySide6
python -m pip show pytest
```

Check for dependency conflicts:

```bash
python -m pip check
```

### 6. Run the application

```bash
python main.py
```

## Running Automated Tests

RANSOMLAB includes automated tests for its core functionality.

Run the test suite using:

```bash
python -m pytest -v
```

To check Python syntax:

```bash
python -m compileall -q main.py ransomlab tests
```

## How It Works

1. Select a simulation profile.
2. Generate synthetic file activity.
3. Allow the detection engine to analyse the generated events.
4. Review the risk score, severity and detection findings.
5. Inspect file integrity using the integrity monitoring module.
6. Create a recovery snapshot and explore the restoration workflow.
7. Generate a security analysis report.
8. Clear the current dashboard session when required.

## Detection Methodology

RANSOMLAB uses transparent, rule-based behavioural analysis. It examines simulated file operations such as:

- File modifications.
- File renaming.
- File deletion.
- Repeated or unusual activity patterns.

The engine combines event counts and behavioural indicators to calculate a risk score. This score is used to categorise simulated activity into severity levels.

The detection system is designed to demonstrate the fundamentals of behavioural threat analysis rather than provide production-grade malware detection.

## Security and Safety

RANSOMLAB is designed for controlled cybersecurity education.

- Uses synthetic security events.
- Uses designated sample files for integrity and recovery demonstrations.
- Does not deploy malware.
- Does not encrypt real user documents.
- Does not conduct unauthorised system or network activity.
- Restricts integrity monitoring to the designated sample directory.
- Preserves unrelated files during recovery demonstrations.

## Limitations

- Detection is based on predefined rules rather than a trained machine-learning model.
- Simulated activity does not represent every real-world ransomware behaviour.
- Results should not be treated as a replacement for enterprise endpoint detection and response solutions.
- Recovery demonstrations are limited to the project's designated sample data.

## Troubleshooting

### PySide6 is not found

Make sure the virtual environment is activated, then run:

```bash
python -m pip install -r requirements.txt
```

### Python command uses the wrong environment

Check the Python executable:

```bash
which python
```

In Git Bash, the path should point inside:

```text
RANSOMLAB/.venv/Scripts/
```

### Tests are not running

Install the development dependencies:

```bash
python -m pip install pytest
```

Then run:

```bash
python -m pytest -v
```

### Windows permission errors

Check whether another application is using the project files. OneDrive synchronisation or Windows folder permissions may also interfere with file operations.

If permission errors continue, consider moving the project to a local folder outside OneDrive.

## Application Screenshots

### 1. Main Dashboard
![RANSOMLAB Dashboard](screenshots/dashboard.png)

### 2. Threat Detection
![Threat Detection](screenshots/threat_detection.png)

### 3. Integrity Centre
![Integrity Centre](screenshots/integrity_centre.png)

### 4. Recovery Centre
![Recovery Centre](screenshots/recovery_centre.png)


## Future Enhancements

- More behavioural detection rules.
- Advanced event correlation.
- Improved visual analytics.
- Expanded automated testing.
- Additional defensive investigation and reporting features.

## Project Purpose

This project was developed as a hands-on cybersecurity learning initiative to explore ransomware behaviour, defensive monitoring, file integrity verification and recovery concepts.

## Documentation

Explore the technical documentation of RANSOMLAB:

- [System Architecture](docs/ARCHITECTURE.md) – Overview of the application structure, modules and workflow.
- [Detection Methodology](docs/DETECTION_METHODOLOGY.md) – Explanation of behavioural analysis, risk scoring and threat findings.
- [Recovery Workflow](docs/RECOVERY_WORKFLOW.md) – Details about snapshot creation, file restoration and integrity verification.

## Author

**Prathamesh Kombe**

BSc IT Student | Cybersecurity Enthusiast

GitHub: [prathameshk-programmer](https://github.com/prathameshk-programmer)

---

*RANSOMLAB – Simulate. Analyse. Detect. Recover.*

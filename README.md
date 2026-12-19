
# RANSOMLAB — Blackout Edition

**An Advanced SOC-Style Ransomware Behaviour Simulation and Detection Platform**

RANSOMLAB is an educational defensive cybersecurity application built with Python and PySide6. It demonstrates how suspicious file activity can be simulated, monitored, analysed and reported through a desktop Security Operations Centre interface.

## Key Features

- Black and crimson-red SOC dashboard with gold accents
- Animated behavioural risk gauge
- Multiple simulated activity profiles
- Rule-based behavioural threat detection
- Risk scoring and severity classification
- Security activity monitoring
- SHA-256 file integrity verification
- Controlled sample-file snapshots and restoration
- Security analytics and detection findings
- JSON event export
- Text-based security reports
- Automated unit tests

## Technology Stack

| Technology | Purpose |
|---|---|
| Python | Core application |
| PySide6 | Desktop interface |
| Qt Painter | Custom visualisations and gauge |
| SHA-256 | File integrity checks |
| Pytest | Automated testing |

## Installation

Clone the repository:

```bash
git clone YOUR_REPOSITORY_URL
cd RANSOMLAB
```

Create a virtual environment:

```bash
python -m venv .venv
```

Activate on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Run

```bash
python main.py
```

## Test

```bash
pytest -v
```

## Project Structure

```text
RANSOMLAB/
├── main.py
├── requirements.txt
├── README.md
├── ransomlab/
├── tests/
├── docs/
├── data/
└── screenshots/
```

## Safety

RANSOMLAB is intended for education and defensive cybersecurity demonstrations.

- Simulated events do not represent real ransomware execution.
- File operations are restricted to controlled project sample data.
- No real encryption or destructive ransomware behaviour is implemented.
- No external network scanning or unauthorized access is performed.

## Project Status

Under Development.

## Author

Cybersecurity and IT Student

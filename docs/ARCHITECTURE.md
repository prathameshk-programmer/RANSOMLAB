
# RANSOMLAB Architecture

## Overview

RANSOMLAB uses a modular desktop application architecture.

## Modules

### Presentation Layer
`ui.py`

Provides the PySide6 graphical interface, navigation, animated risk gauge, activity table and visual analytics.

### Simulation Layer
`engine.py`

Generates controlled simulated file activity events.

### Detection Layer
`detector.py`

Evaluates behavioural rules, calculates a risk score and produces findings.

### Data Model
`models.py`

Defines the security event data structure.

### Integrity Layer
`integrity.py`

Uses SHA-256 to identify modified, missing and newly added sample files.

### Storage Layer
`storage.py`

Creates synthetic sample files and controlled recovery snapshots.

### Reporting Layer
`report.py`

Generates readable security analysis reports.

## Event Flow

Simulation
    |
    v
Event Generation
    |
    v
Behavioural Analysis
    |
    v
Detection Rules
    |
    v
Risk Classification
    |
    v
Dashboard and Reports

## Safety

All simulated activity is represented as data. File integrity and recovery operations are restricted to the project's sample directory.

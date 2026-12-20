
import shutil
from pathlib import Path


# Project directories
PROJECT_ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = PROJECT_ROOT / "data"

SAMPLE_DIR = DATA_DIR / "sample_files"
SNAPSHOT_DIR = DATA_DIR / "recovery_snapshot"

SAMPLE_CONTENT = {
    "finance_report.txt": (
        "RANSOMLAB EDUCATIONAL SAMPLE\n"
        "Department: Finance\n"
        "Classification: Internal\n"
        "This is synthetic demonstration data.\n"
    ),
    "employee_records.txt": (
        "RANSOMLAB EDUCATIONAL SAMPLE\n"
        "This file contains no real employee information.\n"
    ),
    "project_notes.txt": (
        "RANSOMLAB EDUCATIONAL SAMPLE\n"
        "Project: Security Behaviour Simulation\n"
        "Status: Active\n"
    ),
    "customer_data.txt": (
        "RANSOMLAB EDUCATIONAL SAMPLE\n"
        "All customer records are fictional.\n"
    ),
    "backup_log.txt": (
        "RANSOMLAB EDUCATIONAL SAMPLE\n"
        "Backup status: Completed\n"
    ),
    "security_policy.txt": (
        "RANSOMLAB EDUCATIONAL SAMPLE\n"
        "Policy: Follow authorised security procedures.\n"
    )
}


def ensure_directories():
    """Create the required project directories."""
    try:
        DATA_DIR.mkdir(parents=True, exist_ok=True)
        SAMPLE_DIR.mkdir(parents=True, exist_ok=True)
    except OSError as error:
        raise OSError(
            f"Unable to create the project data directories: {error}"
        ) from error


def ensure_sample_files():
    """Create synthetic sample files if they do not already exist."""
    ensure_directories()
    created_files = []

    for filename, content in SAMPLE_CONTENT.items():
        file_path = SAMPLE_DIR / filename

        try:
            if not file_path.exists():
                file_path.write_text(content, encoding="utf-8")

            if file_path.is_file():
                created_files.append(file_path)

        except OSError as error:
            raise OSError(
                f"Unable to prepare sample file '{file_path}': {error}"
            ) from error

    return created_files


def create_snapshot(source_dir=SAMPLE_DIR, snapshot_dir=SNAPSHOT_DIR):
    """
    Copy controlled sample files into the recovery snapshot.
    Existing snapshots are updated without deleting the folder.
    """
    source_dir = Path(source_dir).resolve()
    snapshot_dir = Path(snapshot_dir).resolve()

    if not source_dir.is_dir():
        raise FileNotFoundError(
            f"Sample directory does not exist: {source_dir}"
        )

    if source_dir == snapshot_dir:
        raise ValueError(
            "Source and snapshot directories cannot be the same."
        )

    try:
        snapshot_dir.mkdir(parents=True, exist_ok=True)

        if not snapshot_dir.is_dir():
            raise NotADirectoryError(
                f"Snapshot path is not a directory: {snapshot_dir}"
            )

        copied = 0

        for source_file in source_dir.iterdir():
            if source_file.is_symlink() or not source_file.is_file():
                continue

            destination_file = snapshot_dir / source_file.name
            shutil.copy2(source_file, destination_file)
            copied += 1

        return copied

    except OSError as error:
        raise OSError(
            f"Unable to create the recovery snapshot at "
            f"'{snapshot_dir}': {error}"
        ) from error


def restore_snapshot(snapshot_dir=SNAPSHOT_DIR, destination_dir=SAMPLE_DIR):
    """
    Restore files from the project snapshot into the sample directory.
    Does not delete unrelated files.
    """
    snapshot_dir = Path(snapshot_dir).resolve()
    destination_dir = Path(destination_dir).resolve()

    if not snapshot_dir.is_dir():
        raise FileNotFoundError(
            f"No recovery snapshot was found at '{snapshot_dir}'. "
            "Create a snapshot first."
        )

    if snapshot_dir == destination_dir:
        raise ValueError(
            "Snapshot and destination directories cannot be the same."
        )

    try:
        destination_dir.mkdir(parents=True, exist_ok=True)

        restored = 0

        for snapshot_file in snapshot_dir.iterdir():
            if snapshot_file.is_symlink() or not snapshot_file.is_file():
                continue

            destination_file = destination_dir / snapshot_file.name
            shutil.copy2(snapshot_file, destination_file)
            restored += 1

        return restored

    except OSError as error:
        raise OSError(
            f"Unable to restore the sample files into "
            f"'{destination_dir}': {error}"
        ) from error

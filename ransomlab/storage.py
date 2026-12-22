
import shutil
from pathlib import Path

from ransomlab.logging_config import get_logger


logger = get_logger(__name__)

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


def _is_link(path):
    """Identify symbolic links and supported directory junctions."""
    if path.is_symlink():
        return True

    is_junction = getattr(path, "is_junction", None)

    return bool(is_junction and is_junction())


def _validate_path_components(path):
    """Reject paths containing symbolic links or directory junctions."""
    path = Path(path).expanduser().absolute()

    current = Path(path.anchor)

    for part in path.parts[1:]:
        current = current / part

        if _is_link(current):
            raise ValueError(
                f"Unsafe symbolic-link or junction path detected: {current}"
            )

    return path.resolve()


def _validate_directory_path(path, description):
    """Validate a directory path without following unsafe links."""
    resolved = _validate_path_components(path)

    if resolved.exists() and not resolved.is_dir():
        raise NotADirectoryError(
            f"{description} path is not a directory: {resolved}"
        )

    return resolved


def _validate_no_overlap(first, second):
    """Prevent source and destination directory overlap."""
    if first == second:
        raise ValueError(
            "Source and destination directories cannot be the same."
        )

    if first in second.parents or second in first.parents:
        raise ValueError(
            "Source and destination directories cannot overlap."
        )


def _validate_copy_destination(destination):
    """Reject an existing symbolic link at a destination file path."""
    if _is_link(destination):
        raise ValueError(
            f"Unsafe destination link detected: {destination}"
        )

    if destination.exists() and not destination.is_file():
        raise IsADirectoryError(
            f"Destination is not a regular file: {destination}"
        )


def ensure_directories():
    """Create the required project directories."""
    try:
        _validate_directory_path(DATA_DIR, "Data directory")
        _validate_directory_path(SAMPLE_DIR, "Sample directory")

        DATA_DIR.mkdir(parents=True, exist_ok=True)
        SAMPLE_DIR.mkdir(parents=True, exist_ok=True)

        logger.info("Project data directories are ready.")

    except OSError:
        logger.exception(
            "Unable to create project data directories."
        )
        raise


def ensure_sample_files():
    """Create synthetic sample files if they do not already exist."""
    ensure_directories()

    created_files = []

    for filename, content in SAMPLE_CONTENT.items():
        file_path = SAMPLE_DIR / filename

        try:
            if _is_link(file_path):
                raise ValueError(
                    f"Unsafe symbolic link in sample directory: {filename}"
                )

            if file_path.exists() and not file_path.is_file():
                raise FileExistsError(
                    f"Sample path is not a regular file: {file_path}"
                )

            if not file_path.exists():
                file_path.write_text(
                    content,
                    encoding="utf-8"
                )

            if file_path.is_file() and not _is_link(file_path):
                created_files.append(file_path)

        except OSError:
            logger.exception(
                "Unable to prepare a synthetic sample file."
            )
            raise

    logger.info(
        "Sample-file preparation completed. Files available: %s.",
        len(created_files)
    )

    return created_files


def create_snapshot(source_dir=SAMPLE_DIR, snapshot_dir=SNAPSHOT_DIR):
    """
    Copy regular files into a recovery snapshot.

    Symbolic links, junctions, and non-file entries are skipped.
    Existing unrelated snapshot files are preserved.
    """
    source_dir = _validate_directory_path(
        source_dir,
        "Sample directory"
    )

    snapshot_dir = _validate_directory_path(
        snapshot_dir,
        "Snapshot directory"
    )

    if not source_dir.is_dir():
        logger.warning(
            "Snapshot creation rejected: source directory missing."
        )
        raise FileNotFoundError(
            f"Sample directory does not exist: {source_dir}"
        )

    _validate_no_overlap(source_dir, snapshot_dir)

    try:
        snapshot_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        if not snapshot_dir.is_dir():
            raise NotADirectoryError(
                f"Snapshot path is not a directory: {snapshot_dir}"
            )

        copied = 0

        for source_file in source_dir.iterdir():
            if _is_link(source_file):
                logger.warning(
                    "Skipping unsafe source link during snapshot creation."
                )
                continue

            if not source_file.is_file():
                continue

            destination_file = snapshot_dir / source_file.name

            _validate_copy_destination(destination_file)

            shutil.copy2(
                source_file,
                destination_file
            )

            copied += 1

        logger.info(
            "Recovery snapshot created successfully. Files copied: %s.",
            copied
        )

        return copied

    except OSError:
        logger.exception("Recovery snapshot creation failed.")
        raise


def restore_snapshot(
    snapshot_dir=SNAPSHOT_DIR,
    destination_dir=SAMPLE_DIR
):
    """
    Restore regular files from the recovery snapshot.

    Symbolic links and non-file entries are skipped.
    Existing unrelated destination files are preserved.
    """
    snapshot_dir = _validate_directory_path(
        snapshot_dir,
        "Snapshot directory"
    )

    destination_dir = _validate_directory_path(
        destination_dir,
        "Recovery destination"
    )

    if not snapshot_dir.is_dir():
        logger.warning(
            "Recovery rejected: snapshot directory missing."
        )
        raise FileNotFoundError(
            f"No recovery snapshot was found at '{snapshot_dir}'. "
            "Create a snapshot first."
        )

    _validate_no_overlap(snapshot_dir, destination_dir)

    try:
        destination_dir.mkdir(
            parents=True,
            exist_ok=True
        )

        restored = 0

        for snapshot_file in snapshot_dir.iterdir():
            if _is_link(snapshot_file):
                logger.warning(
                    "Skipping unsafe snapshot link during restoration."
                )
                continue

            if not snapshot_file.is_file():
                continue

            destination_file = destination_dir / snapshot_file.name

            _validate_copy_destination(destination_file)

            shutil.copy2(
                snapshot_file,
                destination_file
            )

            restored += 1

        logger.info(
            "Recovery completed successfully. Files restored: %s.",
            restored
        )

        return restored

    except OSError:
        logger.exception("Recovery operation failed.")
        raise


from pathlib import Path

import pytest

from ransomlab.storage import create_snapshot, restore_snapshot


# --------------------------------------------------
# TEST HELPERS
# --------------------------------------------------

def create_test_files(directory, files):
    """Create synthetic files inside an isolated test directory."""
    directory.mkdir(parents=True, exist_ok=True)

    for filename, content in files.items():
        (directory / filename).write_text(
            content,
            encoding="utf-8"
        )


# --------------------------------------------------
# SNAPSHOT CREATION TESTS
# --------------------------------------------------

def test_snapshot_copies_all_regular_files(tmp_path):
    source = tmp_path / "sample_files"
    snapshot = tmp_path / "recovery_snapshot"

    create_test_files(source, {
        "finance.txt": "Finance sample data",
        "employee.txt": "Employee sample data",
        "security.txt": "Security sample data"
    })

    copied = create_snapshot(
        source_dir=source,
        snapshot_dir=snapshot
    )

    assert copied == 3
    assert (snapshot / "finance.txt").read_text(encoding="utf-8") == "Finance sample data"
    assert (snapshot / "employee.txt").read_text(encoding="utf-8") == "Employee sample data"
    assert (snapshot / "security.txt").read_text(encoding="utf-8") == "Security sample data"


def test_snapshot_does_not_modify_source_files(tmp_path):
    source = tmp_path / "sample_files"
    snapshot = tmp_path / "recovery_snapshot"

    create_test_files(source, {
        "report.txt": "Original report content"
    })

    create_snapshot(source, snapshot)

    assert (source / "report.txt").read_text(encoding="utf-8") == (
        "Original report content"
    )


# --------------------------------------------------
# FILE RESTORATION TESTS
# --------------------------------------------------

def test_restore_recovers_modified_file(tmp_path):
    source = tmp_path / "sample_files"
    snapshot = tmp_path / "recovery_snapshot"

    create_test_files(source, {
        "finance.txt": "Original finance content"
    })

    create_snapshot(source, snapshot)

    (source / "finance.txt").write_text(
        "Modified finance content",
        encoding="utf-8"
    )

    restored = restore_snapshot(snapshot, source)

    assert restored == 1
    assert (source / "finance.txt").read_text(encoding="utf-8") == (
        "Original finance content"
    )


def test_restore_recovers_deleted_file(tmp_path):
    source = tmp_path / "sample_files"
    snapshot = tmp_path / "recovery_snapshot"

    create_test_files(source, {
        "employee.txt": "Original employee sample"
    })

    create_snapshot(source, snapshot)

    (source / "employee.txt").unlink()

    assert not (source / "employee.txt").exists()

    restored = restore_snapshot(snapshot, source)

    assert restored == 1
    assert (source / "employee.txt").exists()
    assert (source / "employee.txt").read_text(encoding="utf-8") == (
        "Original employee sample"
    )


def test_restore_preserves_unrelated_destination_files(tmp_path):
    source = tmp_path / "sample_files"
    snapshot = tmp_path / "recovery_snapshot"

    create_test_files(source, {
        "finance.txt": "Original finance content"
    })

    create_snapshot(source, snapshot)

    unrelated_file = source / "unrelated.txt"
    unrelated_file.write_text(
        "This file must remain untouched",
        encoding="utf-8"
    )

    restore_snapshot(snapshot, source)

    assert unrelated_file.exists()
    assert unrelated_file.read_text(encoding="utf-8") == (
        "This file must remain untouched"
    )


# --------------------------------------------------
# ERROR HANDLING TESTS
# --------------------------------------------------

def test_restore_rejects_missing_snapshot(tmp_path):
    snapshot = tmp_path / "missing_snapshot"
    destination = tmp_path / "sample_files"

    with pytest.raises(FileNotFoundError, match="No recovery snapshot"):
        restore_snapshot(snapshot, destination)


def test_snapshot_rejects_missing_source_directory(tmp_path):
    source = tmp_path / "missing_source"
    snapshot = tmp_path / "recovery_snapshot"

    with pytest.raises(FileNotFoundError, match="Sample directory"):
        create_snapshot(source, snapshot)


def test_snapshot_rejects_same_source_and_destination(tmp_path):
    source = tmp_path / "sample_files"
    source.mkdir()

    with pytest.raises(ValueError, match="cannot be the same"):
        create_snapshot(source, source)


def test_restore_rejects_same_snapshot_and_destination(tmp_path):
    directory = tmp_path / "recovery_snapshot"
    directory.mkdir()

    with pytest.raises(ValueError, match="cannot be the same"):
        restore_snapshot(directory, directory)


# --------------------------------------------------
# EMPTY SNAPSHOT AND DIRECTORY TESTS
# --------------------------------------------------

def test_empty_snapshot_restores_zero_files(tmp_path):
    snapshot = tmp_path / "recovery_snapshot"
    destination = tmp_path / "sample_files"

    snapshot.mkdir()

    restored = restore_snapshot(snapshot, destination)

    assert restored == 0
    assert destination.is_dir()


def test_restore_creates_missing_destination_directory(tmp_path):
    snapshot = tmp_path / "recovery_snapshot"
    destination = tmp_path / "new_sample_files"

    create_test_files(snapshot, {
        "backup.txt": "Recovered sample content"
    })

    assert not destination.exists()

    restored = restore_snapshot(snapshot, destination)

    assert restored == 1
    assert destination.is_dir()
    assert (destination / "backup.txt").read_text(encoding="utf-8") == (
        "Recovered sample content"
    )


from pathlib import Path

import pytest

from ransomlab import storage


# --------------------------------------------------
# TEST HELPERS
# --------------------------------------------------

def create_test_files(directory, files):
    directory.mkdir(parents=True, exist_ok=True)

    for filename, content in files.items():
        (directory / filename).write_text(
            content,
            encoding="utf-8"
        )


# --------------------------------------------------
# SNAPSHOT EDGE CASES
# --------------------------------------------------

def test_snapshot_ignores_nested_directories(tmp_path):
    source = tmp_path / "source"
    snapshot = tmp_path / "snapshot"

    create_test_files(source, {
        "normal.txt": "Sample content"
    })

    nested = source / "nested"
    create_test_files(nested, {
        "inside.txt": "Nested content"
    })

    copied = storage.create_snapshot(source, snapshot)

    assert copied == 1
    assert (snapshot / "normal.txt").read_text(
        encoding="utf-8"
    ) == "Sample content"
    assert not (snapshot / "nested").exists()


def test_empty_source_creates_empty_snapshot(tmp_path):
    source = tmp_path / "source"
    snapshot = tmp_path / "snapshot"

    source.mkdir()

    copied = storage.create_snapshot(source, snapshot)

    assert copied == 0
    assert snapshot.is_dir()
    assert list(snapshot.iterdir()) == []


def test_snapshot_overwrites_existing_snapshot_file(tmp_path):
    source = tmp_path / "source"
    snapshot = tmp_path / "snapshot"

    create_test_files(source, {
        "report.txt": "Updated source content"
    })

    create_test_files(snapshot, {
        "report.txt": "Old snapshot content"
    })

    copied = storage.create_snapshot(source, snapshot)

    assert copied == 1
    assert (snapshot / "report.txt").read_text(
        encoding="utf-8"
    ) == "Updated source content"


def test_snapshot_rejects_source_file_path(tmp_path):
    source_file = tmp_path / "source.txt"
    snapshot = tmp_path / "snapshot"

    source_file.write_text(
        "Not a directory",
        encoding="utf-8"
    )

    with pytest.raises(NotADirectoryError):
        storage.create_snapshot(source_file, snapshot)


def test_snapshot_rejects_snapshot_file_path(tmp_path):
    source = tmp_path / "source"
    snapshot_file = tmp_path / "snapshot.txt"

    source.mkdir()
    snapshot_file.write_text(
        "Not a directory",
        encoding="utf-8"
    )

    with pytest.raises(NotADirectoryError):
        storage.create_snapshot(source, snapshot_file)


# --------------------------------------------------
# RESTORATION EDGE CASES
# --------------------------------------------------

def test_restore_ignores_nested_directories(tmp_path):
    snapshot = tmp_path / "snapshot"
    destination = tmp_path / "destination"

    create_test_files(snapshot, {
        "report.txt": "Restored content"
    })

    nested = snapshot / "nested"
    create_test_files(nested, {
        "inside.txt": "Nested content"
    })

    restored = storage.restore_snapshot(
        snapshot,
        destination
    )

    assert restored == 1
    assert (destination / "report.txt").read_text(
        encoding="utf-8"
    ) == "Restored content"
    assert not (destination / "nested").exists()


def test_restore_overwrites_existing_destination_file(tmp_path):
    snapshot = tmp_path / "snapshot"
    destination = tmp_path / "destination"

    create_test_files(snapshot, {
        "report.txt": "Snapshot version"
    })

    create_test_files(destination, {
        "report.txt": "Old destination version"
    })

    restored = storage.restore_snapshot(
        snapshot,
        destination
    )

    assert restored == 1
    assert (destination / "report.txt").read_text(
        encoding="utf-8"
    ) == "Snapshot version"


def test_restore_rejects_snapshot_file_path(tmp_path):
    snapshot_file = tmp_path / "snapshot.txt"
    destination = tmp_path / "destination"

    snapshot_file.write_text(
        "Not a directory",
        encoding="utf-8"
    )

    with pytest.raises(NotADirectoryError):
        storage.restore_snapshot(
            snapshot_file,
            destination
        )


def test_restore_rejects_destination_file_path(tmp_path):
    snapshot = tmp_path / "snapshot"
    destination_file = tmp_path / "destination.txt"

    snapshot.mkdir()
    destination_file.write_text(
        "Not a directory",
        encoding="utf-8"
    )

    with pytest.raises(NotADirectoryError):
        storage.restore_snapshot(
            snapshot,
            destination_file
        )


# --------------------------------------------------
# SAMPLE FILE SAFETY
# --------------------------------------------------

def test_sample_preparation_rejects_directory_with_sample_filename(
    tmp_path,
    monkeypatch
):
    data_dir = tmp_path / "data"
    sample_dir = data_dir / "sample_files"

    monkeypatch.setattr(storage, "DATA_DIR", data_dir)
    monkeypatch.setattr(storage, "SAMPLE_DIR", sample_dir)

    sample_dir.mkdir(parents=True)

    conflicting_path = sample_dir / "finance_report.txt"
    conflicting_path.mkdir()

    with pytest.raises(FileExistsError):
        storage.ensure_sample_files()

    assert conflicting_path.is_dir()


from pathlib import Path

import pytest

from ransomlab.storage import (
    create_snapshot,
    restore_snapshot,
    ensure_sample_files,
)


def create_file(directory, filename="sample.txt", content="test data"):
    directory.mkdir(parents=True, exist_ok=True)
    path = directory / filename
    path.write_text(content, encoding="utf-8")
    return path


def create_symlink_or_skip(link_path, target, target_is_directory=False):
    try:
        link_path.symlink_to(
            target,
            target_is_directory=target_is_directory,
        )
    except (OSError, NotImplementedError) as error:
        pytest.skip(f"Symlink creation is unavailable: {error}")


# --------------------------------------------------
# DIRECTORY OVERLAP PROTECTION
# --------------------------------------------------

def test_snapshot_rejects_nested_destination(tmp_path):
    source = tmp_path / "source"
    source.mkdir()

    destination = source / "snapshot"

    with pytest.raises(ValueError):
        create_snapshot(source, destination)


def test_snapshot_rejects_parent_destination(tmp_path):
    source = tmp_path / "source"
    source.mkdir()

    destination = tmp_path

    with pytest.raises(ValueError):
        create_snapshot(source, destination)


def test_restore_rejects_nested_destination(tmp_path):
    snapshot = tmp_path / "snapshot"
    snapshot.mkdir()

    destination = snapshot / "restored"

    with pytest.raises(ValueError):
        restore_snapshot(snapshot, destination)


def test_restore_rejects_parent_destination(tmp_path):
    snapshot = tmp_path / "snapshot"
    snapshot.mkdir()

    destination = tmp_path

    with pytest.raises(ValueError):
        restore_snapshot(snapshot, destination)


# --------------------------------------------------
# SYMBOLIC LINK PROTECTION
# --------------------------------------------------

def test_snapshot_skips_symbolic_link_files(tmp_path):
    source = tmp_path / "source"
    snapshot = tmp_path / "snapshot"

    create_file(source, "normal.txt", "safe content")

    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("outside content", encoding="utf-8")

    link = source / "linked.txt"
    create_symlink_or_skip(link, outside_file)

    copied = create_snapshot(source, snapshot)

    assert copied == 1
    assert (snapshot / "normal.txt").exists()
    assert not (snapshot / "linked.txt").exists()


def test_restore_skips_symbolic_link_files(tmp_path):
    snapshot = tmp_path / "snapshot"
    destination = tmp_path / "destination"

    create_file(snapshot, "normal.txt", "safe content")

    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("outside content", encoding="utf-8")

    link = snapshot / "linked.txt"
    create_symlink_or_skip(link, outside_file)

    restored = restore_snapshot(snapshot, destination)

    assert restored == 1
    assert (destination / "normal.txt").exists()
    assert not (destination / "linked.txt").exists()


def test_snapshot_rejects_symlink_destination_file(tmp_path):
    source = tmp_path / "source"
    snapshot = tmp_path / "snapshot"

    create_file(source)

    snapshot.mkdir()

    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("outside content", encoding="utf-8")

    link = snapshot / "sample.txt"
    create_symlink_or_skip(link, outside_file)

    with pytest.raises(ValueError):
        create_snapshot(source, snapshot)

    assert outside_file.read_text(encoding="utf-8") == "outside content"


def test_restore_rejects_symlink_destination_file(tmp_path):
    snapshot = tmp_path / "snapshot"
    destination = tmp_path / "destination"

    create_file(snapshot)
    destination.mkdir()

    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("outside content", encoding="utf-8")

    link = destination / "sample.txt"
    create_symlink_or_skip(link, outside_file)

    with pytest.raises(ValueError):
        restore_snapshot(snapshot, destination)

    assert outside_file.read_text(encoding="utf-8") == "outside content"


def test_sample_preparation_rejects_symlink_sample_file(
    tmp_path,
    monkeypatch,
):
    import ransomlab.storage as storage

    data_dir = tmp_path / "data"
    sample_dir = data_dir / "sample_files"

    data_dir.mkdir()
    sample_dir.mkdir()

    outside_file = tmp_path / "outside.txt"
    outside_file.write_text("outside content", encoding="utf-8")

    link = sample_dir / next(iter(storage.SAMPLE_CONTENT))
    create_symlink_or_skip(link, outside_file)

    monkeypatch.setattr(storage, "DATA_DIR", data_dir)
    monkeypatch.setattr(storage, "SAMPLE_DIR", sample_dir)

    with pytest.raises(ValueError):
        ensure_sample_files()

    assert outside_file.read_text(encoding="utf-8") == "outside content"


def test_snapshot_rejects_symlink_source_directory(tmp_path):
    real_source = tmp_path / "real_source"
    real_source.mkdir()
    create_file(real_source)

    source_link = tmp_path / "source_link"
    create_symlink_or_skip(
        source_link,
        real_source,
        target_is_directory=True,
    )

    snapshot = tmp_path / "snapshot"

    with pytest.raises(ValueError):
        create_snapshot(source_link, snapshot)


def test_restore_rejects_symlink_snapshot_directory(tmp_path):
    real_snapshot = tmp_path / "real_snapshot"
    real_snapshot.mkdir()
    create_file(real_snapshot)

    snapshot_link = tmp_path / "snapshot_link"
    create_symlink_or_skip(
        snapshot_link,
        real_snapshot,
        target_is_directory=True,
    )

    destination = tmp_path / "destination"

    with pytest.raises(ValueError):
        restore_snapshot(snapshot_link, destination)

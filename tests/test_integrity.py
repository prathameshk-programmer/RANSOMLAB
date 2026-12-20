
import hashlib
import json

import pytest

import ransomlab.integrity as integrity


def prepare_workspace(tmp_path, monkeypatch, files=None):
    """Create an isolated integrity-testing workspace."""

    monkeypatch.setattr(integrity, "SAMPLE_DIR", tmp_path)
    monkeypatch.setattr(
        integrity,
        "MANIFEST_NAME",
        f"{tmp_path.name}_manifest.json"
    )

    if files:
        for filename, content in files.items():
            (tmp_path / filename).write_text(
                content,
                encoding="utf-8"
            )

    integrity.create_manifest(directory=tmp_path)

    return tmp_path


# --------------------------------------------------
# SHA-256 HASH TESTS
# --------------------------------------------------

def test_file_hash_returns_correct_sha256(tmp_path):
    test_file = tmp_path / "hash_test.txt"
    test_file.write_text("hello", encoding="utf-8")

    expected_hash = hashlib.sha256(b"hello").hexdigest()

    assert integrity.file_hash(test_file) == expected_hash


def test_file_hash_rejects_missing_file(tmp_path):
    with pytest.raises(FileNotFoundError):
        integrity.file_hash(tmp_path / "missing.txt")


# --------------------------------------------------
# BASIC INTEGRITY TESTS
# --------------------------------------------------

def test_unchanged_files_are_identified(tmp_path, monkeypatch):
    prepare_workspace(
        tmp_path,
        monkeypatch,
        {
            "alpha.txt": "Original alpha content",
            "beta.txt": "Original beta content"
        }
    )

    result = integrity.verify_manifest(directory=tmp_path)

    assert result["unchanged"] == 2
    assert result["modified"] == 0
    assert result["missing"] == 0
    assert result["added"] == 0


def test_modified_file_is_detected(tmp_path, monkeypatch):
    prepare_workspace(
        tmp_path,
        monkeypatch,
        {"alpha.txt": "Original content"}
    )

    (tmp_path / "alpha.txt").write_text(
        "Modified content",
        encoding="utf-8"
    )

    result = integrity.verify_manifest(directory=tmp_path)

    assert result["modified"] == 1
    assert result["unchanged"] == 0

    assert result["results"] == [
        {"filename": "alpha.txt", "status": "MODIFIED"}
    ]


def test_missing_file_is_detected(tmp_path, monkeypatch):
    prepare_workspace(
        tmp_path,
        monkeypatch,
        {"alpha.txt": "Original content"}
    )

    (tmp_path / "alpha.txt").unlink()

    result = integrity.verify_manifest(directory=tmp_path)

    assert result["missing"] == 1
    assert result["unchanged"] == 0
    assert result["results"][0]["status"] == "MISSING"


def test_added_file_is_detected(tmp_path, monkeypatch):
    prepare_workspace(
        tmp_path,
        monkeypatch,
        {"alpha.txt": "Original content"}
    )

    (tmp_path / "new_file.txt").write_text(
        "New content",
        encoding="utf-8"
    )

    result = integrity.verify_manifest(directory=tmp_path)

    assert result["added"] == 1
    assert result["unchanged"] == 1

    assert {
        "filename": "new_file.txt",
        "status": "ADDED"
    } in result["results"]


# --------------------------------------------------
# COMBINED INTEGRITY TEST
# --------------------------------------------------

def test_multiple_integrity_changes_are_detected(
    tmp_path,
    monkeypatch
):
    prepare_workspace(
        tmp_path,
        monkeypatch,
        {
            "unchanged.txt": "Original unchanged content",
            "modified.txt": "Original modified content",
            "missing.txt": "Original missing content"
        }
    )

    (tmp_path / "modified.txt").write_text(
        "Changed content",
        encoding="utf-8"
    )

    (tmp_path / "missing.txt").unlink()

    (tmp_path / "added.txt").write_text(
        "New synthetic content",
        encoding="utf-8"
    )

    result = integrity.verify_manifest(directory=tmp_path)

    assert result["unchanged"] == 1
    assert result["modified"] == 1
    assert result["missing"] == 1
    assert result["added"] == 1
    assert len(result["results"]) == 4


# --------------------------------------------------
# MANIFEST VALIDATION TESTS
# --------------------------------------------------

def test_missing_manifest_is_rejected(tmp_path, monkeypatch):
    monkeypatch.setattr(integrity, "SAMPLE_DIR", tmp_path)
    monkeypatch.setattr(
        integrity,
        "MANIFEST_NAME",
        f"{tmp_path.name}_manifest.json"
    )

    with pytest.raises(FileNotFoundError):
        integrity.verify_manifest(directory=tmp_path)


def test_invalid_json_manifest_is_rejected(
    tmp_path,
    monkeypatch
):
    monkeypatch.setattr(integrity, "SAMPLE_DIR", tmp_path)

    manifest_name = f"{tmp_path.name}_manifest.json"

    monkeypatch.setattr(
        integrity,
        "MANIFEST_NAME",
        manifest_name
    )

    manifest_path = tmp_path.parent / manifest_name

    manifest_path.write_text(
        "{invalid json",
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="invalid JSON"):
        integrity.verify_manifest(directory=tmp_path)


def test_invalid_sha256_hash_is_rejected(
    tmp_path,
    monkeypatch
):
    monkeypatch.setattr(integrity, "SAMPLE_DIR", tmp_path)

    manifest_name = f"{tmp_path.name}_manifest.json"

    monkeypatch.setattr(
        integrity,
        "MANIFEST_NAME",
        manifest_name
    )

    manifest_path = tmp_path.parent / manifest_name

    manifest_path.write_text(
        json.dumps({"alpha.txt": "invalid_hash"}),
        encoding="utf-8"
    )

    with pytest.raises(ValueError, match="Invalid SHA-256"):
        integrity.verify_manifest(directory=tmp_path)


def test_integrity_monitoring_rejects_unapproved_directory(
    tmp_path,
    monkeypatch
):
    approved_directory = tmp_path / "approved"
    other_directory = tmp_path / "other"

    approved_directory.mkdir()
    other_directory.mkdir()

    monkeypatch.setattr(
        integrity,
        "SAMPLE_DIR",
        approved_directory
    )

    with pytest.raises(ValueError, match="restricted"):
        integrity.verify_manifest(directory=other_directory)

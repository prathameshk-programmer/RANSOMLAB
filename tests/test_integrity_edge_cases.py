
import json

import pytest

import ransomlab.integrity as integrity


def prepare_workspace(tmp_path, monkeypatch):
    """Prepare an isolated approved integrity directory."""

    monkeypatch.setattr(integrity, "SAMPLE_DIR", tmp_path)
    monkeypatch.setattr(
        integrity,
        "MANIFEST_NAME",
        f"{tmp_path.name}_manifest.json",
    )

    return tmp_path


def get_manifest_path(directory):
    return directory.parent / integrity.MANIFEST_NAME


# --------------------------------------------------
# EMPTY DIRECTORY TESTS
# --------------------------------------------------

def test_empty_directory_creates_empty_manifest(
    tmp_path,
    monkeypatch,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    result = integrity.create_manifest(directory=directory)

    assert result == {
        "files": {},
        "total": 0,
    }


def test_empty_manifest_verifies_without_errors(
    tmp_path,
    monkeypatch,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    integrity.create_manifest(directory=directory)

    result = integrity.verify_manifest(directory=directory)

    assert result == {
        "unchanged": 0,
        "modified": 0,
        "missing": 0,
        "added": 0,
        "results": [],
    }


# --------------------------------------------------
# MANIFEST STRUCTURE TESTS
# --------------------------------------------------

@pytest.mark.parametrize(
    "manifest_data",
    [
        [],
        ["alpha.txt"],
        "invalid",
        123,
        None,
    ],
)
def test_non_dictionary_manifest_is_rejected(
    tmp_path,
    monkeypatch,
    manifest_data,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    manifest_path = get_manifest_path(directory)

    manifest_path.write_text(
        json.dumps(manifest_data),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="manifest format"):
        integrity.verify_manifest(directory=directory)


@pytest.mark.parametrize(
    "filename",
    [
        "",
        ".",
        "..",
        "../secret.txt",
        "folder/file.txt",
        "folder\\file.txt",
    ],
)
def test_unsafe_manifest_filenames_are_rejected(
    tmp_path,
    monkeypatch,
    filename,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    manifest_path = get_manifest_path(directory)

    manifest_path.write_text(
        json.dumps({filename: "a" * 64}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid filename"):
        integrity.verify_manifest(directory=directory)


def test_manifest_rejects_non_string_hash_values(
    tmp_path,
    monkeypatch,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    manifest_path = get_manifest_path(directory)

    manifest_path.write_text(
        json.dumps({"alpha.txt": 123}),
        encoding="utf-8",
    )

    with pytest.raises(ValueError, match="Invalid SHA-256"):
        integrity.verify_manifest(directory=directory)


def test_manifest_accepts_uppercase_sha256_hash(
    tmp_path,
    monkeypatch,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    sample = directory / "alpha.txt"
    sample.write_text("sample content", encoding="utf-8")

    integrity.create_manifest(directory=directory)

    manifest_path = get_manifest_path(directory)

    manifest_data = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    manifest_data["alpha.txt"] = manifest_data[
        "alpha.txt"
    ].upper()

    manifest_path.write_text(
        json.dumps(manifest_data),
        encoding="utf-8",
    )

    result = integrity.verify_manifest(directory=directory)

    assert result["unchanged"] == 1
    assert result["modified"] == 0


# --------------------------------------------------
# MANIFEST PATH VALIDATION TESTS
# --------------------------------------------------

def test_custom_manifest_outside_approved_location_is_rejected(
    tmp_path,
    monkeypatch,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    invalid_manifest = tmp_path / "custom_manifest.json"

    with pytest.raises(
        ValueError,
        match="Invalid integrity manifest location",
    ):
        integrity.create_manifest(
            directory=directory,
            manifest_path=invalid_manifest,
        )


def test_custom_manifest_inside_sample_directory_is_rejected(
    tmp_path,
    monkeypatch,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    invalid_manifest = directory / "manifest.json"

    with pytest.raises(
        ValueError,
        match="Invalid integrity manifest location",
    ):
        integrity.verify_manifest(
            directory=directory,
            manifest_path=invalid_manifest,
        )


# --------------------------------------------------
# ENCODING AND DIRECTORY EDGE CASES
# --------------------------------------------------

def test_manifest_with_invalid_text_encoding_is_rejected(
    tmp_path,
    monkeypatch,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    manifest_path = get_manifest_path(directory)

    manifest_path.write_bytes(b"\xff\xfe\xfa")

    with pytest.raises(
        ValueError,
        match="invalid text encoding",
    ):
        integrity.verify_manifest(directory=directory)


def test_missing_sample_directory_is_rejected(
    tmp_path,
    monkeypatch,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    directory.rmdir()

    with pytest.raises(FileNotFoundError, match="Sample directory"):
        integrity.create_manifest(directory=directory)


def test_manifest_contains_only_regular_sample_files(
    tmp_path,
    monkeypatch,
):
    directory = prepare_workspace(tmp_path, monkeypatch)

    (directory / "alpha.txt").write_text(
        "sample content",
        encoding="utf-8",
    )

    (directory / "nested").mkdir()

    result = integrity.create_manifest(directory=directory)

    assert result["total"] == 1
    assert set(result["files"]) == {"alpha.txt"}


def test_file_hash_rejects_directory_path(tmp_path):
    directory = tmp_path / "folder"
    directory.mkdir()

    with pytest.raises(FileNotFoundError):
        integrity.file_hash(directory)


import hashlib
import json
import re
from pathlib import Path

from .storage import SAMPLE_DIR


MANIFEST_NAME = "integrity_manifest.json"
HASH_PATTERN = re.compile(r"^[a-fA-F0-9]{64}$")


def file_hash(path):
    """Calculate the SHA-256 hash of a file."""
    path = Path(path)

    if not path.is_file():
        raise FileNotFoundError(f"Cannot hash missing file: {path}")

    digest = hashlib.sha256()

    try:
        with path.open("rb") as file:
            for chunk in iter(lambda: file.read(65536), b""):
                digest.update(chunk)
    except OSError as error:
        raise OSError(
            f"Unable to read file for integrity checking: {path}"
        ) from error

    return digest.hexdigest()


def _validate_directory(directory):
    """Restrict integrity monitoring to the controlled sample folder."""
    directory = Path(directory).resolve()

    if directory != SAMPLE_DIR.resolve():
        raise ValueError(
            "Integrity monitoring is restricted to RANSOMLAB sample files."
        )

    if not directory.is_dir():
        raise FileNotFoundError(
            f"Sample directory does not exist: {directory}"
        )

    return directory


def _validate_manifest_path(directory, manifest_path):
    """Allow only the project's designated manifest location."""
    expected_path = (directory.parent / MANIFEST_NAME).resolve()

    if manifest_path is None:
        return expected_path

    manifest_path = Path(manifest_path).resolve()

    if manifest_path != expected_path:
        raise ValueError("Invalid integrity manifest location.")

    return manifest_path


def _validate_manifest_data(data):
    """Validate manifest structure, filenames and SHA-256 hashes."""
    if not isinstance(data, dict):
        raise ValueError("Invalid integrity manifest format.")

    for filename, original_hash in data.items():
        if (
            not isinstance(filename, str)
            or not filename
            or filename in {".", ".."}
            or Path(filename).name != filename
            or "/" in filename
            or "\\" in filename
        ):
            raise ValueError(
                f"Invalid filename found in integrity manifest: {filename!r}"
            )

        if not isinstance(original_hash, str) or not HASH_PATTERN.fullmatch(
            original_hash
        ):
            raise ValueError(
                f"Invalid SHA-256 hash for manifest entry: {filename}"
            )

    return data


def create_manifest(directory=SAMPLE_DIR, manifest_path=None):
    """Create a SHA-256 reference manifest for controlled sample files."""
    directory = _validate_directory(directory)
    manifest_path = _validate_manifest_path(directory, manifest_path)

    files = {}

    try:
        for path in sorted(directory.iterdir()):
            if path.is_symlink() or not path.is_file():
                continue

            files[path.name] = file_hash(path)

        manifest_path.parent.mkdir(parents=True, exist_ok=True)

        manifest_path.write_text(
            json.dumps(files, indent=4),
            encoding="utf-8"
        )

    except OSError as error:
        raise OSError(
            f"Unable to create the integrity manifest: {error}"
        ) from error

    return {
        "files": files,
        "total": len(files)
    }


def verify_manifest(directory=SAMPLE_DIR, manifest_path=None):
    """Compare current sample files against their saved SHA-256 hashes."""
    directory = _validate_directory(directory)
    manifest_path = _validate_manifest_path(directory, manifest_path)

    if not manifest_path.is_file():
        raise FileNotFoundError(
            "Integrity manifest not found. Create a manifest first."
        )

    try:
        raw_data = manifest_path.read_text(encoding="utf-8")
        expected = json.loads(raw_data)
    except json.JSONDecodeError as error:
        raise ValueError(
            "The integrity manifest contains invalid JSON. "
            "Create a new manifest."
        ) from error
    except UnicodeError as error:
        raise ValueError(
            "The integrity manifest contains invalid text encoding."
        ) from error
    except OSError as error:
        raise OSError(
            f"Unable to read the integrity manifest: {error}"
        ) from error

    expected = _validate_manifest_data(expected)

    results = []
    unchanged = modified = missing = added = 0

    for filename, original_hash in expected.items():
        path = directory / filename

        if path.is_symlink() or not path.is_file():
            status = "MISSING"
            missing += 1

        elif file_hash(path) != original_hash.lower():
            status = "MODIFIED"
            modified += 1

        else:
            status = "UNCHANGED"
            unchanged += 1

        results.append({
            "filename": filename,
            "status": status
        })

    for path in sorted(directory.iterdir()):
        if (
            not path.is_symlink()
            and path.is_file()
            and path.name not in expected
        ):
            added += 1
            results.append({
                "filename": path.name,
                "status": "ADDED"
            })

    return {
        "unchanged": unchanged,
        "modified": modified,
        "missing": missing,
        "added": added,
        "results": results
    }

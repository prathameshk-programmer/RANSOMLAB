
import hashlib
import json
from pathlib import Path

from .storage import SAMPLE_DIR


def file_hash(path):
    digest = hashlib.sha256()

    with open(path, "rb") as file:
        for chunk in iter(lambda: file.read(65536), b""):
            digest.update(chunk)

    return digest.hexdigest()


def create_manifest(directory=SAMPLE_DIR, manifest_path=None):
    directory = Path(directory).resolve()

    if directory != SAMPLE_DIR.resolve():
        raise ValueError("Integrity monitoring is restricted to sample files.")

    if not directory.is_dir():
        raise FileNotFoundError("Sample directory does not exist.")

    if manifest_path is None:
        manifest_path = directory.parent / "integrity_manifest.json"

    manifest_path = Path(manifest_path).resolve()

    if manifest_path != (directory.parent / "integrity_manifest.json").resolve():
        raise ValueError("Invalid manifest destination.")

    files = {
        path.name: file_hash(path)
        for path in sorted(directory.iterdir())
        if path.is_file()
    }

    manifest_path.parent.mkdir(parents=True, exist_ok=True)
    manifest_path.write_text(
        json.dumps(files, indent=4),
        encoding="utf-8"
    )

    return {"files": files, "total": len(files)}


def verify_manifest(directory=SAMPLE_DIR, manifest_path=None):
    directory = Path(directory).resolve()

    if directory != SAMPLE_DIR.resolve():
        raise ValueError("Integrity monitoring is restricted to sample files.")

    if manifest_path is None:
        manifest_path = directory.parent / "integrity_manifest.json"

    manifest_path = Path(manifest_path).resolve()

    if manifest_path != (directory.parent / "integrity_manifest.json").resolve():
        raise ValueError("Invalid manifest location.")

    if not manifest_path.is_file():
        raise FileNotFoundError("Create an integrity manifest first.")

    expected = json.loads(
        manifest_path.read_text(encoding="utf-8")
    )

    if not isinstance(expected, dict):
        raise ValueError("Invalid integrity manifest format.")

    results = []
    unchanged = modified = missing = added = 0

    for filename, original_hash in expected.items():
        path = directory / filename

        if not path.is_file():
            status = "MISSING"
            missing += 1
        elif file_hash(path) != original_hash:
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
        if path.is_file() and path.name not in expected:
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

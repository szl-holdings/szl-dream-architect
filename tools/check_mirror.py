"""Verify a Space mirror from committed bytes, independent of checkout filters."""
import hashlib
import json
import re
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SOURCE = "SZLHOLDINGS/szl-dream-architect"
# Only the upstream card is relocated; the root README is local documentation.
SOURCE_TO_LOCAL = {"README.md": "upstream/README.md.txt"}
EXTRAS = {".github/workflows/source-parity.yml",
          "CITATION.cff",
          "LICENSE",
          "README.md",
          "SECURITY.md",
          "SPACE_LOCK.json",
          "WIRE.md",
          "WIRE_MANIFEST.json",
          "scripts/python_version_contract.py",
          "scripts/repo_hygiene_check.py",
          "scripts/test_python_version_contract.py",
          "scripts/test_repo_hygiene_check.py",
          "tools/check_mirror.py",
          "tools/test_check_mirror.py"}


def git(*args):
    return subprocess.check_output(["git", "-C", str(ROOT), *args], timeout=30)


def snapshot():
    files = {}
    for item in git("ls-tree", "-rz", "HEAD").split(b"\0"):
        if not item:
            continue
        meta, raw = item.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        path = raw.decode("utf-8")
        if mode not in {"100644", "100755"} or kind != "blob":
            raise ValueError("unexpected entry: " + path)
        if path not in EXTRAS and not path.startswith(".github/"):
            files[path] = git("cat-file", "blob", oid)
    return files


def check(lock, files):
    if (lock.get("source") != SOURCE or lock.get("schema") != "space-lock/v2"
            or not re.fullmatch("[0-9a-f]{40}", lock.get("revision", ""))
            or lock["revision"] == "0" * 40):
        raise ValueError("missing or invalid source identity")
    if lock.get("source_to_local") != SOURCE_TO_LOCAL:
        raise ValueError("unexpected source-to-local mapping")
    records = lock.get("files")
    if not isinstance(records, dict) or not records or not SOURCE_TO_LOCAL.keys() <= records.keys():
        raise ValueError("missing locked source files")
    for path in records:
        if (not isinstance(path, str) or "\\" in path
                or any(part in {"", ".", ".."} for part in path.split("/"))):
            raise ValueError("unsafe source path")
    local_paths = {path: SOURCE_TO_LOCAL.get(path, path) for path in records}
    if len(set(local_paths.values())) != len(local_paths):
        raise ValueError("source-to-local path collision")
    if not files or files.keys() != set(local_paths.values()):
        raise ValueError("mirror path set differs from lock")
    for path, local_path in local_paths.items():
        data = files[local_path]
        if data.strip() == b"[object Object]" or not data.strip():
            raise ValueError("empty or serialized object: " + path)
        if records[path] != {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}:
            raise ValueError("content mismatch: " + path)
        if path.endswith(".py"):
            compile(data, path, "exec")
        if path.endswith(".json"):
            json.loads(data)


if __name__ == "__main__":
    metadata = json.loads(git("show", "HEAD:SPACE_LOCK.json"))
    check(metadata, snapshot())
    print(SOURCE, metadata["revision"], len(metadata["files"]), "locked files verified")

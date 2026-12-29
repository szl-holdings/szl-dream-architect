"""Offline integrity tests for the pinned source snapshot and local card mapping."""
import copy
import hashlib
import importlib.util
import json
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("check_mirror", ROOT / "tools/check_mirror.py")
mirror = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(mirror)


class MirrorTests(unittest.TestCase):
    def setUp(self):
        self.lock = json.loads((ROOT / "SPACE_LOCK.json").read_text())
        self.files = {
            self.lock["source_to_local"].get(path, path):
                (ROOT / self.lock["source_to_local"].get(path, path)).read_bytes()
            for path in self.lock["files"]
        }

    def test_original_snapshot_still_has_thirteen_locked_source_files(self):
        self.assertEqual(len(self.lock["files"]), 13)
        self.assertEqual(self.lock["revision"], "3a412e1db7529cc22fe2338dd95e22e6a6805c22")
        self.assertEqual(self.lock["files"]["README.md"], {
            "bytes": 4670,
            "sha256": "157c8fd8b2587eab11e2878d80e6df924b0e40fad6f075410e73d3c9e633560e",
        })
        mirror.check(self.lock, self.files)

    def test_tampering_any_source_file_fails(self):
        for path, original in self.files.items():
            with self.subTest(path=path):
                files = {**self.files, path: original + b"\nchanged\n"}
                with self.assertRaisesRegex(ValueError, "content mismatch"):
                    mirror.check(self.lock, files)

    def test_missing_source_paths_fail(self):
        for path in self.files:
            with self.subTest(path=path):
                files = dict(self.files)
                del files[path]
                with self.assertRaisesRegex(ValueError, "path set"):
                    mirror.check(self.lock, files)

    def test_extra_source_paths_fail(self):
        for path in ("unexpected.txt", "README.md", "upstream/unlocked.txt"):
            with self.subTest(path=path):
                with self.assertRaisesRegex(ValueError, "path set"):
                    mirror.check(self.lock, {**self.files, path: b"unexpected\n"})

    def test_local_card_cannot_substitute_for_upstream_bytes(self):
        files = {**self.files, "upstream/README.md.txt": (ROOT / "README.md").read_bytes()}
        with self.assertRaisesRegex(ValueError, "content mismatch: README.md"):
            mirror.check(self.lock, files)

    def test_unknown_schema_and_source_identity_fail(self):
        for key, value in (("schema", "space-lock/v1"), ("schema", "space-lock/v3"),
                           ("source", "other/space"), ("revision", "main"),
                           ("revision", "0" * 40)):
            with self.subTest(key=key, value=value):
                with self.assertRaisesRegex(ValueError, "source identity"):
                    mirror.check({**self.lock, key: value}, self.files)

    def test_missing_or_unsupported_mapping_fails(self):
        mappings = (None, {}, {"README.md": "README.md"},
                    {"README.md": "../README.md"}, {"README.md": "/tmp/README.md"},
                    {"README.md": "upstream/README.md.txt", "app.py": "other.py"})
        for mapping in mappings:
            with self.subTest(mapping=mapping):
                with self.assertRaisesRegex(ValueError, "source-to-local mapping"):
                    mirror.check({**self.lock, "source_to_local": mapping}, self.files)
        lock = dict(self.lock)
        del lock["source_to_local"]
        with self.assertRaisesRegex(ValueError, "source-to-local mapping"):
            mirror.check(lock, self.files)

    def test_source_mapping_requires_its_locked_row(self):
        lock = copy.deepcopy(self.lock)
        del lock["files"]["README.md"]
        with self.assertRaisesRegex(ValueError, "missing locked source"):
            mirror.check(lock, self.files)

    def test_local_path_collision_fails(self):
        lock = copy.deepcopy(self.lock)
        lock["files"]["upstream/README.md.txt"] = lock["files"]["README.md"]
        with self.assertRaisesRegex(ValueError, "path collision"):
            mirror.check(lock, self.files)

    def test_source_path_escape_and_noncanonical_paths_fail(self):
        for path in ("../escape", "/tmp/escape", "folder/../escape", "./app.py",
                     "folder//escape", "folder\\escape", ""):
            with self.subTest(path=path):
                lock = copy.deepcopy(self.lock)
                lock["files"][path] = lock["files"]["README.md"]
                with self.assertRaisesRegex(ValueError, "unsafe source path"):
                    mirror.check(lock, self.files)

    def test_serialization_markers_and_empty_content_stay_rejected(self):
        for data in (b"[object Object]", b" \n"):
            with self.subTest(data=data):
                lock = copy.deepcopy(self.lock)
                lock["files"]["README.md"] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                with self.assertRaisesRegex(ValueError, "empty or serialized object"):
                    mirror.check(lock, {**self.files, "upstream/README.md.txt": data})

    def test_python_and_json_parsing_remain_required(self):
        for path, data in (("app.py", b"def invalid syntax\n"),
                           ("holo/holo-manifest-v1-1.json", b"{invalid\n")):
            with self.subTest(path=path):
                lock = copy.deepcopy(self.lock)
                lock["files"][path] = {"bytes": len(data), "sha256": hashlib.sha256(data).hexdigest()}
                with self.assertRaises((SyntaxError, ValueError)):
                    mirror.check(lock, {**self.files, path: data})

    def test_committed_blobs_ignore_worktree_edits_and_local_root_readme(self):
        with tempfile.TemporaryDirectory() as temporary:
            root = Path(temporary)
            for path, data in {**self.files, "README.md": b"Local documentation\n"}.items():
                target = root / path
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(data)
            def git(*args):
                return subprocess.run(["git", "-C", str(root), *args], check=True,
                                      stdout=subprocess.PIPE, stderr=subprocess.PIPE)
            git("init", "-q")
            git("add", ".")
            git("-c", "user.name=Mirror Test", "-c", "user.email=mirror-test@example.invalid",
                "commit", "-qm", "Pinned test snapshot")
            (root / "README.md").write_bytes(b"Different local documentation\n")
            (root / "upstream/README.md.txt").write_bytes(b"Uncommitted tamper\n")
            with patch.object(mirror, "ROOT", root):
                mirror.check(self.lock, mirror.snapshot())
                git("add", "upstream/README.md.txt")
                git("-c", "user.name=Mirror Test", "-c", "user.email=mirror-test@example.invalid",
                    "commit", "-qm", "Committed source tamper")
                with self.assertRaisesRegex(ValueError, "content mismatch: README.md"):
                    mirror.check(self.lock, mirror.snapshot())

    def test_unexpected_git_entry_modes_fail(self):
        for mode, kind in (("120000", "blob"), ("160000", "commit")):
            with self.subTest(mode=mode):
                entry = f"{mode} {kind} {'1' * 40}\tapp.py\0".encode()
                with patch.object(mirror, "git", return_value=entry):
                    with self.assertRaisesRegex(ValueError, "unexpected entry"):
                        mirror.snapshot()


if __name__ == "__main__":
    unittest.main()

from __future__ import annotations

import importlib.util
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "upgrade_skill", ROOT / "scripts" / "upgrade_skill.py"
)
assert SPEC and SPEC.loader
UPGRADE = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(UPGRADE)


def run_git(cwd: Path, *args: str) -> str:
    process = subprocess.run(
        ["git", "-C", str(cwd), *args],
        text=True,
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        check=False,
    )
    if process.returncode:
        raise AssertionError(process.stderr)
    return process.stdout.strip()


class UpgradeTests(unittest.TestCase):
    def setUp(self) -> None:
        base = os.environ.get("CODEX_TEMP_ROOT")
        self.temp_dir = Path(tempfile.mkdtemp(prefix="upgrade-", dir=base))

    def tearDown(self) -> None:
        shutil.rmtree(self.temp_dir, ignore_errors=True)

    def test_release_selection_filters_and_sorts_semver(self) -> None:
        releases = [
            {"tag_name": "v0.2.0", "draft": False, "prerelease": False, "published_at": "x"},
            {"tag_name": "v0.10.0", "draft": False, "prerelease": False, "published_at": "x"},
            {"tag_name": "v9.0.0", "draft": True, "prerelease": False, "published_at": "x"},
            {"tag_name": "v8.0.0", "draft": False, "prerelease": True, "published_at": "x"},
            {"tag_name": "latest", "draft": False, "prerelease": False, "published_at": "x"},
        ]
        selected = UPGRADE.select_latest_release(releases)
        self.assertEqual("v0.10.0", selected["tag_name"])

    def test_missing_git_metadata_stops(self) -> None:
        with self.assertRaises(UPGRADE.UpgradeError):
            UPGRADE.require_safe_git_install(self.temp_dir)

    def make_two_tag_remote(self) -> tuple[Path, Path, Path]:
        remote = self.temp_dir / "remote.git"
        source = self.temp_dir / "source"
        install = self.temp_dir / "install"
        run_git(self.temp_dir, "init", "--bare", str(remote))
        run_git(self.temp_dir, "init", str(source))
        run_git(source, "checkout", "-b", "main")
        run_git(source, "config", "user.name", "Test Maintainer")
        run_git(source, "config", "user.email", "test@example.invalid")
        (source / "VERSION").write_text("0.1.0\n", encoding="utf-8")
        run_git(source, "add", "VERSION")
        run_git(source, "commit", "-m", "v0.1.0")
        run_git(source, "tag", "v0.1.0")
        run_git(source, "remote", "add", "origin", str(remote))
        run_git(source, "push", "-u", "origin", "main", "--tags")
        run_git(self.temp_dir, "clone", "--branch", "main", str(remote), str(install))
        (source / "VERSION").write_text("0.2.0\n", encoding="utf-8")
        run_git(source, "add", "VERSION")
        run_git(source, "commit", "-m", "v0.2.0")
        run_git(source, "tag", "v0.2.0")
        run_git(source, "push", "origin", "main", "--tags")
        return remote, source, install

    def test_dirty_worktree_stops(self) -> None:
        remote, _, install = self.make_two_tag_remote()
        (install / "VERSION").write_text("dirty\n", encoding="utf-8")
        with self.assertRaisesRegex(UPGRADE.UpgradeError, "local changes"):
            UPGRADE.require_safe_git_install(install, str(remote))

    def test_wrong_remote_stops(self) -> None:
        _, _, install = self.make_two_tag_remote()
        with self.assertRaisesRegex(UPGRADE.UpgradeError, "origin"):
            UPGRADE.require_safe_git_install(install, "https://example.invalid/repo.git")

    def test_validation_failure_rolls_back(self) -> None:
        remote, _, install = self.make_two_tag_remote()
        old_head = run_git(install, "rev-parse", "HEAD")

        def fail_validator(_: Path, __: str) -> None:
            raise UPGRADE.UpgradeError("forced validation failure")

        with self.assertRaisesRegex(UPGRADE.UpgradeError, "forced validation failure"):
            UPGRADE.apply_update(
                install,
                "v0.2.0",
                validator=fail_validator,
                expected_remote=str(remote),
            )
        self.assertEqual(old_head, run_git(install, "rev-parse", "HEAD"))
        self.assertEqual("0.1.0", (install / "VERSION").read_text(encoding="utf-8").strip())


if __name__ == "__main__":
    unittest.main()

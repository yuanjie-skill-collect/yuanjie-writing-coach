from __future__ import annotations

import importlib.util
import os
import shutil
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location(
    "validate_skill", ROOT / "scripts" / "validate_skill.py"
)
assert SPEC and SPEC.loader
VALIDATOR = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(VALIDATOR)


class ValidationTests(unittest.TestCase):
    def make_copy(self) -> Path:
        base = os.environ.get("CODEX_TEMP_ROOT")
        temp_dir = Path(tempfile.mkdtemp(prefix="validation-", dir=base))
        target = temp_dir / "yuanjie-writing-coach"
        shutil.copytree(
            ROOT,
            target,
            ignore=shutil.ignore_patterns(".git", "__pycache__", "dist", "*.pyc"),
        )
        return target

    def test_complete_repository_passes(self) -> None:
        self.assertEqual([], VALIDATOR.validate(ROOT, "v0.1.1"))

    def test_allowlisted_brand_name_passes(self) -> None:
        errors = VALIDATOR.validate(ROOT, "v0.1.1")
        self.assertFalse(any("园姐" in error for error in errors))

    def test_wrong_tag_fails(self) -> None:
        errors = VALIDATOR.validate(ROOT, "v9.9.9")
        self.assertTrue(any("与 VERSION" in error for error in errors))

    def test_duplicate_prompt_id_fails(self) -> None:
        target = self.make_copy()
        prompt_path = target / "references" / "prompt-library.md"
        text = prompt_path.read_text(encoding="utf-8")
        block = text.split("### start-entry-01", 1)[1].split("### start-no-connection-01", 1)[0]
        prompt_path.write_text(
            text + "\n### start-entry-01\n" + block,
            encoding="utf-8",
        )
        errors = VALIDATOR.validate(target)
        self.assertTrue(any("提示词 ID 重复" in error for error in errors))

    def test_private_url_fails(self) -> None:
        target = self.make_copy()
        path = target / "docs" / "privacy.md"
        path.write_text(
            path.read_text(encoding="utf-8")
            + "\nhttps://my.feishu.cn/wiki/private-example\n",
            encoding="utf-8",
        )
        errors = VALIDATOR.validate(target)
        self.assertTrue(any("私人飞书 Wiki URL" in error for error in errors))

    def test_version_changelog_mismatch_fails(self) -> None:
        target = self.make_copy()
        (target / "VERSION").write_text("0.2.0\n", encoding="utf-8")
        errors = VALIDATOR.validate(target)
        self.assertTrue(any("CHANGELOG.md 中没有" in error for error in errors))

    def test_english_only_user_document_fails(self) -> None:
        target = self.make_copy()
        (target / "docs" / "privacy.md").write_text(
            "# Privacy\n\nThis document is entirely in English.\n",
            encoding="utf-8",
        )
        errors = VALIDATOR.validate(target)
        self.assertTrue(any("中文内容过少" in error for error in errors))


if __name__ == "__main__":
    unittest.main()
